import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import main

SAMPLE = Path(__file__).resolve().parent.parent / "sample" / "input.txt"


class MainTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main.main([str(arg) for arg in argv])
        return code, err.getvalue()

    def test_summarize(self):
        self.assertEqual(
            main.summarize("Tea, tea and don't.\nAnd TEA", top=2),
            "Lines: 2\nWords: 6\nMost common words:\n  tea: 3\n  and: 2\n")

    def test_empty_text(self):
        self.assertEqual(main.summarize(""),
                         "Lines: 0\nWords: 0\nMost common words:\n")

    def test_sample_input(self):
        output = self.tmp / "new-folder" / "summary.txt"
        self.assertEqual(self.run_main(SAMPLE, "-o", output), (0, ""))
        self.assertIn("  text: 3", output.read_text(encoding="utf-8"))

    def test_missing_input(self):
        output = self.tmp / "summary.txt"
        code, err = self.run_main(self.tmp / "missing.txt", "-o", output)
        self.assertEqual(code, 1)
        self.assertIn("error:", err)
        self.assertFalse(output.exists())

    def test_non_utf8_input(self):
        path = self.tmp / "latin.txt"
        path.write_bytes(b"caf\xe9")
        code, err = self.run_main(path, "-o", self.tmp / "summary.txt")
        self.assertEqual(code, 1)
        self.assertIn("not UTF-8", err)

    def test_never_overwrites_input(self):
        path = self.tmp / "input.txt"
        path.write_text("keep me", encoding="utf-8")
        code, _ = self.run_main(path, "-o", path)
        self.assertEqual(code, 1)
        self.assertEqual(path.read_text(encoding="utf-8"), "keep me")


if __name__ == "__main__":
    unittest.main()
