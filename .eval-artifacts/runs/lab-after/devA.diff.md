diff --git a/gigkit/templates/desktop-gui/files/script.py b/gigkit/templates/desktop-gui/files/script.py
index 06626da..26479af 100644
--- a/gigkit/templates/desktop-gui/files/script.py
+++ b/gigkit/templates/desktop-gui/files/script.py
@@ -22,7 +22,8 @@ def main(argv=None):
     try:
         text = args.input.read_text(encoding="utf-8-sig")
     except UnicodeDecodeError:
-        print(f"error: {args.input} is not UTF-8 text", file=sys.stderr)
+        print(f"error: {args.input} is not UTF-8 text. "
+              "Save the file as UTF-8, then run it again.", file=sys.stderr)
         return 1
     except OSError as exc:
         print(f"error: {exc}", file=sys.stderr)
diff --git a/gigkit/templates/desktop-gui/files/tests/test_runner.py b/gigkit/templates/desktop-gui/files/tests/test_runner.py
index 7d22bc7..06bf527 100644
--- a/gigkit/templates/desktop-gui/files/tests/test_runner.py
+++ b/gigkit/templates/desktop-gui/files/tests/test_runner.py
@@ -63,6 +63,14 @@ class ScriptTests(TempCase):
                 self.assertEqual((code, out), (1, ""))
                 self.assertIn("error:", err)
 
+    def test_not_utf8_says_what_to_do(self):
+        path = self.tmp / "latin.txt"
+        path.write_bytes(b"caf\xe9")
+        code, out, err = self.run_main(path)
+        self.assertEqual((code, out), (1, ""))
+        self.assertEqual(err, f"error: {path} is not UTF-8 text. "
+                         "Save the file as UTF-8, then run it again.\n")
+
     def test_utf16_without_byte_order_mark(self):
         for encoding in ("utf-16-le", "utf-16-be"):
             with self.subTest(encoding=encoding):
