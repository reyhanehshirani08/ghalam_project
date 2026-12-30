# test_search_replace_undo.py
# آزمون اتصال ReplaceAllCommand به UndoRedoManager نفر دوم
# اجرا:  python -m unittest -v test_search_replace_undo
# فایل‌های لازم، همه در یک پوشه:
#   search_replace.py و test_search_replace.py (کمک‌تابع‌های make_doc و text_of و check_doc از آن می‌آیند)
#   نفر اول:  CharNode.py، CharList.py، LineNode.py، LineList.py، Document.py
#   نفر دوم:  command.py، stack.py، undo_redo.py

import unittest

from search_replace import ReplaceAllCommand
from test_search_replace import check_doc, make_doc, text_of
from undo_redo import UndoRedoManager


class TestWithUndoRedoManager(unittest.TestCase):
    def test_execute_undo_redo(self):
        doc = make_doc("list one\nlist two")
        manager = UndoRedoManager()
        manager.Execute(ReplaceAllCommand(doc, "list", "List"))
        self.assertEqual(text_of(doc), "List one\nList two")
        manager.Undo()
        self.assertEqual(text_of(doc), "list one\nlist two")
        manager.Redo()
        self.assertEqual(text_of(doc), "List one\nList two")
        check_doc(doc)

    def test_execute_returns_the_command(self):
        # Execute خود فرمان را برمی‌گرداند؛ تعداد را از count و summary می‌گیریم
        doc = make_doc("a a a")
        manager = UndoRedoManager()
        cmd = manager.Execute(ReplaceAllCommand(doc, "a", "b"))
        self.assertEqual(cmd.count, 3)
        self.assertEqual(cmd.summary(), "3 replacements")

    def test_two_replacements_undo_in_order(self):
        doc = make_doc("cat dog cat")
        manager = UndoRedoManager()
        manager.Execute(ReplaceAllCommand(doc, "cat", "bird"))
        manager.Execute(ReplaceAllCommand(doc, "bird", "fish fish"))
        self.assertEqual(text_of(doc), "fish fish dog fish fish")
        manager.Undo()
        self.assertEqual(text_of(doc), "bird dog bird")
        manager.Undo()
        self.assertEqual(text_of(doc), "cat dog cat")
        manager.Redo()
        manager.Redo()
        self.assertEqual(text_of(doc), "fish fish dog fish fish")
        check_doc(doc)

    def test_new_command_clears_redo(self):
        doc = make_doc("a b")
        manager = UndoRedoManager()
        manager.Execute(ReplaceAllCommand(doc, "a", "x"))
        manager.Undo()
        manager.Execute(ReplaceAllCommand(doc, "b", "y"))
        self.assertEqual(text_of(doc), "a y")
        with self.assertRaises(Exception):
            manager.Redo()                      # پشته‌ی Redo خالی شده است
        manager.Undo()
        self.assertEqual(text_of(doc), "a b")

    def test_nothing_found(self):
        # Execute همیشه Redo را صدا می‌زند؛ پس حتی وقتی رخدادی نیست فرمان «اعمال‌شده»
        # حساب می‌شود (applied == True) و Undo و Redo پشت‌سرش خطا نمی‌دهند
        doc = make_doc("hello")
        manager = UndoRedoManager()
        cmd = manager.Execute(ReplaceAllCommand(doc, "zzz", "y"))
        self.assertFalse(cmd.changed)
        self.assertTrue(cmd.applied)
        manager.Undo()
        manager.Redo()
        self.assertEqual(text_of(doc), "hello")

    def test_many_undo_redo_cycles(self):
        original = "foo bar foo\nfoo\n\nbar foo"
        doc = make_doc(original)
        manager = UndoRedoManager()
        manager.Execute(ReplaceAllCommand(doc, "foo", "quux"))
        manager.Execute(ReplaceAllCommand(doc, "bar", ""))
        final = text_of(doc)
        for i in range(10):
            manager.Undo()
            manager.Undo()
            self.assertEqual(text_of(doc), original)
            manager.Redo()
            manager.Redo()
            self.assertEqual(text_of(doc), final)
        check_doc(doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
