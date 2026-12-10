# Kalendar by Kasign — website

The website for **Kalendar by Kasign**, a minimalist offline-first calendar with Gregorian (AD) and Nepali Bikram Sambat (BS) dates and 10 original visual plates.

**Live site:** https://kartproduction.github.io/kalendarbykasign/
**Android APK:** [latest release](https://github.com/kartproduction/kalendar/releases/latest) (built from the `kalendar` repository)
**App source and releases:** https://github.com/kartproduction/kalendar

> **View-only source.** This repository is public so you can see how the site was made. The code is **not** free to copy, host, or reuse. See [License](#license).

---

## What is here

| File / folder | What it is |
|---|---|
| `index.html` | The whole app and home page in one file. On the website it shows the demos and download cards. Inside the apps it shows only the calendar. |
| `download.html` | Download page |
| `credits.html`, `corrections.html` | Credits, data sources and how to report a wrong date |
| `privacy.html`, `license.html` | Privacy notice and license |
| `404.html` | Not-found page |
| `data/` | `calendar-data.json`: Nepali BS month lengths and festival dates. The website and the Android app both read it, so dates can be corrected without a new APK. |
| `scripts/`, `config.js`, `links.js` | Helper scripts and site settings |
| `shots/`, `og-image.png`, `icon-*.png` | Screenshots, share image and icons |
| `sitemap.xml`, `robots.txt` | Search engine files |

## How it works with the app

The same `index.html` is kept here and in the `kalendar` repository. It checks where it is running:

- **Website:** shows everything (Mobile Demo, Windows Demo, Downloads & Plates, Calendar, Tools, Credits). The link `…/#get-app` opens the download cards.
- **Android app, Windows launcher, installed web app:** shows only the calendar, Tools, Designs and Credits.

When the app changes, upload the same `index.html` to **both** repositories, then run **Actions → Build APK** in `kalendar`.

## Updating the site

1. Upload the new files (Add file → Upload files) and commit to `main`.
2. GitHub Pages publishes the site automatically. Check **Actions** for the deploy status.
3. To correct a date or festival, edit `data/calendar-data.json`. Raise the `version` value so the apps pick it up.

## Report a wrong date

[Open an issue](https://github.com/kartproduction/kalendar/issues/new?title=Wrong+date+or+festival+report).

## License

Copyright (c) 2026 kartproduction. All rights reserved.

The source code is visible for **viewing and learning only**. You may not copy, host, redistribute, modify for your own use, or build derivative products from it without written permission. See [LICENSE](LICENSE) for the full terms.

Third-party components (such as Tailwind CSS and any fonts) keep their own licenses. Photos, fonts and quotes used in the designs have their own rights and are not covered by any permission to reuse this code.

## Contact

GitHub: [@kartproduction](https://github.com/kartproduction)
