# CLEO social auto-posting

This folder holds the 2027 festival posts and the schedule that GitHub uses to publish them
automatically to CLEO's Instagram and Facebook Page.

| File | What it is |
| --- | --- |
| `2027/*.jpg` | The 39 festival images (1080 × 1080 JPEG) |
| `schedule.json` | Date, time (India time), image and caption of every post. Edit this to change anything. |
| `posted.json` | Written automatically: which posts have gone out and their Instagram / Facebook IDs |

How it runs: the **Social auto-post** workflow (`.github/workflows/social-autopost.yml`) runs every hour
at :17 India time. It posts anything whose date is today and whose time has passed, once only.
If a post fails (for example, an expired token), it retries every hour for the rest of that day,
and GitHub emails you about the failed run.

---

## One-time setup (about 20 minutes)

You need: admin access to the CLEO Facebook Page, the CLEO Instagram login, and this GitHub repository.

### 1. Make Instagram a Business account linked to the Facebook Page
1. Instagram app → **Settings → Account type and tools → Switch to professional account → Business**.
2. Link it to the CLEO Facebook Page: Facebook Page → **Settings → Linked accounts → Instagram → Connect**.

### 2. Create a Meta app
1. Go to <https://developers.facebook.com/apps>, log in with the Facebook account that manages the Page.
2. **Create app**. Choose the use cases for managing a **Page** and **Instagram content** (or "Other" → "Business").
3. Leave the app in **Development** mode. You are the app's admin, so publishing to your own accounts
   works without Meta's app review.

### 3. Get a Page access token that does not expire
1. Open the **Graph API Explorer**: <https://developers.facebook.com/tools/explorer/>.
2. Choose your app. Under **Permissions** add:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`,
   `instagram_basic`, `instagram_content_publish`, `business_management`.
3. Click **Generate Access Token** and approve for the CLEO Page and Instagram account.
4. Click the blue **i** next to the token → **Open in Access Token Tool** → **Extend Access Token**.
   Copy the long-lived token and paste it back into the Explorer's token box.
5. In the Explorer, run `GET me/accounts`. Find the CLEO Page in the result and copy:
   - its `access_token` → this is your **Page access token** (it does not expire)
   - its `id` → this is your **FB_PAGE_ID**
6. Run `GET <FB_PAGE_ID>?fields=instagram_business_account`. The `id` inside is your **IG_USER_ID**.

### 4. Add three secrets to GitHub
GitHub repository → **Settings → Secrets and variables → Actions → New repository secret**:

| Name | Value |
| --- | --- |
| `META_PAGE_ACCESS_TOKEN` | the Page access token from step 3.5 |
| `FB_PAGE_ID` | the Page id from step 3.5 |
| `IG_USER_ID` | the Instagram id from step 3.6 |

Never paste the token anywhere else (not in files, chats or emails).

### 5. Run the test
GitHub → **Actions → Social test post → Run workflow**. The defaults post the New Year image
3 times, 10 minutes apart, to both Instagram and Facebook. The first step prints the Page and
Instagram names it is connected to. Delete the test posts afterwards.

---

## Everyday changes
- **Change a date, time or caption:** edit `schedule.json` on GitHub (pencil icon) and commit.
  Times are 24-hour India time, e.g. `"17:00"`.
- **Skip a post:** add `"enabled": false,` to that post.
- **Eid dates** depend on the moon. Check the day before and adjust `date` if needed.
- **Preview without posting:** Actions → Social auto-post → Run workflow (dry run is ticked by default).
- **If Meta retires the API version:** add a repository *variable* (not secret) `GRAPH_API_VERSION`,
  e.g. `v26.0`. The default is `v25.0`.
- **If posting starts failing with an auth error** (password change, permission removed): repeat
  step 3 and update the `META_PAGE_ACCESS_TOKEN` secret.

Note: GitHub pauses scheduled workflows in repositories with no activity for 60 days. The posting
log commits keep it active through 2027; if GitHub ever shows a "workflow disabled" banner,
click **Enable workflow**.
