"""Generate each template into a temp dir and run what the buyer would get."""

import subprocess
import sys
import unittest

from gigkit import templates, workspace
from tests.test_core import TempHomeCase

# template id -> (main script, sample input)
SCRIPTS = {
    "python-script": ("main.py", "sample/input.txt"),
    "csv-automation": ("merge_csv.py", "sample"),
}


class GeneratedTemplateTests(TempHomeCase):
    def run_in(self, work, command):
        result = subprocess.run(command, cwd=work, capture_output=True, text=True,
                                timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_each_template_passes_its_own_tests(self):
        available = templates.discover()
        self.assertLessEqual(set(SCRIPTS), set(available))
        for template_id in SCRIPTS:
            with self.subTest(template=template_id):
                work = workspace.create(template_id, template_id) / "work"
                result = self.run_in(work, available[template_id].test)
                # discover exits 0 on Python < 3.12 even when it finds nothing
                self.assertNotIn("Ran 0 tests", result.stderr)

    def test_each_template_runs_on_its_sample(self):
        for template_id, (script, sample) in SCRIPTS.items():
            with self.subTest(template=template_id):
                work = workspace.create(template_id, template_id) / "work"
                self.assertTrue((work / "README.md").is_file())
                self.run_in(work, [sys.executable, script, "--help"])
                self.run_in(work, [sys.executable, script, sample])
                self.assertTrue(any((work / "output").iterdir()))


if __name__ == "__main__":
    unittest.main()
