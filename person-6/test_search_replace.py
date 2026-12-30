# test_search_replace.py
# آزمون‌های جست‌وجو و جایگزینی
# اجرا:  python -m unittest -v test_search_replace
# فایل‌های لازم، کنار همین فایل در یک پوشه:
#   search_replace.py
#   نفر اول:  CharNode.py، CharList.py، LineNode.py، LineList.py، Document.py
#   نفر دوم:  command.py و stack.py

import random
import unittest

from command import Command
from Document import Document
from LineNode import Line_Node
from search_replace import (
    ReplaceAllCommand, SearchError, count_occurrences, find_all, find_next,
    format_match, replace_all,
)


# ---------------------------------------------------------------------------
# کمک‌تابع‌ها
# ---------------------------------------------------------------------------

def make_doc(text):
    # از متن یک سند می‌سازیم (جداکننده‌ی خطوط "\n")
    doc = Document()
    doc.lines.clear()   # سند تازه یک خط خالی دارد؛ از صفر می‌سازیم
    for part in text.split("\n"):
        line = Line_Node()
        for ch in part:
            line.chars.insert_before(line.chars.head, ch)
        doc.lines.insert_before(doc.lines.head, line)
    return doc


def text_of(doc):
    # متن سند را با پیمایش گره‌ها می‌سازیم
    lines = []
    line_node = doc.lines.head.next
    while line_node is not doc.lines.head:
        text = ""
        node = line_node.chars.head.next
        while node is not line_node.chars.head:
            text += node.char
            node = node.next
        lines.append(text)
        line_node = line_node.next
    return "\n".join(lines)


def check_list(lst):
    # لیست حلقوی و دوطرفه: node.next.prev باید خود node باشد و
    # اندازه‌ی ذخیره‌شده باید با تعداد واقعی گره‌ها برابر باشد
    count = 0
    node = lst.head.next
    while node is not lst.head:
        assert node.next.prev is node
        count += 1
        node = node.next
    assert lst.head.next.prev is lst.head
    assert count == len(lst)


def check_doc(doc):
    check_list(doc.lines)
    line_node = doc.lines.head.next
    while line_node is not doc.lines.head:
        check_list(line_node.chars)
        line_node = line_node.next


# ---------------------------------------------------------------------------
# جست‌وجو
# ---------------------------------------------------------------------------

class TestFindNext(unittest.TestCase):
    def setUp(self):
        self.doc = make_doc("hello world\nfoo bar\nworld hello")

    def test_basic(self):
        self.assertEqual(find_next(self.doc, "world"), (0, 6))

    def test_start_position_is_included(self):
        self.assertEqual(find_next(self.doc, "hello", 0, 0), (0, 0))
        self.assertEqual(find_next(self.doc, "hello", 0, 1), (2, 6))

    def test_goes_to_next_line(self):
        self.assertEqual(find_next(self.doc, "foo", 0, 5), (1, 0))

    def test_not_found(self):
        self.assertIsNone(find_next(self.doc, "zzz"))
        self.assertIsNone(find_next(self.doc, "hello", 2, 7))

    def test_start_and_end_of_line(self):
        doc = make_doc("abc\nxabc\nabcx\nab")
        self.assertEqual(find_next(doc, "abc"), (0, 0))
        self.assertEqual(find_next(doc, "abc", 0, 1), (1, 1))
        self.assertEqual(find_next(doc, "c"), (0, 2))
        self.assertEqual(find_next(doc, "ab", 3, 0), (3, 0))

    def test_all_occurrences_one_by_one(self):
        doc = make_doc("a a a\na")
        found = []
        pos = find_next(doc, "a")
        while pos is not None:
            found.append(pos)
            pos = find_next(doc, "a", pos[0], pos[1] + 1)
        self.assertEqual(found, [(0, 0), (0, 2), (0, 4), (1, 0)])

    def test_cursor_at_end_of_line(self):
        doc = make_doc("ab\nab")
        self.assertEqual(find_next(doc, "ab", 0, 2), (1, 0))

    def test_partial_match(self):
        self.assertEqual(find_next(make_doc("aaab"), "aab"), (0, 1))
        self.assertEqual(find_next(make_doc("abababc"), "ababc"), (0, 2))

    def test_pattern_longer_than_line(self):
        self.assertIsNone(find_next(make_doc("ab"), "abc"))

    def test_is_case_sensitive(self):
        self.assertIsNone(find_next(make_doc("Hello"), "hello"))

    def test_bad_input(self):
        for bad in ("", "a\nb", None):
            with self.assertRaises(SearchError):
                find_next(self.doc, bad)
        with self.assertRaises(IndexError):
            find_next(self.doc, "a", 9, 0)
        with self.assertRaises(IndexError):
            find_next(self.doc, "a", -1, 0)
        with self.assertRaises(IndexError):
            find_next(self.doc, "a", 0, 99)

    def test_empty_documents(self):
        new_doc = Document()            # یک خط خالی
        self.assertIsNone(find_next(new_doc, "a"))
        no_lines = Document()
        no_lines.lines.clear()          # بدون هیچ خط
        self.assertIsNone(find_next(no_lines, "a"))
        self.assertEqual(count_occurrences(no_lines, "a"), 0)

    def test_persian(self):
        doc = make_doc("سلام دنیا\nدنیا سلام")
        self.assertEqual(find_next(doc, "دنیا"), (0, 5))
        self.assertEqual(find_next(doc, "سلام", 0, 1), (1, 5))


