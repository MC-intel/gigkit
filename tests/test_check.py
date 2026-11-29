import json
import sys
from unittest import mock

from gigkit import check, workspace
from gigkit.errors import GigkitError
from tests.test_core import TempHomeCase

PASSING = """import unittest


class T(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
"""

# Fake values, assembled here so the repo itself holds nothing secret-looking.
VALUE = "hunter" + "2hunter2"
PW = "pass" + "word"
SECRETS = {
    "aws": "id " + "AKIA" + "A1" * 8,
    "github": "ghp_" + "a1" * 18,
    "github fine-grained": "github_pat_" + "a1" * 15,
    "api key": "sk-" + "a1" * 16,
    "stripe": "sk_live_" + "a1" * 12,
    "slack": "xoxb-" + "1234567890-abc",
    "google": "AIza" + "a" * 35,
    "telegram": "123456789:AA" + "b" * 33,
    "jwt": ".".join(["eyJ" + "a" * 10, "eyJ" + "b" * 10, "c" * 12]),
    "bearer": "Authorization: Bearer " + "a1" * 15,
    "private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
    "url password": "postgres://admin:" + VALUE + "@db.internal/app",
    "assignment": f'password = "{VALUE}"',
    "prefixed": f"DB_PASSWORD='{VALUE}'",
    "typed": f'api_key: str = "{VALUE}"',
    "json": f'{{"client_secret": "{VALUE}"}}',
    "environ": f'os.environ["API_TOKEN"] = "{VALUE}"',
}
HOMES = [
    "/home/" + "someone/data.csv",
    "file:///home/" + "someone",
    "/Users/" + "someone/Desktop",
    "C:\\Users\\" + "someone\\file",
    'path = "C:\\\\Users\\\\' + 'someone"',
    "d:/users/" + "someone",
    "PATH=/usr/bin:/home/" + "someone/bin",
]


class CheckCase(TempHomeCase):
    def setUp(self):
        super().setUp()
        self.path = workspace.create("blank", "order-1")
        self.work = self.path / "work"
        self.write("README.md", "# Delivery\nRun it.\n")
        self.write("tests/__init__.py", "")
        self.write("tests/test_ok.py", PASSING)

    def write(self, name, content):
        path = self.work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, str):
            content = content.encode("utf-8")
        path.write_bytes(content)
        return path

    def report(self, **kwargs):
        return [str(f) for f in check.check("order-1", **kwargs)[0]]

    def assert_flags(self, line, kind, name="notes.py"):
        self.write(name, "first\n" + line + "\n")
        self.assertIn(f"work/{name}:2: {kind}", self.report())


class CleanTests(CheckCase):
    def test_clean_pass(self):
        code, out, err = self.run_cli("check", "order-1")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, "order-1: clean, 1 test(s) passed\n")
        self.assertEqual(list(self.work.rglob("__pycache__")), [])

    def test_fresh_script_templates_are_clean(self):
        for template in ("python-script", "csv-automation", "desktop-gui"):
            with self.subTest(template=template):
                workspace.create(template, template)
                findings, ran = check.check(template)
                self.assertEqual(findings, [])
                self.assertGreater(ran, 0)

    def test_landing_page_clean_only_after_sample_text_is_replaced(self):
        path = workspace.create("landing-page", "page")
        findings, _ = check.check("page")
        self.assertEqual({(f.file, f.message) for f in findings},
                         {("work/index.html", "placeholder text left in")})
        index = path / "work" / "index.html"
        text = index.read_text(encoding="utf-8")
        for old, new in (
                ("Example Studio", "Corner Bakery"),
                ("hello@example.com", "orders@bakery.example"),
                ("Say what you offer", "Fresh bread daily"),
                ("What the customer gets and how long it takes.", "Bread."),
                ("A few sentences about the people", "We bake")):
            text = text.replace(old, new)
        index.write_text(text, encoding="utf-8")
        self.assertEqual(check.check("page")[0], [])

    def test_ordinary_code_is_not_flagged(self):
        self.write("ok.py", "\n".join([
            f"{PW} = args.{PW}",
            "token = next_token()",
            'password = os.environ["APP_PASSWORD"]',
            'password = ""',
            'tokenizer = "words"',
            'url = "https://example.org/home/page"',
            'url = f"https://{user}:' + '{value}@host"',
            "todo_list = []",
        ]))
        self.write("page.html", '<input placeholder="Your name">\n')
        self.write("page.css", "input::placeholder { color: gray }\n")
        self.write("config.ini", PW + " = ${APP_VALUE}\n")
        self.write("notes.md", "Set C:\\Users\\<user> and /home/<user> yourself.\n")
        self.write(".env.example", "API_" + "KEY=\n")
        self.write("__pycache__/x.cpython-312.pyc", "/home/" + "someone")
        self.write("urls.txt", "https://host.example:8080/home/page\n")
        self.assertEqual(self.report(), [])


