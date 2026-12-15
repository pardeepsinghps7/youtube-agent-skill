#!/usr/bin/env python3
"""deadair.py - an edit decision list from a timestamped transcript.

    python3 deadair.py transcript.srt            # or .vtt, or whisper .json
    python3 deadair.py transcript.srt --floor 0.35 --json

Finds three things and prints the cuts as a list you can act on, newest problem first:
  DEAD    gaps between spoken cues longer than the floor
  FILLER  cues that are only filler ("um", "so yeah", "basically")
  REPEAT  a sentence restarted - the second take of the same opening

WHAT IT DOES NOT DO. It does not cut the file. It prints an EDL, the total it would remove, and the
runtime you would land on, and you apply it in whatever editor you use. Nothing here touches media.
"""
import json, os, re, sys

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

FILLER_ONLY = re.compile(r"^[\s,.-]*((um+|uh+|er+|ah+|so|okay|ok|right|yeah|like|anyway|basically|"
                         r"actually|you know|i mean|let me see|hold on)[\s,.-]*)+$", re.I)

def parse_ts(s):
    s = s.strip().replace(",", ".")
    p = s.split(":")
    try:
        if len(p) == 3: return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2])
        if len(p) == 2: return int(p[0]) * 60 + float(p[1])
        return float(p[0])
    except ValueError:
        die(f"could not read the timestamp {s!r}")

def load(path):
    raw = read_text(path)
    if path.lower().endswith(".json"):
        try: d = json.loads(raw)
        except ValueError as e: die(f"{path!r} is not valid JSON ({e})")
        segs = d if isinstance(d, list) else d.get("segments", []) if isinstance(d, dict) else []
        out = []
        for s in segs:
            try: out.append((float(s["start"]), float(s["end"]), str(s.get("text") or "").strip()))
            except (KeyError, TypeError, ValueError, AttributeError):
                die("every whisper segment needs numeric 'start' and 'end'")
        return out
    cues, cur = [], None
    for line in raw.splitlines():
        m = re.match(r"\s*(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)", line)
        if m:
            cur = [parse_ts(m.group(1)), parse_ts(m.group(2)), []]
            cues.append(cur)
        elif cur is not None and line.strip() and not line.strip().isdigit():
            cur[2].append(line.strip())
    return [(a, b, " ".join(t)) for a, b, t in cues if t]

def norm(t): return re.sub(r"[^a-z ]", "", t.lower()).split()

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    floor = opt(a, "--floor", float, 0.45, lo=0.05, hi=30)
    a = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(1)
    cues = load(a[0])
    if not cues: print("no cues found - is this an srt, vtt or whisper json?"); sys.exit(1)
    dur = cues[-1][1]
    cuts = []
    for i, (s, e, t) in enumerate(cues):
        if FILLER_ONLY.match(t):
            cuts.append({"kind": "FILLER", "start": s, "end": e, "why": t.strip()[:48]})
        if i:
            gap = s - cues[i - 1][1]
            if gap > floor:
                keep = floor / 2
                cuts.append({"kind": "DEAD", "start": round(cues[i - 1][1] + keep, 3),
                             "end": round(s - keep, 3), "why": f"{gap:.2f}s gap"})
        # A restart is compared against the last cue that was actually SPEECH. Comparing against
        # the literal previous cue misses every retake with an "um" between the two attempts, which
        # is most of them.
        if t.strip() and not FILLER_ONLY.match(t):
            j = i - 1
            while j >= 0 and (FILLER_ONLY.match(cues[j][2]) or not cues[j][2].strip()): j -= 1
            if j >= 0:
                a1, b1 = norm(cues[j][2])[:5], norm(t)[:5]
                if len(a1) >= 3 and a1 == b1:
                    cuts.append({"kind": "REPEAT", "start": cues[j][0], "end": cues[j][1],
                                 "why": f'restart of "{" ".join(a1)}"'})
    cuts = [c for c in cuts if c["end"] > c["start"]]
    cuts.sort(key=lambda c: c["start"])
    removed = sum(c["end"] - c["start"] for c in cuts)
    if as_json:
        print(json.dumps({"source": a[0], "duration": dur, "cuts": cuts,
                          "removed": round(removed, 3), "out": round(dur - removed, 3)}, indent=1)); return
    print(f"\n  {a[0]}   {dur:.2f}s in, {len(cues)} cues, dead-air floor {floor}s\n")
    for c in cuts:
        print(f"    {c['kind']:<7} {c['start']:8.2f} -> {c['end']:8.2f}   {c['end']-c['start']:5.2f}s   {c['why']}")
    pct = removed / dur * 100 if dur > 0 else 0.0
    print(f"\n  {len(cuts)} cuts, {removed:.2f}s removed, {dur - removed:.2f}s out "
          f"({pct:.1f}% shorter)\n")

if __name__ == "__main__":
    main()
