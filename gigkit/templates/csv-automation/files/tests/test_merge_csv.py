import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

import merge_csv

SAMPLE = Path(__file__).resolve().parent.parent / "sample"


class MergeCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.output = self.tmp / "out" / "merged.csv"
        self.report = self.tmp / "out" / "report.txt"

    def write(self, name, content, encoding="utf-8"):
        path = self.tmp / name
        path.write_bytes(content.encode(encoding))
        return path

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        argv = [*argv, "-o", self.output, "--report", self.report]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = merge_csv.main([str(arg) for arg in argv])
        return code, err.getvalue()

    def merged(self, delimiter=","):
        with self.output.open(newline="", encoding="utf-8-sig") as handle:
            return list(csv.reader(handle, delimiter=delimiter))

    def assert_rejected(self, content, message):
        code, err = self.run_main(self.write("in.csv", content))
        self.assertEqual(code, 1)
        self.assertIn(message, err)
        self.assertFalse(self.output.exists())


class SampleTests(MergeCase):
    def test_merges_sample_folder(self):
        self.assertEqual(self.run_main(SAMPLE), (0, ""))
        self.assertEqual(self.merged(), [
            ["Order ID", "Product", "Quantity", "City", "Note"],
            ["A-001", "Notebook", "2", "Springfield", ""],
            ["A-002", "Pencil set", "1", "", ""],
            ["A-003", "Desk lamp", "1", "Riverton", ""],
            ["A-004", "Stapler", "3", "", "Gift wrap, please"],
            ["A-005", "Notebook", "1", "", ""],
        ])
        report = self.report.read_text(encoding="utf-8")
        for line in ("Files read: 2", "Rows read: 7", "Blank rows removed: 1",
                     "Duplicate rows removed: 1", "Rows written: 5",
                     "  City: 3 empty values"):
            self.assertIn(line, report.splitlines())


class CleaningTests(MergeCase):
    def test_matches_headers_and_finds_duplicates_across_files(self):
        first = self.write("a.csv", "﻿Full  Name,Code\r\nSam,007\r\n")
        second = self.write("b.csv", "code, full name ,Extra\n007,Sam,\n")
        self.assertEqual(self.run_main(first, second), (0, ""))
        self.assertEqual(self.merged(),
                         [["Full Name", "Code", "Extra"], ["Sam", "007", ""]])

    def test_short_rows_and_trailing_commas(self):
        path = self.write("a.csv", "a,b,\n1\n2,3,,,\n")
        self.assertEqual(self.run_main(path), (0, ""))
        self.assertEqual(self.merged(), [["a", "b"], ["1", ""], ["2", "3"]])

    def test_other_delimiter_and_encoding(self):
        path = self.write("a.csv", "name;city\nZoë;Köln\n", "cp1252")
        self.assertEqual(
            self.run_main(path, "--delimiter", ";", "--encoding", "cp1252"), (0, ""))
        self.assertEqual(self.merged(";"), [["name", "city"], ["Zoë", "Köln"]])


class ErrorTests(MergeCase):
    def test_extra_value_is_not_dropped(self):
        self.assert_rejected("a,b\n1,2,3\n", "without a header")

    def test_value_under_empty_header_is_not_dropped(self):
        self.assert_rejected("a,,b\n1,2,3\n", "without a header")

    def test_repeated_column(self):
        self.assert_rejected("a,A\n1,2\n", "appears twice")

    def test_empty_file(self):
        self.assert_rejected("", "header row")

    def test_unclosed_quote(self):
        self.assert_rejected('a,b\n"1,2\n3,4\n', "unexpected end of data")

    def test_wrong_encoding(self):
        code, err = self.run_main(self.write("a.csv", "a\né\n", "cp1252"))
        self.assertEqual(code, 1)
        self.assertIn("--encoding", err)

    def test_unknown_encoding(self):
        code, err = self.run_main(SAMPLE, "--encoding", "nope")
        self.assertEqual(code, 1)
        self.assertIn("unknown encoding", err)

    def test_missing_input_and_empty_folder(self):
        for path in (self.tmp / "missing.csv", self.tmp):
            with self.subTest(path=path):
                code, err = self.run_main(path)
                self.assertEqual(code, 1)
                self.assertIn("error:", err)

    def test_never_overwrites_an_input(self):
        path = self.write("a.csv", "a\n1\n")
        for flag in ("output", "report"):
            with self.subTest(flag=flag):
                self.output = self.tmp / "merged.csv"
                self.report = self.tmp / "report.txt"
                setattr(self, flag, path)
                code, err = self.run_main(path)
                self.assertEqual(code, 1)
                self.assertIn("is an input file", err)
                self.assertEqual(path.read_text(encoding="utf-8"), "a\n1\n")

    def test_output_and_report_must_differ(self):
        self.report = self.output
        code, err = self.run_main(SAMPLE)
        self.assertEqual(code, 1)
        self.assertIn("different files", err)


if __name__ == "__main__":
    unittest.main()
