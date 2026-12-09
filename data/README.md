# Calendar data (Nepali dates and festivals)

`calendar-data.json` is read by the Kalendar app from
`https://kartproduction.github.io/kalendarbykasign/data/calendar-data.json`.
The app has a built-in copy and checks this file when it is online (at most
every 12 hours). If the file is newer and valid, the app offers a **Refresh** button.

## File format

```json
{
  "version": "2026-12-02",
  "bsd":  { "2083": [31, 31, 32, 31, 31, 31, 30, 29, 30, 29, 30, 30] },
  "fest": [ ["2026-10-21", "2026-10-21", "Vijaya Dashami"] ],
  "fn":   { "Vijaya Dashami": "विजया दशमी" }
}
```

- `version`: a date, `YYYY-MM-DD`. **Raise it every time you change anything**, or the app ignores the change.
- `bsd`: month lengths (Baisakh to Chaitra) for each BS year. Years must be continuous and must include 2083.
- `fest`: `[start, end, name]` in AD dates. Use the same date twice for a one-day festival.
- `fn`: the Nepali name for each festival name in `fest`.

## Update steps

1. Edit `data/calendar-data.json` and raise `version` to today's date.
2. Run the check (add the old file as a second argument to see exactly what changed):
   `python3 scripts/check-calendar-data.py data/calendar-data.json`
3. Fix every ERROR. Read every WARNING.
4. Compare any new BS year or festival with an official source (for example the Ministry of Home Affairs holiday notice).
5. Commit. GitHub Pages publishes it, and the same check runs automatically on GitHub (Actions tab).
6. Also copy the same data into the app (`BSD`, `FEST`, `BUILTIN_VER` in `www/index.html`) at the next app release, so new installs start with it.
