import contextlib
import csv
import io
import os
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

import merge_csv

SAMPLE = Path(__file__).resolve().parent.parent / "sample"
SHIPPED_TOTALS = merge_csv.TOTAL_COLUMNS


class MergeCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.output = self.tmp / "out" / "merged.csv"
        self.report = self.tmp / "out" / "report.txt"
        self.total()  # most tests have no column to add up

    def total(self, *columns):
        patcher = mock.patch.object(merge_csv, "TOTAL_COLUMNS", list(columns))
        patcher.start()
        self.addCleanup(patcher.stop)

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


class AmountTests(unittest.TestCase):
    def test_accepted_amounts(self):
        cases = {
            "0": "0", "7": "7", "007": "7", "2.5": "2.5", ".5": "0.5",
            "1234.50": "1234.50", "$5": "5", "$1,234.50": "1234.50",
            "1,234": "1234", "12,345,678.9": "12345678.9",
            "-3": "-3", "+3": "3", "-$1,234.50": "-1234.50",
            # More digits than Decimal's default precision must not be rounded.
            "1234567890123456789012345678901.25":
                "1234567890123456789012345678901.25",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(merge_csv.parse_amount(value), Decimal(expected))

    def test_empty_value_is_not_an_amount_or_an_error(self):
        self.assertIsNone(merge_csv.parse_amount(""))

    def test_rejected_values(self):
        for value in (
                # decimal commas and misplaced thousands separators
                "1,50", "$1,50", "0,500", "1.234,50", "1,2345", "12,34,567",
                "1234,567", ",500", "1,234,", "1 234",
                # other notations
                "abc", "N/A", "NaN", "Infinity", "1e3", "1_000", "5.", "1.2.3",
                "١٢",
                # signs and currency in other places
                "$", "-", "$-5", "5$", "$$5", "$ 5", "--5", "(5.00)", "5-",
                "€5", "USD 5", "5%"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    merge_csv.parse_amount(value)


class SampleTests(MergeCase):
    def test_merges_sample_folder(self):
        self.total(*SHIPPED_TOTALS)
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
                     "  City: 3 empty values",
                     "  Quantity: 8 (0 empty values not added)"):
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


class EncodingTests(MergeCase):
    def assert_stops(self, data, *options):
        path = self.tmp / "in.csv"
        path.write_bytes(data)
        code, err = self.run_main(path, *options)
        self.assertEqual(code, 1)
        self.assertIn("CSV UTF-8", err)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.report.exists())

    def test_encoding_option_leaves_utf8_files_alone(self):
        files = [self.write("a.csv", "name,city\nZoë,Köln\n", "utf-8-sig"),
                 self.write("b.csv", "name,city\nChloë,Genève\n"),
                 self.write("c.csv", "name,city\nRené,Zürich\n", "cp1252")]
        self.assertEqual(self.run_main(*files, "--encoding", "cp1252"), (0, ""))
        self.assertEqual(self.merged(), [["name", "city"], ["Zoë", "Köln"],
                                         ["Chloë", "Genève"], ["René", "Zürich"]])
        report = self.report.read_text(encoding="utf-8")
        self.assertIn("a.csv: 1 data rows, read as UTF-8", report)
        self.assertIn("c.csv: 1 data rows, read as cp1252", report)

    def test_utf16_and_utf32_stop(self):
        for encoding in ("utf-16", "utf-16-le", "utf-16-be", "utf-32"):
            data = "name,city\nZoë,Köln\n".encode(encoding)
            for options in ((), ("--encoding", "cp1252")):
                with self.subTest(encoding=encoding, options=options):
                    self.assert_stops(data, *options)

    def test_utf16_mark_without_nul_bytes_stops(self):
        self.assert_stops("日本".encode("utf-16"), "--encoding", "cp1252")

    def test_mixed_or_damaged_utf8_stops(self):
        mixed = "name\nZoë\n".encode("utf-8") + "René\n".encode("cp1252")
        marked = b"\xef\xbb\xbfname\nRen\xe9\n"
        for data in (mixed, marked):
            with self.subTest(data=data):
                self.assert_stops(data, "--encoding", "cp1252")

    def test_bytes_the_encoding_cannot_read_stop(self):
        self.assert_stops(b"name\n\x81\n", "--encoding", "cp1252")

    def test_utf16_option_is_refused(self):
        self.assert_stops(b"name\nRen\xe9s\n", "--encoding", "utf-16")


