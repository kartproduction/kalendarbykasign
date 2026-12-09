#!/usr/bin/env python3
"""Check data/calendar-data.json before you publish it.

Usage:
    python3 scripts/check-calendar-data.py data/calendar-data.json
    python3 scripts/check-calendar-data.py data/calendar-data.json old-version.json

The second file is optional. If you give it (the previous published file), the
script also checks that `version` went up and lists every year or festival that
changed, so nothing changes by accident.

Exit code 0 = OK (warnings are fine), 1 = errors (do not publish).
The rules match validData() in the app, plus stricter checks.
"""
import datetime as dt
import json
import re
import sys

# Baisakh 1 (BS new year) as dates, used to check year lengths.
# 2075-2083 BS match published calendars. Add more here once you have
# confirmed them from an official source.
ANCHORS = {
    2075: dt.date(2018, 4, 14), 2076: dt.date(2019, 4, 14),
    2077: dt.date(2020, 4, 13), 2078: dt.date(2021, 4, 14),
    2079: dt.date(2022, 4, 14), 2080: dt.date(2023, 4, 14),
    2081: dt.date(2024, 4, 13), 2082: dt.date(2025, 4, 14),
    2083: dt.date(2026, 4, 14),
}
REQUIRED_YEAR = 2083
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

errors, warnings = [], []
err = errors.append
warn = warnings.append


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"ERROR: cannot read {path}: {e}")
        sys.exit(1)


def check(d):
    for key in ("version", "bsd", "fest", "fn"):
        if key not in d:
            err(f"missing top-level key '{key}'")
    if errors:
        return
    ver = str(d["version"])
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", ver):
        err(f"version '{ver}' should look like 2026-12-02 (the app compares it as text)")
    else:
        try:
            dt.date.fromisoformat(ver)
        except ValueError:
            err(f"version '{ver}' is not a real date")

    # ---- BS month lengths
    bsd = d["bsd"]
    if not isinstance(bsd, dict) or not bsd:
        err("'bsd' must be an object like {\"2083\": [31, 31, ...]}")
        return
    years = []
    for k, a in bsd.items():
        if not k.isdigit():
            err(f"bsd key '{k}' is not a year"); continue
        y = int(k)
        if not (1970 <= y <= 2200):
            err(f"{y}: year out of range 1970-2200")
        if not isinstance(a, list) or len(a) != 12:
            err(f"{y}: needs exactly 12 month lengths"); continue
        if any((not isinstance(n, int)) or n < 29 or n > 32 for n in a):
            err(f"{y}: every month must be a whole number from 29 to 32: {a}"); continue
        t = sum(a)
        if t not in (365, 366):
            warn(f"{y}: total days {t} (BS years are normally 365 or 366)")
        if not 353 <= t <= 367:
            err(f"{y}: total days {t} is outside the range the app accepts (353-367)")
        years.append(y)
    years.sort()
    if REQUIRED_YEAR not in years:
        err(f"year {REQUIRED_YEAR} must be present (the app rejects the file without it)")
    for a, b in zip(years, years[1:]):
        if b != a + 1:
            err(f"years are not continuous: {a} then {b}")

    # ---- year lengths against known Baisakh 1 dates
    for y in sorted(ANCHORS):
        if str(y) in bsd and (y + 1) in ANCHORS and isinstance(bsd[str(y)], list):
            want = (ANCHORS[y + 1] - ANCHORS[y]).days
            got = sum(bsd[str(y)])
            if got != want:
                err(f"{y}: months add up to {got} days but Baisakh 1 {y} -> {y+1} is {want} days")
    # print where later years start, so you can compare with a printed patro
    last = max((y for y in ANCHORS if str(y) in bsd), default=None)
    if last:
        cur, ys = ANCHORS[last], []
        for y in range(last, max(years) + 1):
            if str(y) in bsd and all(isinstance(n, int) for n in bsd[str(y)]):
                cur += dt.timedelta(days=sum(bsd[str(y)]))
                ys.append((y + 1, cur))
        if ys:
            print("Implied Baisakh 1 dates after the last checked year "
                  "(compare these with an official calendar):")
            for y, c in ys:
                print(f"   {y} BS  ->  {c.isoformat()}")

    # ---- festivals
    fest = d["fest"]
    if not isinstance(fest, list):
        err("'fest' must be a list of [start, end, name]"); return
    names, seen = set(), set()
    for i, f in enumerate(fest):
        label = f"fest[{i}]"
        if not isinstance(f, list) or len(f) < 3:
            err(f"{label}: must be [start, end, name]"); continue
        s, e, n = f[0], f[1], f[2]
        if not (isinstance(s, str) and isinstance(e, str) and DATE_RE.match(s) and DATE_RE.match(e)):
            err(f"{label}: dates must look like 2026-10-21 ({f})"); continue
        try:
            sd, ed = dt.date.fromisoformat(s), dt.date.fromisoformat(e)
        except ValueError:
            err(f"{label}: not a real date ({s} / {e})"); continue
        if sd > ed:
            err(f"{label}: start {s} is after end {e}")
        if ed - sd > dt.timedelta(days=15):
            warn(f"{label}: '{n}' lasts {(ed - sd).days + 1} days, is that right?")
        if not isinstance(n, str) or not n.strip():
            err(f"{label}: name is empty"); continue
        if len(n) > 80:
            err(f"{label}: name longer than 80 characters")
        if (s, e, n) in seen:
            warn(f"{label}: duplicate entry '{n}' {s}")
        seen.add((s, e, n))
        names.add(n)
    if fest and [f[0] for f in fest if isinstance(f, list) and f] != sorted(
            f[0] for f in fest if isinstance(f, list) and f):
        warn("festivals are not in date order (works, but is harder to review)")

    # ---- Nepali names
    fn = d["fn"]
    if not isinstance(fn, dict):
        err("'fn' must be an object of English name -> Nepali name"); return
    for k, v in fn.items():
        if not isinstance(v, str) or not v or len(v) >= 200:
            err(f"fn['{k}']: must be a text under 200 characters")
    for n in sorted(names - set(fn)):
        warn(f"no Nepali name in 'fn' for: {n}")
    for k in sorted(set(fn) - names):
        warn(f"'fn' has a name that is not in 'fest' (unused): {k}")


