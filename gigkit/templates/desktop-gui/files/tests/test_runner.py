import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

import runner
import script

SAMPLE = Path(__file__).resolve().parent.parent / "sample" / "input.txt"


class TempCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def make(self, name, content):
        path = self.tmp / name
        path.write_text(content, encoding="utf-8")
        return path

    def finish(self, command):
        job = runner.Job(command)
        self.addCleanup(job.wait, 30)
        self.addCleanup(job.stop)
        self.assertTrue(job.wait(30))
        return job


class ScriptTests(TempCase):
    def run_main(self, path):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = script.main([str(path)])
        return code, out.getvalue(), err.getvalue()

    def test_report(self):
        self.assertEqual(script.report("one two\nthree\n"),
                         "Lines: 2\nWords: 3\nCharacters: 14\n")

    def test_bad_input(self):
        latin = self.tmp / "latin.txt"
        latin.write_bytes(b"caf\xe9")
        for path in (latin, self.tmp / "missing.txt"):
            with self.subTest(path=path.name):
                code, out, err = self.run_main(path)
                self.assertEqual((code, out), (1, ""))
                self.assertIn("error:", err)


class RunnerTests(TempCase):
    def test_runs_script_on_chosen_file(self):
        job = self.finish(runner.build_command(str(SAMPLE)))
        self.assertEqual(job.status(), "Finished.")
        self.assertIn("Lines: 4", job.output)

    def test_path_with_spaces_and_accents(self):
        path = self.make("my café file.txt", "one two")
        job = self.finish(runner.build_command(str(path)))
        self.assertIn("Words: 2", job.output)

    def test_requires_an_existing_file(self):
        for chosen in ("", "   ", str(self.tmp), str(self.tmp / "missing.txt")):
            with self.subTest(chosen=chosen):
                with self.assertRaises(ValueError):
                    runner.build_command(chosen)

    def test_failure_shows_all_output_in_order(self):
        path = self.make("fail.py", "import sys\nprint('first é')\n"
                         "print('second', file=sys.stderr)\nsys.exit(3)\n")
        job = self.finish([sys.executable, "-u", str(path)])
        self.assertEqual(job.output, "first é\nsecond\n")
        self.assertEqual(job.status(), "The script failed (exit code 3).")

    def test_script_asking_for_input_does_not_hang(self):
        job = self.finish([sys.executable, "-c", "input()"])
        self.assertIn("EOFError", job.output)

    def test_stop(self):
        job = runner.Job([sys.executable, "-c", "import time; time.sleep(60)"])
        job.stop()
        self.assertTrue(job.wait(30))
        self.assertEqual(job.status(), "Stopped.")


if __name__ == "__main__":
    unittest.main()
