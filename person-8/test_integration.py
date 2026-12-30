# test_integration.py - آزمون کار کردن همه‌ی بخش‌ها کنار هم (نفر ۸)
# اجرا از داخل پوشه‌ی person-8:  python -m unittest -v test_integration

import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cli import Editor


class TestIntegration(unittest.TestCase):
    def setUp(self):
        self.ed = Editor()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = str(Path(folder.name) / "my note.txt")

    def run_all(self, *lines):
        for line in lines:
            message = self.ed.run(line)
        return message                      # پیام آخرین دستور

    def check(self, text, line, col):
        self.assertEqual(self.ed.doc.get_text(), text)
        got = self.ed.cursor.get_line_col()
        self.assertEqual((got[0] + 1, got[1] + 1), (line, col))

    def test_full_scenario(self):
        # درج، حرکت، حذف، Undo، Redo، ذخیره و بازکردن دوباره
        self.run_all("insert سلام دنیا", "enter", "insert hello world")
        self.run_all("goto 2 6", "back 2")
        self.check("سلام دنیا\nhel world", 2, 4)
        self.run_all("undo", "undo")
        self.check("سلام دنیا\nhello world", 2, 6)
        self.run_all("redo", "redo")
        self.check("سلام دنیا\nhel world", 2, 4)
        self.run_all("save " + self.file, "insert X", "open! " + self.file)
        self.check("سلام دنیا\nhel world", 1, 1)
        self.assertIn("Lines: 2  Words: 4  Characters: 18", self.run_all("stats"))

    def test_insert_keeps_spaces(self):
        self.run_all("insert   a  b ")
        self.check("  a  b ", 1, 8)

    def test_moves(self):
        self.run_all("insert abc", "enter", "insert d", "up")
        self.check("abc\nd", 1, 2)
        self.run_all("end", "right")
        self.check("abc\nd", 2, 1)
        self.run_all("left 2", "home", "down 99", "end")
        self.check("abc\nd", 2, 2)

    def test_delete_merges_lines(self):
        self.run_all("insert ab", "enter", "insert cd", "goto 1 3", "del")
        self.check("abcd", 1, 3)
        self.run_all("undo")
        self.check("ab\ncd", 1, 3)

    def test_cut_copy_paste(self):
        self.run_all("insert abcdef", "cut 2 4")
        self.check("aef", 1, 4)
        self.run_all("home", "paste")
        self.check("bcdaef", 1, 4)
        self.run_all("copy 6 6", "end", "paste")
        self.check("bcdaeff", 1, 8)
        self.run_all("undo", "undo", "undo", "undo")
        self.check("abcdef", 1, 7)

    def test_paste_across_lines(self):
        self.run_all("insert ab", "copy 1 2", "enter", "paste")
        self.check("ab\nab", 2, 3)

    def test_find_walks_through_matches(self):
        self.run_all("insert ab ab", "enter", "insert ab", "goto 1 1")
        self.run_all("find ab")
        self.check("ab ab\nab", 1, 3)
        self.run_all("find ab")
        self.check("ab ab\nab", 1, 6)
        self.assertIn("2: ab\n   ^^", self.run_all("find ab"))
        self.assertIn("No match", self.run_all("find ab"))

    def test_replace_keeps_cursor_usable(self):
        self.run_all("insert aaa")
        self.assertIn("3 replacements", self.run_all('replace a ""'))
        self.check("", 1, 1)
        self.run_all("insert z", "undo", "undo")
        self.assertEqual(self.ed.doc.get_text(), "aaa")
        self.run_all("end", "insert b")
        self.check("aaab", 1, 5)
        self.run_all('replace "ab" "x y"')
        self.assertEqual(self.ed.doc.get_text(), "aax y")

    def test_replace_without_match_is_not_in_history(self):
        self.run_all("insert abc", "replace z q", "undo")
        self.check("", 1, 1)

    def test_undo_paste_and_cut_after_replace(self):
        self.run_all("insert aba", "copy 1 2", "paste", "cut 1 2", "replace a x")
        self.run_all("undo", "undo", "undo", "undo", "undo")
        self.check("", 1, 1)
        self.run_all("redo", "redo", "redo", "redo", "redo")
        self.assertEqual(self.ed.doc.get_text(), "xxb")

    def test_bad_input(self):
        self.run_all("insert abc")
        for line in ("nope", "insert", "goto 1", "goto x y", "goto 0 1", "goto 9 1",
                     "cut 1 9", "copy 1", "paste", "back x", "back -1", "redo", "find",
                     'replace "a', "replace a", 'replace "" x', "save", "open",
                     "insert a\udcffb"):
            self.assertTrue(self.ed.run(line), line)
            self.check("abc", 1, 4)
        self.assertIsNone(self.ed.run("   "))
        self.assertIn("Nothing to undo", self.run_all("undo", "undo"))
        self.assertIn("Nothing to delete", self.run_all("back"))

    def test_unsaved_changes_are_protected(self):
        self.run_all("insert abc", "quit")
        self.assertTrue(self.ed.running)
        self.run_all("save " + self.file, "insert d", "open " + self.file)
        self.check("abcd", 1, 5)
        self.run_all("save", "quit")
        self.assertFalse(self.ed.running)
        self.assertEqual(Path(self.file).read_text(encoding="utf-8"), "abcd")

    def test_failed_open_keeps_document(self):
        self.run_all("insert abc")
        self.assertIn("not found", self.run_all("open! " + self.file))
        self.check("abc", 1, 4)
        self.run_all("undo")
        self.check("", 1, 1)

    def test_view(self):
        self.run_all("insert 1")
        for i in range(2, 11):
            self.run_all("enter", f"insert {i}")
        self.run_all("goto 5 1")
        rows = self.ed.view().split("\n")
        self.assertEqual(rows[0], "    2  2")
        self.assertEqual(rows[3], ">   5  |5")
        self.assertEqual(len(rows), 7)
        self.assertEqual(len(self.run_all("show").split("\n")), 10)

    def test_random_session(self):
        rng = random.Random(8)
        choices = ["insert ab", "insert a", "insert سلام", "enter", "back 2", "del", "up",
                   "left 3", "right 2", "home", "end", "copy 1 2", "cut 1 2", "cut 2 2",
                   "paste", "replace a xyz", "replace ab a", 'replace x ""', "find a",
                   "undo", "undo", "redo"]
        for _ in range(3000):
            self.ed.run(rng.choice(choices))
            self.ed.view()
        while not self.ed.run("redo"):
            pass
        final = self.ed.doc.get_text()
        while not self.ed.run("undo"):
            pass
        self.check("", 1, 1)
        while not self.ed.run("redo"):
            pass
        self.assertEqual(self.ed.doc.get_text(), final)

    def test_real_program(self):
        script = f"insert سلام\nenter\ninsert x\nsave {self.file}\nquit\n"
        main = Path(__file__).with_name("main.py")
        done = subprocess.run([sys.executable, str(main)], input=script.encode("utf-8"),
                              capture_output=True, timeout=30)
        self.assertEqual((done.returncode, done.stderr), (0, b""))
        self.assertIn(">   2  x|", done.stdout.decode("utf-8"))
        self.assertEqual(Path(self.file).read_text(encoding="utf-8"), "سلام\nx")


if __name__ == "__main__":
    unittest.main()