class MacMetadataTests(MergeCase):
    METADATA = b"\x00\x05\x16\x07\x00\x02\x00\x00Mac OS X        \xb0\x00"

    def test_skipped_in_a_folder_and_listed_in_report(self):
        self.write("a.csv", "a\n1\n")
        (self.tmp / "._a.csv").write_bytes(self.METADATA)
        for options in ((), ("--encoding", "cp1252")):
            with self.subTest(options=options):
                self.assertEqual(self.run_main(self.tmp, *options), (0, ""))
                self.assertEqual(self.merged(), [["a"], ["1"]])
                report = self.report.read_text(encoding="utf-8")
                self.assertIn("Files read: 1", report)
                self.assertIn("not data): ._a.csv", report)

    def test_real_data_with_that_name_is_not_skipped(self):
        self.write("._a.csv", "a\n1\n")
        self.assertEqual(self.run_main(self.tmp), (0, ""))
        self.assertEqual(self.merged(), [["a"], ["1"]])

    def test_folder_holding_only_metadata_stops(self):
        (self.tmp / "._a.csv").write_bytes(self.METADATA)
        code, err = self.run_main(self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("no .csv files", err)
        self.assertFalse(self.output.exists())


class WriteTests(MergeCase):
    def setUp(self):
        super().setUp()
        self.source = self.write("in.csv", "a\n1\n")
        self.output.parent.mkdir()

    def assert_unchanged(self, old_output):
        """Run, expect failure, and expect the output folder to be as before."""
        before = sorted(self.output.parent.iterdir())
        code, err = self.run_main(self.source)
        self.assertEqual(code, 1)
        self.assertIn("error:", err)
        self.assertEqual(sorted(self.output.parent.iterdir()), before)
        if old_output is not None:
            self.assertEqual(self.output.read_text(encoding="utf-8"), old_output)

    def test_report_is_a_folder(self):
        self.report.mkdir()
        self.assert_unchanged(None)
        self.output.write_text("OLD", encoding="utf-8")
        self.assert_unchanged("OLD")

    def test_report_folder_cannot_be_made(self):
        self.report = self.source / "report.txt"
        self.assert_unchanged(None)

    def test_report_inside_output(self):
        self.report = self.output / "report.txt"
        code, _ = self.run_main(self.source)
        self.assertEqual(code, 1)
        self.assertEqual(list(self.output.iterdir()), [])

    def test_read_only_report(self):
        self.output.write_text("OLD", encoding="utf-8")
        self.report.write_text("OLD", encoding="utf-8")
        real = os.access
        with mock.patch("os.access", lambda path, mode:
                        Path(path) != self.report and real(path, mode)):
            self.assert_unchanged("OLD")

    def test_locked_report_puts_old_output_back(self):
        real = os.replace

        def replace(source, target):
            if Path(target).name == "report.txt":
                raise PermissionError(13, "Permission denied")
            real(source, target)

        for old in (None, "OLD"):
            with self.subTest(old=old), mock.patch("os.replace", replace):
                if old:
                    self.output.write_text(old, encoding="utf-8")
                self.assert_unchanged(old)
                self.assertEqual(self.output.exists(), old is not None)

    def test_second_run_replaces_results_and_leaves_nothing_else(self):
        for _ in range(2):
            self.assertEqual(self.run_main(self.source), (0, ""))
        self.assertEqual(sorted(self.output.parent.iterdir()),
                         [self.output, self.report])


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
        self.assertIn("CSV UTF-8", err)
        self.assertNotIn("--encoding", err)
        self.assertFalse(self.output.exists())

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

    def test_quote_problem_names_the_line_where_the_row_starts(self):
        self.assert_rejected('a,b\n1,2\n3,"4\n5,6\n', "check the quotes on line 3.")


class SeparatorTests(MergeCase):
    def assert_suggests(self, content, option, *argv):
        code, err = self.run_main(self.write("in.csv", content), *argv)
        self.assertEqual(code, 1)
        self.assertIn("in.csv: wrong separator?", err)
        self.assertIn(f"--delimiter {option}.", err)
        self.assertIn("same separator", err)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.report.exists())

    def test_header_that_splits_another_way_stops(self):
        for content, option in (
                ("name;city\nSam;Leeds\n", '";"'),
                ("name;price\nSam;1,50\n", '";"'),
                ('"name";"city"\n"Sam";"Leeds"\n', '";"'),
                ('"name"; "city"\nSam; Leeds\n', '";"'),
                ("name\tcity\nSam\tLeeds\n", "tab"),
                ("name;city\n", '";"')):
            with self.subTest(content=content):
                self.assert_suggests(content, option)

    def test_also_with_delimiter_given(self):
        self.assert_suggests("name,city\nSam,Leeds\n", '","', "--delimiter", ";")

    def test_one_wrong_file_among_good_ones_stops(self):
        good = self.write("a.csv", "name;city\nSam;Leeds\n")
        bad = self.write("b.csv", "name,city\nKim,York\n")
        code, err = self.run_main(good, bad, "--delimiter", ";")
        self.assertEqual(code, 1)
        self.assertIn("b.csv", err)
        self.assertFalse(self.output.exists())

    def test_real_one_column_files(self):
        for content, name in (("name\nSam\n", "name"),
                              ('"Last, First"\nSam\n', "Last, First")):
            with self.subTest(content=content):
                self.assertEqual(self.run_main(self.write("in.csv", content)), (0, ""))
                self.assertEqual(self.merged()[0], [name])


