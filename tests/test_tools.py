"""Smoke and safety tests for the seven Python tools. Standard library only.

    python3 -m unittest discover -s tests -v
"""
import json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "skills")

SRT = """1
00:00:00,000 --> 00:00:04,000
So today I want to show you how I edit videos

2
00:00:05,500 --> 00:00:06,000
um

3
00:00:06,100 --> 00:00:10,000
So today I want to show you how I edit faster

4
00:00:10,200 --> 00:00:20,000
The first thing is the timeline and the timeline shortcuts

5
00:00:24,000 --> 00:00:36,000
Next we talk about colour grading and colour correction looks

6
00:00:41,000 --> 00:00:55,000
Finally exporting settings bitrate and upload formats for youtube

7
00:00:56,000 --> 00:01:10,000
That wraps up exporting so thanks for watching this one
"""

def run(tool, *args):
    p = subprocess.run([sys.executable, "-I", os.path.join(SK, tool), *args],
                       capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr

class Tools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = self.tmp.name
    def tearDown(self): self.tmp.cleanup()
    def write(self, name, text):
        p = os.path.join(self.d, name)
        with open(p, "w", encoding="utf-8") as fh: fh.write(text)
        return p

    def test_hookscore(self):
        code, out, _ = run("yt-script/hookscore.py", "--hook", "You are losing 3 hours a week to this", "--json")
        self.assertEqual(code, 0)
        r = json.loads(out)[0]
        self.assertTrue(0 <= r["verdict"] <= 100)

    def test_title_duplicate(self):
        code, out, _ = run("yt-package/title.py", "--title", "I tried 7 editors", "--thumb", "7 EDITORS", "--json")
        self.assertEqual(code, 0)
        self.assertIn("duplicate", [k for k, _ in json.loads(out)[0]["issues"]])

    def test_deadair(self):
        code, out, _ = run("yt-edit/deadair.py", self.write("t.srt", SRT), "--json")
        self.assertEqual(code, 0)
        kinds = {c["kind"] for c in json.loads(out)["cuts"]}
        self.assertTrue({"DEAD", "FILLER", "REPEAT"} <= kinds)

    def test_chapters(self):
        code, out, _ = run("yt-chapters/chapters.py", self.write("t.srt", SRT), "--target", "3", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["chapters"][0]["start"], 0)

    def test_retention(self):
        rows = "\n".join(f"{i},{100 - i * 0.5 - (12 if i > 50 else 0)}" for i in range(0, 101, 5))
        code, out, _ = run("yt-retention/retention.py", self.write("r.csv", rows), "--duration", "600", "--json")
        self.assertEqual(code, 0)
        self.assertGreater(len(json.loads(out)["cliffs"]), 0)

    def test_swipe(self):
        vids = [{"channel": "A", "title": f"v{i}", "views": v} for i, v in enumerate([100, 120, 90, 110, 900])]
        code, out, _ = run("yt-viral/swipe.py", self.write("v.json", json.dumps(vids)), "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["outliers"][0]["views"], 900)

    def test_ratecard_uses_median(self):
        code, out, _ = run("yt-sponsor/ratecard.py", "--views", "1000,1000,1000,1000,90000", "--cpm", "20-30", "--json")
        self.assertEqual(code, 0)
        r = json.loads(out)
        self.assertEqual(r["median_views"], 1000)
        self.assertEqual(r["tiers"][0]["low"], 20)

    # --- safety: bad input exits cleanly with code 2 and a message, never a traceback ---
    def assertCleanError(self, tool, *args):
        code, out, err = run(tool, *args)
        self.assertEqual(code, 2, (out, err))
        self.assertIn("error:", err)
        self.assertNotIn("Traceback", err)

    def test_bad_flags(self):
        srt = self.write("t.srt", SRT)
        self.assertCleanError("yt-edit/deadair.py", srt, "--floor", "abc")
        self.assertCleanError("yt-edit/deadair.py", srt, "--floor")
        self.assertCleanError("yt-chapters/chapters.py", srt, "--target", "999")
        self.assertCleanError("yt-sponsor/ratecard.py", "--views", "1,2,x", "--cpm", "20")
        self.assertCleanError("yt-sponsor/ratecard.py", "--views", "1,2,3", "--cpm", "-5")

    def test_bad_files(self):
        self.assertCleanError("yt-viral/swipe.py", self.write("b.json", "{not json"))
        self.assertCleanError("yt-edit/deadair.py", self.write("b.json", "[{\"start\": \"x\"}]"))
        self.assertCleanError("yt-retention/retention.py", self.write("r.csv", "1,2\n" * 10), "--transcript", os.path.join(self.d, "missing.srt"))

    def test_oversized_file_refused(self):
        big = os.path.join(self.d, "big.srt")
        with open(big, "wb") as fh: fh.truncate(26 * 1024 * 1024)
        self.assertCleanError("yt-edit/deadair.py", big)

if __name__ == "__main__":
    unittest.main()
