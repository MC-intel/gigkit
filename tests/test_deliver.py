import hashlib
import zipfile
from unittest import mock

from gigkit import check, deliver
from gigkit.errors import GigkitError
from tests.test_check import CheckCase


class DeliverCase(CheckCase):
    def setUp(self):
        super().setUp()
        self.dist = self.path / "dist"

    def build(self):
        result = deliver.deliver("order-1")
        self.assertEqual(result.findings, [])
        return result

    def names(self, result):
        with zipfile.ZipFile(result.zip_path) as archive:
            return sorted(archive.namelist())


BASE = ["MANIFEST", "README.md", "tests/__init__.py", "tests/test_ok.py"]


class ZipTests(DeliverCase):
    def test_contents_and_manifest(self):
        self.write("data.bin", b"\0\x01\x02")
        self.write("pkg/café menu.txt", "soup\n")
        result = self.build()
        self.assertEqual(result.zip_path, self.dist / "order-1-v1.zip")
        self.assertEqual(self.names(result),
                         sorted(BASE + ["data.bin", "pkg/café menu.txt"]))
        with zipfile.ZipFile(result.zip_path) as archive:
            self.assertIsNone(archive.testzip())
            sums = {}
            for line in archive.read("MANIFEST").decode("utf-8").splitlines():
                digest, name = line.split("  ", 1)
                sums[name] = digest
            self.assertEqual(set(sums), set(archive.namelist()) - {"MANIFEST"})
            for name, digest in sums.items():
                data = archive.read(name)
                self.assertEqual(data, (self.work / name).read_bytes())
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)

    def test_leaves_out_samples_caches_and_hidden_files(self):
        (self.path / "samples" / "buyer.csv").write_text("x", encoding="utf-8")
        for name in ("samples/in.txt", "pkg/Samples/in.txt", "__pycache__/a.pyc",
                     "old.pyc", "old.pyo", ".hidden", ".cache/a.txt",
                     ".env.example", "pkg/.DS_Store"):
            self.write(name, "x\n")
        self.write("sample/input.txt", "synthetic\n")
        result = self.build()
        self.assertEqual(self.names(result), sorted(BASE + ["sample/input.txt"]))
        self.assertEqual(result.left_out, (
            ".cache/", ".env.example", ".hidden", "__pycache__/", "old.pyc",
            "old.pyo", "pkg/.DS_Store", "pkg/Samples/", "samples/"))

    def test_keeps_only_the_executable_bit(self):
        self.write("run.sh", "echo ok\n").chmod(0o700)
        with zipfile.ZipFile(self.build().zip_path) as archive:
            modes = {i.filename: i.external_attr >> 16 & 0o777
                     for i in archive.infolist()}
        self.assertEqual((modes["run.sh"], modes["README.md"]), (0o755, 0o644))

    def test_links_are_never_followed(self):
        # check refuses links; this covers one that appears after it ran.
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "private.txt").write_text("x", encoding="utf-8")
        (self.work / "file-link").symlink_to(outside / "private.txt")
        (self.work / "folder-link").symlink_to(outside)
        with mock.patch.object(check, "check", return_value=([], 1)):
            result = self.build()
        self.assertEqual(self.names(result), BASE)
        self.assertEqual(result.left_out, ("file-link", "folder-link/"))

    def test_unusable_names_stop_the_delivery(self):
        for name in ("MANIFEST", "manifest/a.txt", "a\nb.txt", "a\\b.txt"):
            with self.subTest(name=name):
                path = self.write(name, "x\n")
                with self.assertRaises(GigkitError):
                    deliver.deliver("order-1")
                self.assertFalse(self.dist.exists())
                path.unlink()
                if path.parent != self.work:
                    path.parent.rmdir()


