import unittest

from Document import Document
from LineNode import Line_Node
from cursor import Cursor
from undo_redo import UndoRedoManager
from clipboard import Clipboard, CopyCommand, CutCommand, PasteCommand
from selection import selection_from_columns


def doc_with(text):
    """یک سند یک‌خطی. شماره‌ی خط و ستون از صفر است."""
    doc = Document()
    for index, ch in enumerate(text):
        doc.insert_char(0, index, ch)
    return doc


class TestClipboardWithUndo(unittest.TestCase):
    def test_undo_redo_with_person2(self):
        doc = doc_with("abcdef")
        cur = Cursor(doc)
        cur.goto(0, 4)
        clip = Clipboard()
        hist = UndoRedoManager()

        # Execute آرگومان سند نمی‌گیرد و Redo() را بدون آرگومان صدا می‌زند
        hist.Execute(CutCommand(cur, selection_from_columns(doc.get_line(0), 1, 4), clip))
        self.assertEqual(doc.get_text(), "aef")

        hist.Undo()
        self.assertEqual(doc.get_text(), "abcdef")
        self.assertEqual(cur.column(), 4)
        self.assertTrue(clip.is_empty())

        hist.Redo()
        self.assertEqual(doc.get_text(), "aef")
        self.assertEqual(clip.text(), "bcd")

        cur.home()
        hist.Execute(PasteCommand(cur, clip))
        self.assertEqual(doc.get_text(), "bcdaef")

        hist.Undo()
        self.assertEqual(doc.get_text(), "aef")
        self.assertEqual(clip.text(), "bcd")

        hist.Redo()
        self.assertEqual(doc.get_text(), "bcdaef")

    def test_copy_does_not_change_document(self):
        doc = doc_with("abcdef")
        clip = Clipboard()
        hist = UndoRedoManager()
        hist.Execute(CopyCommand(selection_from_columns(doc.get_line(0), 1, 4), clip))
        self.assertEqual(doc.get_text(), "abcdef")
        self.assertEqual(clip.text(), "bcd")
        hist.Undo()
        self.assertTrue(clip.is_empty())
        self.assertEqual(doc.get_text(), "abcdef")

    def test_paste_can_repeat(self):
        doc = doc_with("ab")
        cur = Cursor(doc)
        cur.end()
        clip = Clipboard()
        hist = UndoRedoManager()
        hist.Execute(CopyCommand(selection_from_columns(doc.get_line(0), 0, 2), clip))
        hist.Execute(PasteCommand(cur, clip))
        hist.Execute(PasteCommand(cur, clip))
        self.assertEqual(doc.get_text(), "ababab")
        self.assertEqual(clip.text(), "ab")


if __name__ == "__main__":
    unittest.main()
