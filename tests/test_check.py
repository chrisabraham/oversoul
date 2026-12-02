"""The checker against the sample house, the empty template, and a house with every mistake in it."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SAMPLE = REPO / "examples" / "sample-house"


def run(*args):
    result = subprocess.run([sys.executable, str(REPO / "tools" / "check.py"), *map(str, args)],
                            capture_output=True, text=True)
    return result.returncode, result.stdout


class Check(unittest.TestCase):
    def test_template_and_sample_are_clean(self):
        self.assertEqual(run(REPO)[0], 0)
        code, out = run(SAMPLE, "--today", "2026-05-01")
        self.assertEqual(code, 0, out)
        self.assertIn("4 profiles, 1 digests", out)

    def test_every_mistake_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            house = Path(tmp) / "house"
            shutil.copytree(SAMPLE, house)
            mina = house / "people" / "mina-shah-tidewater-kayak-tours.md"
            text = mina.read_text().replace("- **Contact OK (2026-04-22):** yes\n", "")
            mina.write_text(text + "- Site login: password: hunter2\n- Call her back next week\n")
            (house / "people" / "mina-shah-copy.md").write_text("# Mina again\n\n- mina@tidewaterkayak.example\n")
            (house / "projects" / "orphan.md").write_text("# Orphan\n\n- **Client profile:** [x](../people/nobody.md)\n")
            code, out = run(house, "--today", "2026-05-01")
        self.assertEqual(code, 1)
        for expected in ("no Contact OK line", "looks like a password (value not shown)", "possible duplicate",
                         "doesn't list mina-shah-copy.md", "people/nobody.md, which doesn't exist",
                         'relative date "next week"'):
            self.assertIn(expected, out)
        self.assertNotIn("hunter2", out)

    def test_staleness_and_denylist(self):
        code, out = run(SAMPLE, "--today", "2026-07-01")
        self.assertEqual(code, 0)
        self.assertIn("over 30 days old", out)
        self.assertNotIn("lee-park", out)          # a closed record is never stale
        with tempfile.TemporaryDirectory() as tmp:
            deny = Path(tmp) / "deny.txt"
            deny.write_text("# real names\nTidewater\n")
            code, out = run(SAMPLE, "--today", "2026-05-01", "--denylist", deny)
        self.assertEqual(code, 1)
        self.assertIn("a denylisted word (not shown)", out)
        self.assertNotIn("Tidewater\n", out.split("\n", 1)[1])


if __name__ == "__main__":
    unittest.main()
