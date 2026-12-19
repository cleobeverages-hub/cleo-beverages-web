# CLEO Beverages Website

The company website for **CLEO Beverages**, premium packaged drinking water from Darbhanga, Bihar.
Live at **https://cleobeverages.com**.

## How it is built

A single-page static site in plain HTML, CSS and JavaScript. There is no build step, and GitHub Pages serves the files straight from the `main` branch.

```
index.html              The whole page (all sections)
CSS/style.css           Styling and responsive layout
js/main.js              Menu, smooth scroll, active-link highlight, small animations
404.html                "Page not found" page
assets/icons/           Logos, favicon, original bottle photo
assets/bottles/         Web-optimised bottle image used in the hero
CNAME                   Custom domain (cleobeverages.com) for GitHub Pages
robots.txt, sitemap.xml Search engine files
.nojekyll               Tells GitHub Pages to serve files as-is
```

## Page sections

Hero, About, Products, Pack Sizes (200 ml / 500 ml / 1 L), Why CLEO, B2B, Private Label,
Manufacturing Facility, Become a Distributor, Contact, Footer.

## Editing

1. Change the files (text lives in `index.html`, colours in the `:root` block of `CSS/style.css`).
2. Open `index.html` in a browser to check.
3. Commit to `main`. GitHub Pages republishes within a minute or two.

## Images

- Use JPEG for photos and keep each under about 300 KB.
- Use PNG or SVG for logos.
- Paths are case-sensitive on GitHub Pages: `CSS/style.css` is not the same as `css/style.css`.
- The facility section shows a placeholder until a factory photo is added (see the comment in `index.html`).

## Contact

- Phone: +91 79030 83791
- Email: cleobeverages@gmail.com