class TestRunTests(CheckCase):
    def assert_report(self, expected, **kwargs):
        report = self.report(**kwargs)
        self.assertEqual(len(report), 1, report)
        self.assertIn(expected, report[0])

    def test_failing_test_hides_output(self):
        self.write("tests/test_ok.py",
                   PASSING.replace("assertTrue(True)", f"fail('{VALUE}')"))
        code, out, err = self.run_cli("check", "order-1")
        self.assertEqual(code, 1)
        self.assertIn("tests failed", out)
        self.assertIn("not ready", out)
        self.assertNotIn(VALUE, out + err)

    def test_import_error(self):
        self.write("tests/test_ok.py", "import no_such_module_here\n")
        self.assert_report("tests failed")

    def test_zero_tests(self):
        (self.work / "tests" / "test_ok.py").unlink()
        self.assert_report("zero tests")

    def test_all_skipped(self):
        self.write("tests/test_ok.py", PASSING.replace(
            "    def test_ok", "    @unittest.skip('later')\n    def test_ok"))
        self.assert_report("zero tests")

    def test_no_tests_folder(self):
        (self.work / "tests" / "test_ok.py").unlink()
        (self.work / "tests" / "__init__.py").unlink()
        (self.work / "tests").rmdir()
        self.assert_report("tests failed")

    def run_command(self, *command, **kwargs):
        directory = self.make_template(
            "blank", json.dumps({"title": "T", "test": list(command)}))
        return self.report(templates_dir=directory.parent, **kwargs)

    def test_command_without_a_test_count(self):
        report = self.run_command(sys.executable, "-c", "pass")
        self.assertIn("cannot tell", report[0])

    def test_missing_command(self):
        report = self.run_command("gigkit-no-such-command")
        self.assertIn("could not start", report[0])

    def test_timeout(self):
        report = self.run_command(
            sys.executable, "-c", "import time; time.sleep(30)", timeout=0.2)
        self.assertIn("did not finish", report[0])


class ReadmeTests(CheckCase):
    def test_missing(self):
        (self.work / "README.md").unlink()
        self.assertEqual(self.report(), ["work/README.md: missing"])

    def test_empty(self):
        for content in ("", " \n\t\n"):
            with self.subTest(content=content):
                self.write("README.md", content)
                self.assertEqual(self.report(), ["work/README.md: empty"])


class ContentTests(CheckCase):
    def test_todo_and_fixme(self):
        for line in ("# TODO finish", "# todo: finish", "// FIXME", "# fixme"):
            with self.subTest(line=line):
                self.assert_flags(line, "TODO/FIXME left in")

    def test_placeholders(self):
        for line in ("This is a placeholder.", "Placeholder: text",
                     "Lorem ipsum dolor", "name = 'CHANGE_ME'", "REPLACEME",
                     "YOUR_KEY_HERE", "Dear [Your Name]"):
            with self.subTest(line=line):
                self.assert_flags(line, "placeholder text left in")

    def test_secrets_are_reported_without_their_value(self):
        for label, line in SECRETS.items():
            with self.subTest(label=label):
                self.assert_flags(line, "possible secret")
                code, out, err = self.run_cli("check", "order-1")
                self.assertEqual(code, 1)
                self.assertNotIn(line, out + err)
                self.assertNotIn(VALUE, out + err)

    def test_unquoted_secrets_in_config_files(self):
        for name in ("a.ini", "a.yaml", "run.sh", "notes.txt"):
            with self.subTest(name=name):
                self.assert_flags(f"export API_KEY={VALUE}", "possible secret", name)
                (self.work / name).unlink()

    def test_home_paths(self):
        for line in HOMES:
            with self.subTest(line=line):
                self.assert_flags(line, "local home path")

    def test_env_files(self):
        for name in (".env", "conf/.env.local", "prod.env"):
            with self.subTest(name=name):
                path = self.write(name, "DEBUG=1\n")
                self.assertEqual(self.report(),
                                 [f"work/{name}: .env file must not be delivered"])
                path.unlink()

    def test_utf16_and_binary_files(self):
        self.write("wide.txt", "TODO".encode("utf-16"))
        self.write("data.bin", b"\0\x01 TODO " + ("/home/" + "someone").encode())
        self.assertEqual(self.report(), ["work/data.bin:1: local home path",
                                         "work/wide.txt:1: TODO/FIXME left in"])

    def test_links_and_git_data(self):
        (self.tmp / "outside").write_text("x", encoding="utf-8")
        (self.work / "link").symlink_to(self.tmp / "outside")
        self.write(".git/config", "x")
        report = self.report()
        self.assertEqual(len(report), 2, report)
        self.assertIn("work/.git: git data", report[0])
        self.assertIn("work/link: symbolic link", report[1])

    def test_every_problem_is_listed(self):
        self.write("a.py", "# TODO\n# FIXME\n")
        (self.work / "README.md").unlink()
        self.assertEqual(self.report(), [
            "work/README.md: missing",
            "work/a.py:1: TODO/FIXME left in",
            "work/a.py:2: TODO/FIXME left in"])


class WorkspaceTests(CheckCase):
    def test_bad_names_and_workspaces(self):
        for name in ("../order-1", "missing"):
            with self.subTest(name=name):
                with self.assertRaises(GigkitError):
                    check.check(name)

    def test_bad_order_file(self):
        for content in ("{", "[]", "{}", '{"template": "nope"}', '{"template": []}'):
            with self.subTest(content=content):
                (self.path / "order.json").write_text(content, encoding="utf-8")
                code, _, err = self.run_cli("check", "order-1")
                self.assertEqual(code, 1)
                self.assertIn("gigkit: error:", err)

    def test_unreadable_file_is_an_error_not_a_pass(self):
        with mock.patch.object(check, "_scan_file", side_effect=PermissionError("no")):
            code, out, err = self.run_cli("check", "order-1")
        self.assertEqual(code, 1)
        self.assertNotIn("clean", out)
        self.assertIn("gigkit: error:", err)
