#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it.

    python3 title.py --title "..." --thumb "AI RAN IT"
    python3 title.py titles.txt            # one per line, ranked
    python3 title.py --title "..." --json

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures - a desktop truncation loses the
tail, a mobile one can lose the subject.
"""
import json, re, sys, os

# --- safety helpers: local files only, bounded size, clean errors instead of tracebacks ---
MAX_BYTES = 25 * 1024 * 1024  # refuse inputs over 25 MB
MAX_LINES = 5000              # refuse absurdly long batch files

def die(msg, code=2):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)

def read_text(path):
    """Read a local text file: must be a regular file under MAX_BYTES. Never executes anything."""
    if not os.path.isfile(path): die(f"{path!r} is not a readable file")
    if os.path.getsize(path) > MAX_BYTES: die(f"{path!r} is larger than {MAX_BYTES // 1048576} MB")
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()

def opt(args, name, cast=str, default=None, lo=None, hi=None):
    """Value of a --flag, validated. Missing value or out-of-range input exits with a clear message."""
    if name not in args: return default
    i = args.index(name)
    if i + 1 >= len(args) or args[i + 1].startswith("--"): die(f"{name} needs a value")
    try: v = cast(args[i + 1])
    except ValueError: die(f"{name} got {args[i + 1]!r}, which is not valid here")
    if lo is not None and v < lo: die(f"{name} must be at least {lo}")
    if hi is not None and v > hi: die(f"{name} must be at most {hi}")
    return v

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","ultimate","best","powerful",
         "secret","revolutionary","mindblowing","epic","perfect","complete","everything"}
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why"}

def words(t): return re.findall(r"[a-z0-9']+", t.lower())

def check(title, thumb=None):
    t = title.strip()
    n = len(t)
    issues, good = [], []
    if n > HARD: issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP: issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else: good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(caps) > 2: issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps: good.append(f"{len(caps)} all-caps word for emphasis")
    v = [w for w in words(t) if w in VAGUE]
    if v: issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    nums = re.findall(r"\d[\d,.]*%?", t)
    if nums: good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    else: issues.append(("no-number", "no number, date or name - the most reliable single fix"))
    if t.endswith("?"): good.append("open question in the title")
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front: issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb:
        tw, hw = set(words(t)) - STOP, set(words(thumb)) - STOP
        shared = tw & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        else:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 4:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - three is the ceiling at feed size"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = opt(a, "--thumb")
    if "--title" in a:
        rows = [check(opt(a, "--title"), thumb)]
    elif a and os.path.exists(a[0]):
        lines = [l for l in read_text(a[0]).splitlines() if l.strip()]
        if len(lines) > MAX_LINES: die(f"more than {MAX_LINES} titles in one file")
        rows = [check(l[:500], thumb) for l in lines]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
