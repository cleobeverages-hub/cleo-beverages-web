#!/usr/bin/env python3
"""CLEO social auto-poster: publishes scheduled images to Instagram and a Facebook Page
through the Meta Graph API. Standard library only.

Commands
  run     Post everything due today (India time) that has not been posted yet.   (hourly workflow)
  test    Post one scheduled item N times, M minutes apart, without logging it.   (test workflow)
  verify  Check the token and print the connected Facebook Page and Instagram account.
  check   Validate schedule.json and that every image is online. Posts nothing.

Environment (GitHub repository secrets)
  META_PAGE_ACCESS_TOKEN   Page access token with Instagram publishing permissions
  FB_PAGE_ID               Facebook Page ID
  IG_USER_ID               Instagram Business account ID linked to that Page
  GRAPH_API_VERSION        optional, default below
"""
import argparse, datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEDULE = os.path.join(ROOT, "social", "schedule.json")
LOG = os.path.join(ROOT, "social", "posted.json")
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
API = os.environ.get("GRAPH_API_VERSION") or "v25.0"
GRAPH = f"https://graph.facebook.com/{API}"


class GraphError(Exception):
    pass


def env(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"Missing secret {name}. Add it under GitHub > Settings > Secrets and variables > Actions.")
    return v


def call(method, path, params):
    """Graph API request. The token travels in the POST body (never printed)."""
    data = None
    url = f"{GRAPH}/{path}"
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get("error", {})
            msg = f'{err.get("type", "")} {err.get("code", "")}: {err.get("message", "")}'
        except Exception:
            msg = str(e)
        raise GraphError(msg) from None


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def image_url(sched, post):
    return sched["site"].rstrip("/") + "/" + post["image"]


def image_online(url):
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "cleo-autopost"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            ctype = r.headers.get("Content-Type", "")
            r.read(64)
            return r.status == 200 and "jpeg" in ctype
    except Exception:
        return False


# ---------------------------------------------------------------- platforms

def post_facebook(url, caption):
    tok, page = env("META_PAGE_ACCESS_TOKEN"), env("FB_PAGE_ID")
    res = call("POST", f"{page}/photos", {"url": url, "caption": caption, "published": "true", "access_token": tok})
    return res.get("post_id") or res.get("id")


def post_instagram(url, caption):
    tok, ig = env("META_PAGE_ACCESS_TOKEN"), env("IG_USER_ID")
    container = call("POST", f"{ig}/media", {"image_url": url, "caption": caption, "access_token": tok})["id"]
    for _ in range(30):                      # wait up to ~2.5 minutes for Instagram to fetch the image
        status = call("GET", container, {"fields": "status_code", "access_token": tok}).get("status_code")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            raise GraphError(f"Instagram could not process the image (status {status})")
        time.sleep(5)
    return call("POST", f"{ig}/media_publish", {"creation_id": container, "access_token": tok})["id"]


PLATFORMS = {"instagram": post_instagram, "facebook": post_facebook}


# ---------------------------------------------------------------- commands

def cmd_verify(_):
    tok = env("META_PAGE_ACCESS_TOKEN")
    page = call("GET", env("FB_PAGE_ID"), {"fields": "name", "access_token": tok})
    ig = call("GET", env("IG_USER_ID"), {"fields": "username", "access_token": tok})
    print(f'Facebook Page: {page.get("name")}   Instagram: @{ig.get("username")}   (Graph API {API})')


def cmd_check(_):
    sched = load(SCHEDULE, None)
    ids, bad = set(), 0
    for p in sched["posts"]:
        assert p["id"] not in ids, f'duplicate id {p["id"]}'
        ids.add(p["id"])
        datetime.date.fromisoformat(p["date"])
        datetime.datetime.strptime(p["time"], "%H:%M")
        assert set(p["platforms"]) <= set(PLATFORMS), p["id"]
        assert len(p["caption"]) <= 2200 and p["caption"].count("#") <= 30, f'caption too long: {p["id"]}'
        url = image_url(sched, p)
        try:
            ok = image_online(url)
        except Exception as e:
            ok = False
        if not ok:
            bad += 1
            print("IMAGE NOT ONLINE:", url)
    print(f'{len(sched["posts"])} posts checked, {bad} image problems')
    sys.exit(1 if bad else 0)


def cmd_run(a):
    sched = load(SCHEDULE, None)
    log = load(LOG, {})
    now = datetime.datetime.now(IST)
    today, hhmm = now.date().isoformat(), now.strftime("%H:%M")
    due = [p for p in sched["posts"]
           if p.get("enabled", True) and p["date"] == today and p["time"] <= hhmm
           and any(pl not in log.get(p["id"], {}) for pl in p["platforms"])]
    print(f"{now:%Y-%m-%d %H:%M} IST: {len(due)} post(s) due")
    failed = False
    for p in due:
        url = image_url(sched, p)
        if not a.dry_run and not image_online(url):
            print(f'  {p["id"]}: image not online yet at {url}, will retry next hour')
            failed = True
            continue
        for pl in p["platforms"]:
            if pl in log.get(p["id"], {}):
                continue
            if a.dry_run:
                print(f'  [dry run] would post {p["id"]} to {pl}')
                continue
            try:
                pid = PLATFORMS[pl](url, p["caption"])
                log.setdefault(p["id"], {})[pl] = {"id": pid, "at": datetime.datetime.now(IST).isoformat(timespec="seconds")}
                print(f'  posted {p["id"]} to {pl}: {pid}')
            except GraphError as e:
                failed = True
                print(f'  FAILED {p["id"]} on {pl}: {e}  (will retry next hour today)')
            with open(LOG, "w", encoding="utf-8", newline="\n") as f:
                json.dump(log, f, indent=2, sort_keys=True)
                f.write("\n")
    sys.exit(1 if failed else 0)


def cmd_test(a):
    sched = load(SCHEDULE, None)
    post = next((p for p in sched["posts"] if p["id"] == a.id), None)
    if not post:
        sys.exit(f"No post with id {a.id} in schedule.json")
    url = image_url(sched, post)
    if not image_online(url):
        sys.exit(f"Image is not online: {url}")
    platforms = post["platforms"] if a.platforms == "both" else [a.platforms]
    for n in range(1, a.count + 1):
        for pl in platforms:
            try:
                print(f"[{datetime.datetime.now(IST):%H:%M:%S} IST] test {n}/{a.count} -> {pl}: {PLATFORMS[pl](url, post['caption'])}")
            except GraphError as e:
                sys.exit(f"Test post {n} on {pl} failed: {e}")
        if n < a.count:
            print(f"waiting {a.interval} minutes...")
            sys.stdout.flush()
            time.sleep(a.interval * 60)
    print("Test complete. Delete the test posts manually from Instagram and Facebook.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--dry-run", action="store_true")
    t = sub.add_parser("test")
    t.add_argument("--id", default="2027-01-01-new-year-2027")
    t.add_argument("--count", type=int, default=3)
    t.add_argument("--interval", type=int, default=10, help="minutes between posts")
    t.add_argument("--platforms", choices=["both", "instagram", "facebook"], default="both")
    sub.add_parser("verify")
    sub.add_parser("check")
    a = ap.parse_args()
    {"run": cmd_run, "test": cmd_test, "verify": cmd_verify, "check": cmd_check}[a.cmd](a)
