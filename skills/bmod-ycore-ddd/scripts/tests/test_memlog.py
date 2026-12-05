import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "memlog.py"


class MemlogTest(unittest.TestCase):
    """The commands the workshop skills call: init and append on an explicit --path."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / "ddd" / "big-picture.memlog.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_log(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--path", str(self.log)],
                              capture_output=True, text=True)

    def test_init_then_append_keeps_order_and_frontmatter(self):
        self.assertEqual(self.run_log("init", "--field", "topic=Shop").returncode, 0)
        for text in ("first", "second"):
            proc = self.run_log("append", "--type", "decision", "--by", "user", "--text", text)
            self.assertEqual(proc.returncode, 0, proc.stderr)
        content = self.log.read_text(encoding="utf-8")
        self.assertIn("topic: Shop", content)
        self.assertLess(content.index("(decision by user) first"), content.index("(decision by user) second"))

    def test_init_refuses_an_existing_log(self):
        self.run_log("init")
        self.assertNotEqual(self.run_log("init").returncode, 0)


if __name__ == "__main__":
    unittest.main()
