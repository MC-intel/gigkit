"""Run the demo end to end and check what it writes."""

import os
import re
import subprocess
import sys
import unittest
from html.parser import HTMLParser
from unittest import mock

from gigkit import demo, templates
from tests.test_core import ROOT, TempHomeCase


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.addresses = []
        self.tags = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        self.addresses += [value for name, value in attrs if name in ("href", "src")]


class DemoEndToEndTests(TempHomeCase):
    def test_demo(self):
        out = self.tmp / "report" / "demo"  # parents are created too
        result = subprocess.run(
            [sys.executable, str(ROOT / "bin" / "gigkit"), "demo", "--out", str(out)],
            cwd=self.tmp, capture_output=True, text=True, timeout=600)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         [str(out / "index.html"), str(out / "transcript.txt")])
        self.assertEqual(sorted(os.listdir(out)), ["index.html", "transcript.txt"])
        self.assertFalse(self.home.exists(), "the real GIGKIT_HOME was used")

        report = (out / "index.html").read_text(encoding="utf-8")
        transcript = (out / "transcript.txt").read_text(encoding="utf-8")
        for template_id in templates.discover():
            with self.subTest(template=template_id):
                name = f"demo-{template_id}"
                self.assertIn(f'<h2>{template_id}: <span class="ok">delivered', report)
                self.assertIn(f"Zip contents: {name}-v1.zip", report)
                self.assertIn(f"$ gigkit new {template_id} {name}\n", transcript)
                self.assertRegex(transcript, rf"{name}: clean, [1-9]\d* test\(s\) passed")
                self.assertIn(f"$GIGKIT_HOME/{name}/dist/{name}-v1.zip\n", transcript)

        # zip contents, and the sample's own output not delivered
        self.assertIn("<td>MANIFEST</td>", report)
        self.assertIn("<td>merge_csv.py</td>", report)
        self.assertNotIn("<td>output/", report)
        # the sample CSV report
        for text in ("CSV merge report", "Duplicate rows removed: 1", "Rows written: 5"):
            self.assertIn(text, report)
        self.assertIn("python3 merge_csv.py sample\nWrote 5 rows", transcript)
        # the two templates that need content were refused first
        self.assertIn("demo-blank: not ready", transcript)
        self.assertIn("demo-landing-page: not ready", transcript)
        for command in ("$ gigkit templates\n", "$ gigkit quote script\n",
                        "$ gigkit list\n"):
            self.assertIn(command, transcript)

        # self-contained, and no local paths
        page = Tags(report)
        self.assertTrue(all(a.startswith("#") for a in page.addresses), page.addresses)
        self.assertFalse(page.tags & {"script", "link", "img", "iframe"})
        self.assertNotRegex(report, r"url\(|@import")
        for text in (report, transcript):
            self.assertNotIn("gigkit-demo-", text)
            self.assertNotIn(str(ROOT), text)
            self.assertIsNone(re.search(r"(?<![\w.-])/(?:home|Users)/\w", text))


class DemoRefusalTests(TempHomeCase):
    def test_never_overwrites(self):
        for name in ("index.html", "transcript.txt"):
            with self.subTest(name=name):
                out = self.tmp / name.replace(".", "-")
                out.mkdir()
                (out / name).write_text("mine", encoding="utf-8")
                code, stdout, err = self.run_cli("demo", "--out", str(out))
                self.assertEqual((code, stdout), (1, ""))
                self.assertIn("already exists", err)
                self.assertEqual(os.listdir(out), [name])
                self.assertEqual((out / name).read_text(encoding="utf-8"), "mine")

    def test_does_not_write_through_a_dead_link(self):
        (self.tmp / "index.html").symlink_to(self.tmp / "elsewhere")
        code, _, err = self.run_cli("demo", "--out", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertIn("already exists", err)
        self.assertFalse((self.tmp / "elsewhere").exists())

    def test_out_is_a_file(self):
        (self.tmp / "file").write_text("x", encoding="utf-8")
        code, _, err = self.run_cli("demo", "--out", str(self.tmp / "file"))
        self.assertEqual(code, 1)
        self.assertIn("gigkit: error:", err)

    def test_a_failed_step_is_reported(self):
        out = self.tmp / "out"
        with mock.patch.dict(demo._ADDED_FILES, {"blank": {}}):
            code, _, err = self.run_cli("demo", "--out", str(out))
        self.assertEqual(code, 1)
        self.assertIn("part of the demo failed", err)
        report = (out / "index.html").read_text(encoding="utf-8")
        self.assertIn('<h2>blank: <span class="bad">failed', report)
        self.assertIn("No zip was built.", report)


class SkillTests(unittest.TestCase):
    def test_skill(self):
        text = (ROOT / "skill" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: gigkit\ndescription: "))
        self.assertIn("The owner approves anything sent to a buyer", text)


if __name__ == "__main__":
    unittest.main()
