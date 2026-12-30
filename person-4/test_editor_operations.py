# test_editor_operations.py - آزمون عملیات ویرایش (نفر ۴)
# اجرا:  python -m unittest -v test_editor_operations
# فایل‌های نفر ۱، ۲، ۳، ۵ و ۶ باید در همین پوشه باشند.

import random
import unittest

from Document import Document
from clipboard import Clipboard, CutCommand, PasteCommand
from cursor import Cursor
from editor_operations import Backspace, Delete, InsertString, SplitLine
from search_replace import ReplaceAllCommand
from selection import selection_from_columns
from undo_redo import UndoRedoManager


class TestEditorOperations(unittest.TestCase):
    def setUp(self):
        self.doc = Document()
        self.cur = Cursor(self.doc)
        self.hist = UndoRedoManager()

    def run_cmd(self, kind, *args):
        self.hist.Execute(kind(self.cur, *args))

    def write(self, text):
        for i, part in enumerate(text.split("\n")):
            if i:
                self.run_cmd(SplitLine)
            if part:
                self.run_cmd(InsertString, part)

    def state(self):
        # پیوندهای دوطرفه و sizeها هم بررسی می‌شوند
        for lst in [self.doc.lines] + [line.chars for line in self.doc.lines]:
            count, node = 0, lst.head
            while True:
                self.assertIs(node.next.prev, node)
                node = node.next
                if node is lst.head:
                    break
                count += 1
            self.assertEqual(count, len(lst))
        return self.doc.get_text(), self.cur.get_line_col()

    def check(self, kind, args, text, pos):
        """اجرا، Undo و Redo یک فرمان را بررسی می‌کند."""
        before = self.state()
        self.run_cmd(kind, *args)
        self.assertEqual(self.state(), (text, pos))
        self.hist.Undo()
        self.assertEqual(self.state(), before)
        self.hist.Redo()
        self.assertEqual(self.state(), (text, pos))

    def test_insert(self):
        self.check(InsertString, ("a",), "a", (0, 1))
        self.check(InsertString, ("سلام",), "aسلام", (0, 5))
        self.cur.goto(0, 1)
        self.check(InsertString, ("XY",), "aXYسلام", (0, 3))
        self.cur.home()
        self.check(InsertString, ("0",), "0aXYسلام", (0, 1))

    def test_invalid_insert_changes_nothing(self):
        self.write("ab")
        for bad in ("", "x\ny"):
            with self.assertRaises(ValueError):
                self.run_cmd(InsertString, bad)
        self.assertEqual(self.state(), ("ab", (0, 2)))

    def test_backspace(self):
        self.write("abc")
        self.check(Backspace, (), "ab", (0, 2))
        self.cur.goto(0, 1)
        self.check(Backspace, (), "b", (0, 0))

    def test_backspace_merges_with_previous_line(self):
        self.write("ab\ncd\n\nef")
        self.cur.goto(1, 0)
        self.check(Backspace, (), "abcd\n\nef", (0, 2))
        self.cur.goto(1, 0)                     # خط خالی
        self.check(Backspace, (), "abcd\nef", (0, 4))

    def test_delete(self):
        self.write("abc")
        self.cur.home()
        self.check(Delete, (), "bc", (0, 0))
        self.cur.goto(0, 1)
        self.check(Delete, (), "b", (0, 1))

    def test_delete_merges_with_next_line(self):
        self.write("ab\ncd\n\nef")
        self.cur.goto(0, 2)
        self.check(Delete, (), "abcd\n\nef", (0, 2))
        self.cur.goto(1, 0)                     # خط خالی
        self.check(Delete, (), "abcd\nef", (1, 0))

    def test_split_line(self):
        self.write("abcd")
        self.cur.goto(0, 2)
        self.check(SplitLine, (), "ab\ncd", (1, 0))
        self.cur.end()
        self.check(SplitLine, (), "ab\ncd\n", (2, 0))
        self.cur.goto(0, 0)
        self.check(SplitLine, (), "\nab\ncd\n", (1, 0))

    def test_document_edges(self):
        for kind in (Backspace, Delete):
            with self.assertRaises(ValueError):
                self.run_cmd(kind)
        self.write("a")
        with self.assertRaises(ValueError):
            self.run_cmd(Delete)
        self.cur.home()
        with self.assertRaises(ValueError):
            self.run_cmd(Backspace)
        self.assertEqual(self.state(), ("a", (0, 0)))

    def test_undo_past_replace_all(self):
        self.write("aba\ncab")
        self.hist.Execute(ReplaceAllCommand(self.doc, "a", "xyz"))
        self.hist.Undo()
        for _ in range(3):
            self.hist.Undo()
        self.assertEqual(self.state(), ("", (0, 0)))
        for _ in range(3):
            self.hist.Redo()
        self.assertEqual(self.state(), ("aba\ncab", (1, 3)))

    def test_random_edits_undo_and_redo_completely(self):
        rng = random.Random(4)
        clip = Clipboard()
        states = [self.state()]
        for _ in range(600):
            line = rng.randrange(self.doc.line_count())
            size = len(self.doc.get_line(line).chars)
            self.cur.goto(line, rng.randint(0, size))
            # جابه‌جایی آزاد مکان‌نما در تاریخچه نیست، پس فقط متن مقایسه می‌شود
            kind = rng.choice(["ins", "ins", "split", "back", "del", "cut", "paste"])
            try:
                if kind == "ins":
                    self.run_cmd(InsertString, rng.choice(["a", "bc", "سلام"]))
                elif kind == "split":
                    self.run_cmd(SplitLine)
                elif kind == "back":
                    self.run_cmd(Backspace)
                elif kind == "del":
                    self.run_cmd(Delete)
                elif kind == "cut":
                    sel = selection_from_columns(
                        self.cur.line_node, rng.randint(0, size), rng.randint(0, size))
                    self.run_cmd(CutCommand, sel, clip)
                else:
                    self.run_cmd(PasteCommand, clip)
            except ValueError:
                continue                        # کاری برای انجام نبود
            states.append(self.state())
        self.assertGreater(len(states), 300)
        for expected in reversed(states[:-1]):
            self.hist.Undo()
            self.assertEqual(self.state()[0], expected[0])
        for expected in states[1:]:
            self.hist.Redo()
            self.assertEqual(self.state()[0], expected[0])


if __name__ == "__main__":
    unittest.main()
