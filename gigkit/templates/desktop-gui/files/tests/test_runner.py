import contextlib
import io
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

import runner
import script

SAMPLE = Path(__file__).resolve().parent.parent / "sample" / "input.txt"

# A script that starts a program sharing its output, then writes the marker file.
STARTS_CHILD = """\
import subprocess
import sys
import time
from pathlib import Path

subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])
Path(sys.argv[1]).write_text('started', encoding='utf-8')
"""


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

    def test_only_cr_lf_and_crlf_end_a_line(self):
        path = self.tmp / "form_feed.txt"
        path.write_bytes(b"a\r\nb\rc\x0cd\n")
        code, out, err = self.run_main(path)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, "Lines: 3\nWords: 4\nCharacters: 8\n")

    def test_bad_input(self):
        latin = self.tmp / "latin.txt"
        latin.write_bytes(b"caf\xe9")
        for path in (latin, self.tmp / "missing.txt"):
            with self.subTest(path=path.name):
                code, out, err = self.run_main(path)
                self.assertEqual((code, out), (1, ""))
                self.assertIn("error:", err)

    def test_utf16_without_byte_order_mark(self):
        for encoding in ("utf-16-le", "utf-16-be"):
            with self.subTest(encoding=encoding):
                path = self.tmp / f"{encoding}.txt"
                path.write_bytes("one two\n".encode(encoding))
                code, out, err = self.run_main(path)
                self.assertEqual((code, out), (1, ""))
                self.assertEqual(err, f"error: {path} is not UTF-8 text. "
                                 "Save the file as UTF-8, then run it again.\n")

    def test_utf16_with_byte_order_mark(self):
        for bom, encoding in ((b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be")):
            with self.subTest(encoding=encoding):
                path = self.tmp / f"bom-{encoding}.txt"
                path.write_bytes(bom + "one two\n".encode(encoding))
                code, out, err = self.run_main(path)
                self.assertEqual((code, out), (1, ""))
                self.assertEqual(err, f"error: {path} is not UTF-8 text. "
                                 "Save the file as UTF-8, then run it again.\n")


class RunnerTests(TempCase):
    def test_runs_script_on_chosen_file(self):
        job = self.finish(runner.build_command(str(SAMPLE)))
        self.assertEqual(job.status(), "Finished.")
        self.assertIn("Lines: 4", job.output)

    def test_path_with_spaces_and_accents(self):
        path = self.make("my café file.txt", "one two")
        job = self.finish(runner.build_command(str(path)))
        self.assertIn("Words: 2", job.output)

    def test_quoted_path(self):
        path = self.make("my café file.txt", "one two")
        command = runner.build_command(f'"{path}"')
        self.assertEqual(command[-1], str(path.absolute()))
        job = self.finish(command)
        self.assertEqual(job.status(), "Finished.")
        self.assertIn("Words: 2", job.output)

    def test_requires_an_existing_file(self):
        missing = self.tmp / "missing.txt"
        for chosen in ("", "   ", str(self.tmp), str(missing), f'"{missing}"'):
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

    def start_with_child(self, code):
        """Run the code and return the job once its child program has started."""
        path = self.make("parent.py", code)
        marker = self.tmp / "marker"
        job = runner.Job([sys.executable, "-u", str(path), str(marker)])
        self.addCleanup(job.wait, 90)
        self.addCleanup(job.stop)
        deadline = time.monotonic() + 30
        while not marker.exists():
            self.assertLess(time.monotonic(), deadline, "the child did not start")
            time.sleep(0.05)
        return job

    def test_stop_ends_programs_the_script_started(self):
        job = self.start_with_child(STARTS_CHILD + "time.sleep(60)\n")
        job.stop()
        self.assertTrue(job.wait(10))
        self.assertEqual(job.status(), "Stopped.")

    @unittest.skipIf(os.name == "nt", "taskkill cannot follow a script that has exited")
    def test_stop_after_the_script_has_exited(self):
        job = self.start_with_child(STARTS_CHILD)
        job._process.wait(10)  # the script itself has ended
        self.assertFalse(job.done())  # its child still holds the output open
        job.stop()
        self.assertTrue(job.wait(10))
        self.assertEqual(job.status(), "Stopped.")


if __name__ == "__main__":
    unittest.main()
