import unittest

#   from linked_list import Document, LineNode
from Document import Document
from LineNode import Line_Node
from cursor import Cursor


def make_doc(*lines):
    # make_doc("ab","cd"):سند را از روی چند خط متن می سازد
    doc = Document()                      # سند تازه یک خط خالی دارد
    for i, text in enumerate(lines):
        if i > 0:
            doc.insert_line_after(i - 1, Line_Node())
        for j, ch in enumerate(text):
            doc.insert_char(i, j, ch)
    return doc


class TestInitial(unittest.TestCase):
    def test_new_cursor_at_document_start(self):
        c = Cursor(make_doc("ab", "cd"))
        self.assertEqual(c.get_line_col(), (0, 0))
        self.assertTrue(c.at_document_start())

    def test_empty_document_all_moves_do_nothing(self):
        c = Cursor(Document())
        self.assertFalse(c.left())
        self.assertFalse(c.right())
        self.assertFalse(c.up())
        self.assertFalse(c.down())
        c.home()
        c.end()
        self.assertEqual(c.get_line_col(), (0, 0))
        self.assertTrue(c.at_document_start() and c.at_document_end())


class TestLeftRight(unittest.TestCase):
    def test_right_inside_line(self):
        c = Cursor(make_doc("abc"))
        self.assertTrue(c.right())
        self.assertEqual(c.get_line_col(), (0, 1))
        self.assertEqual(c.char_before(), "a")
        self.assertEqual(c.char_after(), "b")

    def test_right_at_end_of_line_goes_to_next_line(self):
        c = Cursor(make_doc("ab", "cd"))
        c.right()
        c.right()                          # آخر خط اول
        self.assertTrue(c.right())
        self.assertEqual(c.get_line_col(), (1, 0))

    def test_right_at_end_of_document(self):
        c = Cursor(make_doc("ab"))
        c.end()
        self.assertFalse(c.right())
        self.assertEqual(c.get_line_col(), (0, 2))

    def test_left_inside_line(self):
        c = Cursor(make_doc("abc"))
        c.end()
        self.assertTrue(c.left())
        self.assertEqual(c.get_line_col(), (0, 2))

    def test_left_at_start_of_line_goes_to_end_of_previous(self):
        c = Cursor(make_doc("ab", "cd"))
        c.goto(1, 0)
        self.assertTrue(c.left())
        self.assertEqual(c.get_line_col(), (0, 2))

    def test_left_at_document_start(self):
        c = Cursor(make_doc("ab"))
        self.assertFalse(c.left())
        self.assertEqual(c.get_line_col(), (0, 0))

    def test_move_through_empty_line(self):
        c = Cursor(make_doc("a", "", "b"))
        c.goto(0, 1)
        c.right()                          # خط خالی
        self.assertEqual(c.get_line_col(), (1, 0))
        c.right()                          # خط سوم
        self.assertEqual(c.get_line_col(), (2, 0))
        c.left()
        c.left()                           # برگشت به آخر خط اول
        self.assertEqual(c.get_line_col(), (0, 1))

    def test_walk_whole_document_and_back(self):
        c = Cursor(make_doc("ab", "", "c"))
        steps = 0
        while c.right():
            steps += 1
        self.assertTrue(c.at_document_end())
        while c.left():
            steps -= 1
        self.assertEqual(steps, 0)
        self.assertTrue(c.at_document_start())


class TestUpDown(unittest.TestCase):
    def test_down_keeps_column(self):
        c = Cursor(make_doc("abcd", "wxyz"))
        c.goto(0, 2)
        self.assertTrue(c.down())
        self.assertEqual(c.get_line_col(), (1, 2))

    def test_down_to_shorter_line_clamps_to_end(self):
        c = Cursor(make_doc("abcdef", "xy"))
        c.goto(0, 5)
        c.down()
        self.assertEqual(c.get_line_col(), (1, 2))

    def test_up_to_shorter_line_clamps_to_end(self):
        c = Cursor(make_doc("xy", "abcdef"))
        c.goto(1, 5)
        c.up()
        self.assertEqual(c.get_line_col(), (0, 2))

    def test_down_into_empty_line(self):
        c = Cursor(make_doc("abc", "", "def"))
        c.goto(0, 2)
        c.down()
        self.assertEqual(c.get_line_col(), (1, 0))

    def test_up_at_first_line(self):
        c = Cursor(make_doc("ab", "cd"))
        c.goto(0, 1)
        self.assertFalse(c.up())
        self.assertEqual(c.get_line_col(), (0, 1))

    def test_down_at_last_line(self):
        c = Cursor(make_doc("ab", "cd"))
        c.goto(1, 1)
        self.assertFalse(c.down())
        self.assertEqual(c.get_line_col(), (1, 1))