def compare(new, old):
    nv, ov = str(new.get("version", "")), str(old.get("version", ""))
    if nv <= ov:
        err(f"version {nv} is not newer than the old file's {ov}; the app will ignore the update")
    ob, nb = old.get("bsd", {}), new.get("bsd", {})
    changed = [y for y in nb if y in ob and nb[y] != ob[y]]
    added = sorted(set(nb) - set(ob))
    removed = sorted(set(ob) - set(nb))
    if changed:
        warn("BS years CHANGED (check each against an official source): " + ", ".join(sorted(changed)))
    if added:
        print("BS years added: " + ", ".join(added))
    if removed:
        err("BS years removed: " + ", ".join(removed))
    of = {tuple(f[:3]) for f in old.get("fest", []) if isinstance(f, list)}
    nf = {tuple(f[:3]) for f in new.get("fest", []) if isinstance(f, list)}
    for f in sorted(nf - of):
        print("festival added/changed:", " | ".join(f))
    for f in sorted(of - nf):
        print("festival removed/changed:", " | ".join(f))


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    new = load(sys.argv[1])
    check(new)
    if len(sys.argv) > 2 and not errors:
        compare(new, load(sys.argv[2]))
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:  ", e)
    if errors:
        print(f"\nFAILED: {len(errors)} error(s). Do not publish.")
        sys.exit(1)
    print(f"\nOK: version {new['version']}, {len(new['bsd'])} BS years, "
          f"{len(new['fest'])} festivals, {len(warnings)} warning(s).")


if __name__ == "__main__":
    main()
