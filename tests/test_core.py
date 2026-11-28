import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from gigkit import cli, templates, workspace
from gigkit.errors import GigkitError

ROOT = Path(__file__).resolve().parent.parent


class TempHomeCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "gigs"
        env = mock.patch.dict(os.environ, {"GIGKIT_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def make_template(self, template_id="demo", manifest=None):
        directory = self.tmp / "templates" / template_id
        directory.mkdir(parents=True)
        if manifest is None:
            manifest = json.dumps({"title": "Demo", "test": ["true"]})
        (directory / "template.json").write_text(manifest, encoding="utf-8")
        return directory


class NewTests(TempHomeCase):
    def test_creates_workspace(self):
        code, out, err = self.run_cli("new", "blank", "order-1")
        self.assertEqual((code, err), (0, ""))
        path = self.home / "order-1"
        self.assertEqual(out.strip(), str(path))
        self.assertTrue((path / "work").is_dir())
        self.assertTrue((path / "samples").is_dir())
        order = json.loads((path / "order.json").read_text(encoding="utf-8"))
        self.assertEqual(set(order), {"template", "name", "created", "status"})
        self.assertEqual(order["template"], "blank")
        self.assertEqual(order["name"], "order-1")
        self.assertEqual(order["status"], "new")
        self.assertIsNotNone(datetime.fromisoformat(order["created"]).tzinfo)

    def test_default_home(self):
        for value in (None, ""):
            with self.subTest(value=value), \
                    mock.patch.dict(os.environ, {"HOME": str(self.tmp)}):
                if value is None:
                    del os.environ["GIGKIT_HOME"]
                else:
                    os.environ["GIGKIT_HOME"] = value
                self.assertEqual(workspace.gigs_home(),
                                 self.tmp / "Documents" / "gigs")

    def test_rejects_unsafe_names(self):
        names = ["", ".", "..", "../escape", "a/b", "a\\b", "/abs", "~", ".hidden",
                 "-flag", "has space", "line\n", "nul\0", "x" * 65]
        for name in names:
            with self.subTest(name=name):
                with self.assertRaises(GigkitError):
                    workspace.create("blank", name)
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_traversal_through_cli(self):
        code, _, err = self.run_cli("new", "blank", "../escape")
        self.assertEqual(code, 1)
        self.assertIn("unsafe name", err)
        self.assertFalse((self.tmp / "escape").exists())

    def test_unknown_template(self):
        for template_id in ("nope", "../templates/blank"):
            with self.subTest(template_id=template_id):
                code, _, err = self.run_cli("new", template_id, "order-1")
                self.assertEqual(code, 1)
                self.assertIn("unknown template", err)
                self.assertFalse((self.home / "order-1").exists())

    def test_never_overwrites_workspace(self):
        self.run_cli("new", "blank", "order-1")
        path = self.home / "order-1"
        (path / "work" / "keep.txt").write_text("mine", encoding="utf-8")
        before = (path / "order.json").read_bytes()
        code, _, err = self.run_cli("new", "blank", "order-1")
        self.assertEqual(code, 1)
        self.assertIn("already exists", err)
        self.assertEqual((path / "order.json").read_bytes(), before)
        self.assertEqual((path / "work" / "keep.txt").read_text(encoding="utf-8"),
                         "mine")

    def test_never_overwrites_other_entries(self):
        self.home.mkdir()
        (self.home / "a-file").write_text("mine", encoding="utf-8")
        (self.home / "empty-dir").mkdir()
        (self.home / "dead-link").symlink_to(self.tmp / "missing")
        for name in ("a-file", "empty-dir", "dead-link"):
            with self.subTest(name=name):
                with self.assertRaises(GigkitError):
                    workspace.create("blank", name)
        self.assertEqual((self.home / "a-file").read_text(encoding="utf-8"), "mine")
        self.assertEqual(list((self.home / "empty-dir").iterdir()), [])
        self.assertFalse((self.tmp / "missing").exists())

    def test_copies_template_files_into_work(self):
        files = self.make_template() / "files"
        (files / "pkg" / "__pycache__").mkdir(parents=True)
        (files / "pkg" / "main.py").write_text("pass\n", encoding="utf-8")
        (files / "pkg" / "__pycache__" / "main.pyc").write_bytes(b"x")
        path = workspace.create("demo", "order-1", self.tmp / "templates")
        self.assertTrue((path / "work" / "pkg" / "main.py").is_file())
        self.assertFalse((path / "work" / "pkg" / "__pycache__").exists())

    def test_failed_creation_leaves_nothing_behind(self):
        (self.make_template() / "files").mkdir()
        with mock.patch("shutil.copytree", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                workspace.create("demo", "order-1", self.tmp / "templates")
        self.assertFalse((self.home / "order-1").exists())

    def test_unusable_home_is_reported(self):
        self.home.write_text("not a folder", encoding="utf-8")
        for argv in (("new", "blank", "order-1"), ("list",)):
            with self.subTest(argv=argv):
                code, _, err = self.run_cli(*argv)
                self.assertEqual(code, 1)
                self.assertIn("gigkit: error:", err)


class ListTests(TempHomeCase):
    def test_empty_when_home_is_missing(self):
        self.assertEqual(self.run_cli("list"), (0, "", ""))
        self.assertFalse(self.home.exists())

    def test_lists_workspaces_sorted(self):
        self.run_cli("new", "blank", "beta")
        self.run_cli("new", "blank", "alpha")
        (self.home / "not-a-workspace").mkdir()
        (self.home / "stray.txt").write_text("x", encoding="utf-8")
        code, out, err = self.run_cli("list")
        self.assertEqual((code, err), (0, ""))
        rows = [line.split("\t") for line in out.splitlines()]
        self.assertEqual([row[:3] for row in rows],
                         [["alpha", "blank", "new"], ["beta", "blank", "new"]])

    def test_broken_order_does_not_hide_others(self):
        self.run_cli("new", "blank", "good")
        for name, content in (("bad-json", b"{"), ("bad-type", b"[]"),
                              ("bad-bytes", b"\xff")):
            (self.home / name).mkdir()
            (self.home / name / "order.json").write_bytes(content)
        code, out, err = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual([line.split("\t")[0] for line in out.splitlines()], ["good"])
        self.assertEqual(len(err.splitlines()), 3)


class TemplatesTests(TempHomeCase):
    def test_lists_blank(self):
        code, out, err = self.run_cli("templates")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("blank\tBlank workspace", out.splitlines())

    def test_blank_has_test_command(self):
        self.assertIn("unittest", templates.discover()["blank"].test)

    def test_discovers_only_folders_with_manifest(self):
        self.make_template("one")
        (self.tmp / "templates" / "no-manifest").mkdir()
        self.assertEqual(list(templates.discover(self.tmp / "templates")), ["one"])

    def test_invalid_manifest_is_reported(self):
        manifests = ["{", "[]", '{"test": ["true"]}', '{"title": "T"}',
                     '{"title": "T", "test": "true"}', '{"title": "T", "test": []}']
        for number, manifest in enumerate(manifests):
            with self.subTest(manifest=manifest):
                directory = self.make_template(f"t{number}", manifest)
                with self.assertRaises(GigkitError):
                    templates.load_template(directory)


class EntryPointTests(TempHomeCase):
    def run_process(self, command, cwd):
        return subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                              timeout=60)

    def test_module(self):
        result = self.run_process([sys.executable, "-m", "gigkit", "templates"], ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("blank", result.stdout)

    def test_script_from_elsewhere_and_through_symlink(self):
        script = ROOT / "bin" / "gigkit"
        self.assertTrue(os.access(script, os.X_OK))
        link = self.tmp / "gigkit-link"
        link.symlink_to(script)
        for command in (script, link):
            with self.subTest(command=command):
                result = self.run_process([str(command), "templates"], self.tmp)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("blank", result.stdout)

    def test_exit_code_on_error(self):
        result = self.run_process(
            [sys.executable, "-m", "gigkit", "new", "blank", ".."], ROOT)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