class TestHomeEnd(unittest.TestCase):
    def test_home_and_end(self):
        c = Cursor(make_doc("abc"))
        c.goto(0, 1)
        c.end()
        self.assertEqual(c.get_line_col(), (0, 3))
        self.assertTrue(c.at_line_end())
        c.home()
        self.assertEqual(c.get_line_col(), (0, 0))
        self.assertTrue(c.at_line_start())

    def test_home_end_on_empty_line(self):
        c = Cursor(make_doc("a", ""))
        c.goto(1, 0)
        c.end()
        self.assertEqual(c.get_line_col(), (1, 0))
        c.home()
        self.assertEqual(c.get_line_col(), (1, 0))

    def test_home_end_only_affect_current_line(self):
        c = Cursor(make_doc("ab", "cd"))
        c.goto(1, 1)
        c.home()
        self.assertEqual(c.get_line_col(), (1, 0))


class TestGoto(unittest.TestCase):
    def test_goto_valid(self):
        c = Cursor(make_doc("abc", "defg"))
        c.goto(1, 3)
        self.assertEqual(c.get_line_col(), (1, 3))
        self.assertEqual(c.char_before(), "f")

    def test_goto_column_too_large_clamps(self):
        c = Cursor(make_doc("abc", "de"))
        c.goto(1, 99)
        self.assertEqual(c.get_line_col(), (1, 2))

    def test_goto_line_out_of_range(self):
        c = Cursor(make_doc("abc", "de"))
        with self.assertRaises(IndexError):
            c.goto(2, 0)
        with self.assertRaises(IndexError):
            c.goto(-1, 0)
        with self.assertRaises(IndexError):
            c.goto(0, -1)

    def test_failed_goto_does_not_move_cursor(self):
        c = Cursor(make_doc("abc", "de"))
        c.goto(0, 2)
        with self.assertRaises(IndexError):
            c.goto(5, 0)
        self.assertEqual(c.get_line_col(), (0, 2))

    def test_goto_empty_line(self):
        c = Cursor(make_doc("abc", "", "d"))
        c.goto(1, 5)
        self.assertEqual(c.get_line_col(), (1, 0))


class TestPositionInterface(unittest.TestCase):
    def test_get_and_set_position(self):
        c = Cursor(make_doc("abc", "def"))
        c.goto(1, 2)
        saved = c.get_position()
        c.goto(0, 0)
        c.set_position(*saved)
        self.assertEqual(c.get_line_col(), (1, 2))

    def test_char_before_after_at_edges(self):
        c = Cursor(make_doc("ab"))
        self.assertIsNone(c.char_before())
        self.assertEqual(c.char_after(), "a")
        c.end()
        self.assertEqual(c.char_before(), "b")
        self.assertIsNone(c.char_after())

    def test_cursor_is_pointer_not_number(self):
        # با درج کاراکتر در ابتدای خط، مکان‌نما همچنان بعد از همان نویسه می‌ماند
        doc = make_doc("abc")
        c = Cursor(doc)
        c.goto(0, 2)                        # بین b و c
        doc.insert_char(0, 0, "X")          # "Xabc"
        self.assertEqual(c.char_before(), "b")
        self.assertEqual(c.char_after(), "c")
        self.assertEqual(c.column(), 3)     # ستون خودش درست حساب می‌شود


class TestPersian(unittest.TestCase):
    def test_persian_text(self):
        c = Cursor(make_doc("سلام", "دنیا"))
        c.goto(0, 4)
        c.right()
        self.assertEqual(c.get_line_col(), (1, 0))
        self.assertEqual(c.char_after(), "د")


class TestLargeInput(unittest.TestCase):
    def test_many_lines(self):
        c = Cursor(make_doc(*["abc"] * 500))
        c.goto(499, 3)
        self.assertEqual(c.line_index(), 499)
        for _ in range(499):
            self.assertTrue(c.up())
        self.assertFalse(c.up())


if __name__ == "__main__":
    unittest.main()
