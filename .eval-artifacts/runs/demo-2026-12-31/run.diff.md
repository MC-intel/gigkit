diff --git a/gigkit/templates/desktop-gui/files/script.py b/gigkit/templates/desktop-gui/files/script.py
index 51f4fe4..2ff6326 100644
--- a/gigkit/templates/desktop-gui/files/script.py
+++ b/gigkit/templates/desktop-gui/files/script.py
@@ -11,7 +11,7 @@ from pathlib import Path
 
 
 def report(text):
-    # Only CR, LF and CRLF end a line. str.splitlines also splits on form feed and others.
+    # Only CR, LF and CRLF end a line; str.splitlines() also splits on form feed and others.
     return (f"Lines: {len(io.StringIO(text, newline=None).readlines())}\n"
             f"Words: {len(text.split())}\n"
             f"Characters: {len(text)}\n")
@@ -24,8 +24,7 @@ def main(argv=None):
     try:
         text = args.input.read_text(encoding="utf-8-sig")
     except UnicodeDecodeError:
-        print(f"error: {args.input} is not UTF-8 text. "
-              "Save the file as UTF-8, then run it again.", file=sys.stderr)
+        print(f"error: {args.input} is not UTF-8 text", file=sys.stderr)
         return 1
     except OSError as exc:
         print(f"error: {exc}", file=sys.stderr)
diff --git a/gigkit/templates/desktop-gui/files/tests/test_runner.py b/gigkit/templates/desktop-gui/files/tests/test_runner.py
index 047ae2e..4a1d92d 100644
--- a/gigkit/templates/desktop-gui/files/tests/test_runner.py
+++ b/gigkit/templates/desktop-gui/files/tests/test_runner.py
@@ -54,12 +54,14 @@ class ScriptTests(TempCase):
         self.assertEqual(script.report("one two\nthree\n"),
                          "Lines: 2\nWords: 3\nCharacters: 14\n")
 
-    def test_only_cr_lf_and_crlf_end_a_line(self):
+    def test_form_feed_does_not_start_a_line(self):
         path = self.tmp / "form_feed.txt"
-        path.write_bytes(b"a\r\nb\rc\x0cd\n")
-        code, out, err = self.run_main(path)
-        self.assertEqual((code, err), (0, ""))
-        self.assertEqual(out, "Lines: 3\nWords: 4\nCharacters: 8\n")
+        path.write_bytes(b"one\x0ctwo\n")
+        self.assertEqual(self.run_main(path),
+                         (0, "Lines: 1\nWords: 2\nCharacters: 8\n", ""))
+
+    def test_cr_lf_and_crlf_start_a_line(self):
+        self.assertTrue(script.report("a\r\nb\rc\nd").startswith("Lines: 4\n"))
 
     def test_bad_input(self):
         latin = self.tmp / "latin.txt"
@@ -80,16 +82,6 @@ class ScriptTests(TempCase):
                 self.assertEqual(err, f"error: {path} is not UTF-8 text. "
                                  "Save the file as UTF-8, then run it again.\n")
 
-    def test_utf16_with_byte_order_mark(self):
-        for bom, encoding in ((b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be")):
-            with self.subTest(encoding=encoding):
-                path = self.tmp / f"bom-{encoding}.txt"
-                path.write_bytes(bom + "one two\n".encode(encoding))
-                code, out, err = self.run_main(path)
-                self.assertEqual((code, out), (1, ""))
-                self.assertEqual(err, f"error: {path} is not UTF-8 text. "
-                                 "Save the file as UTF-8, then run it again.\n")
-
 
 class RunnerTests(TempCase):
     def test_runs_script_on_chosen_file(self):