class VersionTests(DeliverCase):
    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.dist.iterdir()}

    def test_each_delivery_is_a_new_version(self):
        self.build()
        first = self.snapshot()
        self.write("extra.txt", "more\n")
        second = self.build()
        self.assertEqual(second.zip_path.name, "order-1-v2.zip")
        self.assertEqual(second.message_path.name, "order-1-v2-message.md")
        self.assertIn("extra.txt", self.names(second))
        self.assertEqual({k: v for k, v in self.snapshot().items() if k in first},
                         first)

    def test_continues_after_the_highest_version(self):
        self.dist.mkdir()
        (self.dist / "order-1-v2.zip").write_bytes(b"old")
        (self.dist / "order-1-v9-message.md").write_bytes(b"old note")
        (self.dist / "other-v50.zip").write_bytes(b"x")
        self.assertEqual(self.build().zip_path.name, "order-1-v10.zip")
        self.assertEqual((self.dist / "order-1-v2.zip").read_bytes(), b"old")
        self.assertEqual((self.dist / "order-1-v9-message.md").read_bytes(),
                         b"old note")

    def test_never_overwrites_even_if_the_version_is_taken(self):
        self.dist.mkdir()
        for taken in ("order-1-v1.zip", "order-1-v1-message.md"):
            with self.subTest(taken=taken):
                (self.dist / taken).write_bytes(b"old")
                with mock.patch.object(deliver, "_next_version", return_value=1):
                    with self.assertRaises(FileExistsError):
                        deliver.deliver("order-1")
                self.assertEqual(self.snapshot(), {taken: b"old"})
                (self.dist / taken).unlink()

    def test_failed_build_leaves_no_partial_files(self):
        with mock.patch.object(deliver, "_write_zip", side_effect=OSError("full")):
            code, _, err = self.run_cli("deliver", "order-1")
        self.assertEqual(code, 1)
        self.assertIn("full", err)
        self.assertEqual(self.snapshot(), {})

    def test_does_not_write_through_a_linked_dist(self):
        (self.tmp / "elsewhere").mkdir()
        self.dist.symlink_to(self.tmp / "elsewhere")
        with self.assertRaises(GigkitError):
            deliver.deliver("order-1")
        self.assertEqual(list((self.tmp / "elsewhere").iterdir()), [])


class CliTests(DeliverCase):
    def test_success_writes_a_draft_message(self):
        self.write(".hidden", "x\n")
        code, out, err = self.run_cli("deliver", "order-1")
        self.assertEqual((code, err), (0, ""))
        zip_path = self.dist / "order-1-v1.zip"
        message = self.dist / "order-1-v1-message.md"
        self.assertEqual(out.splitlines()[:3],
                         ["left out: work/.hidden", str(zip_path), str(message)])
        self.assertIn("Nothing was sent", out)
        text = message.read_text(encoding="utf-8")
        for expected in ("Draft", "`order-1-v1.zip`", "- `README.md`", "- `tests/`"):
            self.assertIn(expected, text)
        self.assertNotIn(".hidden", text)
        self.assertNotIn(str(self.tmp), text)

    def test_refuses_when_check_fails(self):
        outside = self.tmp / "outside"
        outside.write_text("x", encoding="utf-8")
        problems = {
            "todo": lambda: self.write("a.py", "# TODO\n"),
            "escaping link": lambda: (self.work / "link").symlink_to(outside),
            "failing test": lambda: self.write("tests/test_bad.py", "import nope_x\n"),
        }
        for label, make in problems.items():
            with self.subTest(label=label):
                make()
                code, out, _ = self.run_cli("deliver", "order-1")
                self.assertEqual(code, 1)
                self.assertIn("order-1: not ready, 1 problem(s)", out)
                self.assertFalse(self.dist.exists())
                for name in ("a.py", "link", "tests/test_bad.py"):
                    (self.work / name).unlink(missing_ok=True)

    def test_unknown_workspace(self):
        code, _, err = self.run_cli("deliver", "missing")
        self.assertEqual(code, 1)
        self.assertIn("gigkit: error:", err)
