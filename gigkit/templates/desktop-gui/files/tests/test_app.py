"""Check how the window uses runner.py, with stand-in widgets (no display needed)."""

import unittest
from pathlib import Path
from unittest import mock

import app

SAMPLE = Path(__file__).resolve().parent.parent / "sample" / "input.txt"


class Variable:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


class AppTests(unittest.TestCase):
    def setUp(self):
        tk = mock.Mock()
        tk.StringVar = Variable
        tk.Button.side_effect = lambda *args, **kwargs: mock.Mock()
        self.root, self.filedialog = mock.MagicMock(), mock.Mock()
        self.app = app.App(self.root, tk, self.filedialog)

    def finish(self):
        self.assertTrue(self.app.job.wait(30))
        self.app.poll()

    def test_run_shows_result(self):
        self.app.path.set(str(SAMPLE))
        self.app.run()
        self.app.run_button.configure.assert_called_with(state="disabled")
        self.finish()
        self.assertIn("Lines: 4", self.app.result.insert.call_args.args[1])
        self.assertEqual(self.app.status.get(), "Finished.")
        self.app.run_button.configure.assert_called_with(state="normal")
        self.assertIsNone(self.app.job)

    def test_run_without_file(self):
        self.app.run()
        self.assertEqual(self.app.status.get(), "Choose a file first.")
        self.assertIsNone(self.app.job)

    def test_cancelled_browse_keeps_path(self):
        self.app.path.set("kept")
        self.filedialog.askopenfilename.return_value = ""
        self.app.browse()
        self.assertEqual(self.app.path.get(), "kept")
        self.filedialog.askopenfilename.return_value = str(SAMPLE)
        self.app.browse()
        self.assertEqual(self.app.path.get(), str(SAMPLE))

    def test_closing_stops_the_script(self):
        job = self.app.job = mock.Mock()
        self.app.close()
        job.stop.assert_called_once_with()
        self.root.destroy.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