class TestFindAll(unittest.TestCase):
    def test_several_occurrences(self):
        doc = make_doc("ab ab\nxab\nab")
        self.assertEqual(find_all(doc, "ab"), [(0, 0), (0, 3), (1, 1), (2, 0)])
        self.assertEqual(count_occurrences(doc, "ab"), 4)

    def test_no_overlap(self):
        self.assertEqual(count_occurrences(make_doc("aaaa"), "aa"), 2)
        self.assertEqual(count_occurrences(make_doc("aaa"), "aa"), 1)
        self.assertEqual(count_occurrences(make_doc("abababa"), "aba"), 2)

    def test_none(self):
        self.assertEqual(find_all(make_doc("hello"), "x"), [])
        self.assertEqual(count_occurrences(make_doc("hello"), "x"), 0)

    def test_does_not_change_document(self):
        doc = make_doc("abc abc")
        find_all(doc, "abc")
        self.assertEqual(text_of(doc), "abc abc")
        check_doc(doc)

    def test_bad_input(self):
        with self.assertRaises(SearchError):
            find_all(make_doc("abc"), "")


class TestFormatMatch(unittest.TestCase):
    def test_marker_under_match(self):
        doc = make_doc("one\nhello world")
        position = find_next(doc, "world")
        self.assertEqual(format_match(doc, position, 5),
                         "2: hello world\n" + " " * 9 + "^^^^^")

    def test_first_line(self):
        doc = make_doc("abc")
        self.assertEqual(format_match(doc, (0, 1), 2), "1: abc\n" + "   " + " " + "^^")


# ---------------------------------------------------------------------------
# جایگزینی همه
# ---------------------------------------------------------------------------

