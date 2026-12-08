import datetime
import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader("memory_check", str(ROOT / "bin" / "memory-check"))
memory_check = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(memory_check)

TODAY = datetime.date(2026, 12, 8)


class ExpiredTests(unittest.TestCase):
    def found(self, *entries):
        with tempfile.TemporaryDirectory() as folder:
            for number, text in enumerate(entries):
                Path(folder, f"decision-{number}.md").write_text(text, encoding="utf-8")
            return [name for name, _ in memory_check.expired(Path(folder), TODAY)]

    def test_past_date_is_reported(self):
        self.assertEqual(self.found("Status: Active\nReview by: 2026-11-01\n"), ["decision-0.md"])

    def test_today_and_future_are_current(self):
        self.assertEqual(self.found("Status: Active\nReview by: 2026-12-08\n",
                                    "Status: Active\nReview by: 2027-01-08, or sooner\n"), [])

    def test_event_only_or_missing_date_is_reported(self):
        self.assertEqual(self.found("Status: Active\nReview by: after three reviews\n",
                                    "Status: Active\n"), ["decision-0.md", "decision-1.md"])

    def test_superseded_entries_are_ignored(self):
        self.assertEqual(self.found("Status: Superseded\nReview by: 2020-01-01\n"), [])


if __name__ == "__main__":
    unittest.main()
