#!/usr/bin/env python3
"""ratecard.py - a sponsorship rate card from a channel's own recent views.

    python3 ratecard.py --views 1200,950,3100,870,1400 --cpm 20-35
    python3 ratecard.py --views views.txt --cpm 25 --json      # one view count per line

The price is the MEDIAN of recent long-form views times the CPM range the creator chose, per 1,000
views. The median, not the mean, so one viral video does not set a price the next one cannot hit.

  dedicated    the whole video is about the sponsor            1.0x the base
  integration  a 60 to 90 second segment inside a video        0.6x the base
  mention      a 15 to 30 second read                          0.3x the base

The multipliers are a starting structure, not market data. The CPM is the creator's call: this tool
never supplies one, because a made-up CPM is a made-up price.
"""
import json, os, re, statistics, sys

# --- safety helpers: local files only, bounded size, clean errors instead of tracebacks ---
MAX_BYTES = 1 * 1024 * 1024

def die(msg, code=2):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)

def opt(args, name):
    if name not in args: return None
    i = args.index(name)
    if i + 1 >= len(args) or args[i + 1].startswith("--"): die(f"{name} needs a value")
    return args[i + 1]

def parse_views(raw):
    if os.path.isfile(raw):
        if os.path.getsize(raw) > MAX_BYTES: die(f"{raw!r} is larger than 1 MB")
        with open(raw, encoding="utf-8-sig", errors="replace") as fh: raw = fh.read()
    parts = [p for p in re.split(r"[\s,;]+", raw.replace("_", "")) if p]
    try: views = [float(p) for p in parts]
    except ValueError: die("--views must be numbers, separated by commas or one per line")
    if any(v < 0 or v != v or v == float("inf") for v in views): die("view counts must be 0 or more")
    if not 3 <= len(views) <= 500: die("give between 3 and 500 recent videos (10 is a good number)")
    return views

def parse_cpm(raw):
    m = re.fullmatch(r"\s*\$?(\d+(?:\.\d+)?)\s*(?:-\s*\$?(\d+(?:\.\d+)?))?\s*", raw or "")
    if not m: die("--cpm must be a number or a range like 20-35")
    lo = float(m.group(1)); hi = float(m.group(2) or m.group(1))
    if lo > hi: lo, hi = hi, lo
    if lo <= 0 or hi > 1000: die("--cpm must be above 0 and at most 1000")
    return lo, hi

TIERS = [("dedicated", 1.0, "the whole video is about the sponsor"),
         ("integration", 0.6, "a 60 to 90 second segment"),
         ("mention", 0.3, "a 15 to 30 second read")]

def card(views, lo, hi):
    med = statistics.median(views)
    base_lo, base_hi = med * lo / 1000, med * hi / 1000
    return {"videos": len(views), "median_views": round(med), "cpm": [lo, hi],
            "tiers": [{"name": n, "low": round(base_lo * k), "high": round(base_hi * k), "what": w}
                      for n, k, w in TIERS],
            "note": "a range to quote, not a promise of views"}

def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    v, c = opt(a, "--views"), opt(a, "--cpm")
    if not v or not c: print(__doc__); sys.exit(1)
    views = parse_views(v); lo, hi = parse_cpm(c)
    r = card(views, lo, hi)
    if as_json: print(json.dumps(r, indent=1)); return
    print(f"\n  median {r['median_views']:,} views across {r['videos']} videos, CPM ${lo:g}-${hi:g}\n")
    for t in r["tiers"]:
        print(f"    {t['name']:<12} ${t['low']:>7,} - ${t['high']:>7,}   {t['what']}")
    print("\n  Quote the range and negotiate from the top. Never promise a view count.\n")

if __name__ == "__main__":
    main()