class TestReplaceAll(unittest.TestCase):
    def check(self, text, pattern, replacement, expected, count):
        # Redo، Undo، دوباره Redo و دوباره Undo؛ هر بار متن و سلامت لیست‌ها را چک می‌کنیم
        doc = make_doc(text)
        cmd = ReplaceAllCommand(doc, pattern, replacement)
        self.assertEqual(cmd.Redo(), count)
        self.assertEqual(text_of(doc), expected)
        check_doc(doc)
        cmd.Undo()
        self.assertEqual(text_of(doc), text)
        check_doc(doc)
        self.assertEqual(cmd.Redo(), count)
        self.assertEqual(text_of(doc), expected)
        check_doc(doc)
        cmd.Undo()
        self.assertEqual(text_of(doc), text)
        check_doc(doc)

    def test_same_length(self):
        self.check("list List\nlist", "list", "LIST", "LIST List\nLIST", 2)

    def test_shorter(self):
        self.check("hello hello", "hello", "hi", "hi hi", 2)

    def test_longer(self):
        self.check("ab ab", "ab", "xyzxyz", "xyzxyz xyzxyz", 2)

    def test_delete(self):
        self.check("a-b-c", "-", "", "abc", 2)

    def test_not_found(self):
        self.check("hello", "zzz", "y", "hello", 0)

    def test_start_and_end_of_line(self):
        self.check("ab-mid-ab\nab\nxab", "ab", "Z", "Z-mid-Z\nZ\nxZ", 4)

    def test_adjacent_matches(self):
        self.check("aaaa", "a", "bb", "bbbbbbbb", 4)
        self.check("aaaa", "a", "", "", 4)
        self.check("aaaaa", "aa", "b", "bba", 2)
        self.check("ababab", "ab", "", "", 3)

    def test_replacement_contains_pattern(self):
        self.check("a b a", "a", "aa", "aa b aa", 2)
        self.check("x", "x", "xx", "xx", 1)

    def test_several_lines(self):
        self.check("l1 foo foo\nl2\nfoo l3 foo\n", "foo", "bar",
                   "l1 bar bar\nl2\nbar l3 bar\n", 4)

    def test_whole_line_replaced(self):
        self.check("abc\nabc", "abc", "z", "z\nz", 2)

    def test_persian(self):
        self.check("سلام دنیا", "دنیا", "جهان", "سلام جهان", 1)

    def test_many_undo_redo(self):
        doc = make_doc("a a a\na\n\na a")
        cmd = ReplaceAllCommand(doc, "a", "bcd")
        for i in range(5):
            cmd.Redo()
            self.assertEqual(text_of(doc), "bcd bcd bcd\nbcd\n\nbcd bcd")
            cmd.Undo()
            self.assertEqual(text_of(doc), "a a a\na\n\na a")
        check_doc(doc)

    def test_two_commands(self):
        doc = make_doc("cat dog cat")
        first = ReplaceAllCommand(doc, "cat", "bird")
        second = ReplaceAllCommand(doc, "bird", "fish fish")
        first.Redo()
        second.Redo()
        self.assertEqual(text_of(doc), "fish fish dog fish fish")
        second.Undo()
        self.assertEqual(text_of(doc), "bird dog bird")
        first.Undo()
        self.assertEqual(text_of(doc), "cat dog cat")
        first.Redo()
        second.Redo()
        self.assertEqual(text_of(doc), "fish fish dog fish fish")
        check_doc(doc)

    def test_is_a_command(self):
        cmd = ReplaceAllCommand(make_doc("a"), "a", "b")
        self.assertIsInstance(cmd, Command)

    def test_count_changed_and_summary(self):
        cmd = ReplaceAllCommand(make_doc("list list\nlist"), "list", "List")
        cmd.Redo()
        self.assertEqual(cmd.count, 3)
        self.assertTrue(cmd.changed)
        self.assertEqual(cmd.summary(), "3 replacements")
        nothing = ReplaceAllCommand(make_doc("abc"), "zzz", "y")
        nothing.Redo()
        self.assertFalse(nothing.changed)
        self.assertEqual(nothing.summary(), "0 replacements")

    def test_undo_stack(self):
        # بعد از Redo هر جایگزینی یک رکورد روی پشته است و بعد از Undo پشته خالی می‌شود
        doc = make_doc("a a a\na")
        cmd = ReplaceAllCommand(doc, "a", "bb")
        cmd.Redo()
        self.assertEqual(cmd.records.Size(), 4)
        cmd.Undo()
        self.assertTrue(cmd.records.IsEmpty())
        cmd.Redo()
        self.assertEqual(cmd.records.Size(), 4)
        self.assertEqual(cmd.count, 4)

    def test_replace_all_function(self):
        doc = make_doc("a.b.c")
        self.assertEqual(replace_all(doc, ".", "::"), 2)
        self.assertEqual(text_of(doc), "a::b::c")

    def test_bad_input_and_state(self):
        doc = make_doc("abc")
        with self.assertRaises(SearchError):
            ReplaceAllCommand(doc, "", "x")
        with self.assertRaises(SearchError):
            ReplaceAllCommand(doc, "a", "x\ny")
        with self.assertRaises(SearchError):
            ReplaceAllCommand(doc, "a\nb", "x")
        with self.assertRaises(SearchError):
            ReplaceAllCommand(doc, "a", None)
        cmd = ReplaceAllCommand(doc, "a", "b")
        with self.assertRaises(RuntimeError):
            cmd.Undo()                      # هنوز انجام نشده
        cmd.Redo()
        self.assertEqual(cmd.Redo(), 1)     # دوباره Redo اثری ندارد
        self.assertEqual(text_of(doc), "bbc")

    def test_empty_documents(self):
        self.assertEqual(ReplaceAllCommand(Document(), "a", "b").Redo(), 0)
        doc = Document()
        doc.lines.clear()
        self.assertEqual(ReplaceAllCommand(doc, "a", "b").Redo(), 0)

    def test_big_document(self):
        doc = make_doc("\n".join(["foo bar foo"] * 1000))
        cmd = ReplaceAllCommand(doc, "foo", "quux")
        self.assertEqual(cmd.Redo(), 2000)
        self.assertEqual(count_occurrences(doc, "quux"), 2000)
        cmd.Undo()
        self.assertEqual(count_occurrences(doc, "foo"), 2000)
        check_doc(doc)


class TestRandom(unittest.TestCase):
    # نتیجه را با str.replace خود پایتون مقایسه می‌کنیم (فقط داخل آزمون)
    def test_random_texts(self):
        rng = random.Random(2024)
        for i in range(300):
            lines = []
            for j in range(rng.randint(1, 6)):
                lines.append("".join(rng.choice("ab ") for k in range(rng.randint(0, 12))))
            text = "\n".join(lines)
            pattern = "".join(rng.choice("ab") for k in range(rng.randint(1, 3)))
            replacement = rng.choice(["", "a", "ab", "bbb", "x", "aa"])
            expected = "\n".join(line.replace(pattern, replacement) for line in lines)
            expected_count = sum(line.count(pattern) for line in lines)

            doc = make_doc(text)
            self.assertEqual(count_occurrences(doc, pattern), expected_count)
            cmd = ReplaceAllCommand(doc, pattern, replacement)
            self.assertEqual(cmd.Redo(), expected_count)
            self.assertEqual(text_of(doc), expected, (text, pattern, replacement))
            check_doc(doc)
            cmd.Undo()
            self.assertEqual(text_of(doc), text, (text, pattern, replacement))
            check_doc(doc)
            cmd.Redo()
            self.assertEqual(text_of(doc), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
