"""Cover the check paths tests/test_check.py does not reach."""

import os
import shutil
from unittest import mock

from gigkit import check
from gigkit.errors import GigkitError
from tests.test_check import CheckCase


class WorkFolderTests(CheckCase):
    def test_work_that_is_a_file_is_an_error(self):
        shutil.rmtree(self.work)
        self.work.write_text("not a folder", encoding="utf-8")
        with self.assertRaisesRegex(GigkitError, "is not a folder"):
            check.check("order-1")

    def test_work_that_is_a_symlink_is_an_error(self):
        real = self.tmp / "elsewhere"
        shutil.move(str(self.work), str(real))
        self.work.symlink_to(real, target_is_directory=True)
        with self.assertRaisesRegex(GigkitError, "is not a folder"):
            check.check("order-1")

    def test_missing_work_is_an_error(self):
        shutil.rmtree(self.work)
        with self.assertRaisesRegex(GigkitError, "is not a folder"):
            check.check("order-1")


class ScanGapTests(CheckCase):
    def test_unreadable_folder_is_an_error_not_a_pass(self):
        locked = self.work / "locked"
        self.write("locked/a.py", "x = 1\n")
        real_scandir = os.scandir

        def scandir(path="."):
            if os.fspath(path) == str(locked):
                raise PermissionError(13, "Permission denied", str(locked))
            return real_scandir(path)

        # Running as root defeats chmod, so make the listing fail directly.
        with mock.patch("os.scandir", scandir):
            with self.assertRaises(PermissionError):
                check.check("order-1")
            code, out, err = self.run_cli("check", "order-1")
        self.assertEqual(code, 1)
        self.assertNotIn("clean", out)
        self.assertIn("gigkit: error:", err)

    def test_fifo_is_not_a_regular_file(self):
        os.mkfifo(self.work / "pipe")
        self.assertEqual(self.report(), ["work/pipe: not a regular file"])