class SpaceBeforeQuoteTests(MergeCase):
    def test_quotes_work_after_a_space(self):
        path = self.write("a.csv", 'id,x, "note"\n1, "a, b"\n2, "Hello",  12" ruler\n')
        self.assertEqual(self.run_main(path), (0, ""))
        self.assertEqual(self.merged(), [["id", "x", "note"], ["1", "a, b", ""],
                                         ["2", "Hello", '12" ruler']])

    def test_empty_tab_and_space_separated_fields_are_kept(self):
        for delimiter, option in (("\t", "tab"), (" ", " ")):
            with self.subTest(option=option):
                content = delimiter.join("abc") + "\n" + delimiter.join(["1", "", "3"])
                path = self.write("a.csv", content + "\n")
                self.assertEqual(
                    self.run_main(path, "--delimiter", option), (0, ""))
                self.assertEqual(self.merged(delimiter)[1], ["1", "", "3"])

    def test_text_after_the_closing_quote_stops(self):
        for value in ('"Big" box', '"a" '):
            with self.subTest(value=value):
                self.assert_rejected(f"id,note\n1, {value}\n",
                                     "check the quotes on line 2.")


class TotalTests(MergeCase):
    def setUp(self):
        super().setUp()
        self.total("Amount")

    def totals(self):
        lines = self.report.read_text(encoding="utf-8").splitlines()
        heading = "Totals of the rows written (identical rows count once):"
        return lines[lines.index(heading) + 1:]

    def test_adds_exactly_across_files(self):
        first = self.write("a.csv", 'id, amount \n1,"$1,234.50"\n2,0.1\n3,\n')
        second = self.write("b.csv", "AMOUNT,id\n0.2,4\n-$4.80,5\n")
        self.assertEqual(self.run_main(first, second), (0, ""))
        self.assertEqual(self.totals(),
                         ["  amount: 1230.00 (1 empty values not added)"])

    def test_long_and_tiny_amounts_are_not_rounded(self):
        big = "1234567890123456789012345678901"
        path = self.write("a.csv", f"id,Amount\n1,{big}\n2,0.0000001\n")
        self.assertEqual(self.run_main(path), (0, ""))
        self.assertEqual(self.totals(),
                         [f"  Amount: {big}.0000001 (0 empty values not added)"])

    def test_identical_rows_count_once(self):
        path = self.write("a.csv", "id,Amount\n1,5\n1,5\n")
        self.assertEqual(self.run_main(path, path), (0, ""))
        self.assertEqual(self.totals(), ["  Amount: 5 (0 empty values not added)"])

    def test_several_columns(self):
        self.total("Amount", "Quantity")
        path = self.write("a.csv", "Quantity,Amount\n2,1.50\n")
        self.assertEqual(self.run_main(path), (0, ""))
        self.assertEqual(self.totals(), ["  Amount: 1.50 (0 empty values not added)",
                                         "  Quantity: 2 (0 empty values not added)"])

    def test_no_columns_listed_gives_no_totals(self):
        self.total()
        self.assertEqual(self.run_main(self.write("a.csv", "a\n1\n")), (0, ""))
        self.assertNotIn("Totals", self.report.read_text(encoding="utf-8"))

    def test_any_file_without_the_column_stops(self):
        good = self.write("a.csv", "id,Amount\n1,5\n")
        for content in ("id,Price\n2,6\n", "id\n"):
            with self.subTest(content=content):
                code, err = self.run_main(good, self.write("b.csv", content))
                self.assertEqual(code, 1)
                self.assertIn("b.csv: there is no column 'Amount'", err)
                self.assertFalse(self.output.exists())
                self.assertFalse(self.report.exists())

    def test_value_that_is_not_an_amount_stops(self):
        self.assert_rejected('id,Amount\n1,5\n2,"1,50"\n',
                             "row 3, column 'Amount': '1,50' is not a number")

    def test_possible_european_notation_stops_unless_comma_separated(self):
        for delimiter, option in ((";", ";"), ("\t", "tab"), ("|", "|")):
            for value in ("1,234", "1.234", "-$12.500", "+999,000"):
                with self.subTest(delimiter=delimiter, value=value):
                    path = self.write(
                        "a.csv", f"id{delimiter}Amount\n1{delimiter}{value}\n")
                    code, err = self.run_main(path, "--delimiter", option)
                    self.assertEqual(code, 1)
                    self.assertIn("two different numbers", err)
                    self.assertFalse(self.output.exists())

    def test_unambiguous_values_in_a_semicolon_file(self):
        values = ["1234", "12.50", "0.500", "1234.567", "1.2340", "1,234.50",
                  "1,234,567"]
        rows = "".join(f"{n};{value}\n" for n, value in enumerate(values))
        path = self.write("a.csv", "id;Amount\n" + rows)
        self.assertEqual(self.run_main(path, "--delimiter", ";"), (0, ""))
        self.assertEqual(self.totals(),
                         ["  Amount: 1238284.3010 (0 empty values not added)"])

    def test_comma_file_reads_them_as_us_notation(self):
        path = self.write("a.csv", 'id,Amount\n1,"1,234"\n2,1.234\n')
        self.assertEqual(self.run_main(path), (0, ""))
        self.assertEqual(self.totals(),
                         ["  Amount: 1235.234 (0 empty values not added)"])


if __name__ == "__main__":
    unittest.main()
