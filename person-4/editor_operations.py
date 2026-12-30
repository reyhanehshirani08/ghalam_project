# editor_operations.py - عملیات اصلی ویرایش متن (نفر ۴)
#
# هر عملیات یک Command نفر ۲ است، پس با UndoRedoManager اجرا می‌شود:
#   manager.Execute(InsertString(cursor, "سلام"))
#   manager.Execute(Backspace(cursor))
#   manager.Execute(Delete(cursor))
#   manager.Execute(SplitLine(cursor))          # Enter
#
# اگر کاری برای انجام نباشد (مثلاً Backspace در اول سند)، ساختن فرمان
# ValueError می‌دهد و چیزی وارد پشته‌ی Undo نمی‌شود.
#
# جای ویرایش با (گره‌ی خط، ستون) نگه داشته می‌شود، چون Undo در ReplaceAll
# گره‌ی نویسه‌ی تازه می‌سازد و اشاره‌گر قدیمی به نویسه دیگر معتبر نیست.
# خود گره‌ها جدا و دوباره وصل می‌شوند و کپی نمی‌شوند.
#
# در تحلیل‌ها: n = طول خط، k = طول رشته، L = تعداد خطوط

from CharList import Char_list
from LineNode import Line_Node
from command import Command
from selection import node_at_column


def _place_cursor(cursor, line, col):           # زمان: O(n)   حافظه: O(1)
    cursor.set_position(line, node_at_column(line.chars, col).prev)


def _take(line, start, end):                    # زمان: O(n)   حافظه: O(1)
    # نویسه‌های [start, end) را از خط جدا می‌کند
    if start == end:
        return Char_list()
    chars = line.chars
    return chars.detach_range(node_at_column(chars, start), node_at_column(chars, end))


def _split(doc, line, col, new_line):           # زمان: O(n + L)   حافظه: O(1)
    # نویسه‌های بعد از col به new_line می‌روند و new_line زیر line وصل می‌شود
    new_line.chars.splice_before(new_line.chars.head, _take(line, col, len(line.chars)))
    doc.lines.insert_after(line, new_line)


def _merge_next(doc, line):                     # زمان: O(n + L)   حافظه: O(1)
    # خط بعدی را به انتهای line می‌چسباند و گره‌ی خالی‌شده‌ی آن را برمی‌گرداند
    next_line = line.next
    line.chars.splice_before(line.chars.head, next_line.chars)
    return doc.lines.remove_node(next_line)


class InsertString(Command):
    """درج یک نویسه یا یک رشته‌ی تک‌خطی در جای مکان‌نما."""

    def __init__(self, cursor, text):           # زمان: O(n + k^2)   حافظه: O(k)
        if not text:
            raise ValueError("empty text")
        self.cursor = cursor
        self.line = cursor.line_node
        self.col = cursor.column()
        self.length = len(text)
        # اول قطعه کامل ساخته می‌شود تا نویسه‌ی نامعتبر (مثل \n) سند را نصفه تغییر ندهد
        self._piece = Char_list()
        for ch in text:
            self._piece.insert_before(self._piece.head, ch)

    def Redo(self):                             # زمان: O(n + k)   حافظه: O(1)
        chars = self.line.chars
        chars.splice_before(node_at_column(chars, self.col), self._piece)
        _place_cursor(self.cursor, self.line, self.col + self.length)

    def Undo(self):                             # زمان: O(n + k)   حافظه: O(1)
        self._piece = _take(self.line, self.col, self.col + self.length)
        _place_cursor(self.cursor, self.line, self.col)


class SplitLine(Command):
    """Enter: شکستن خط در جای مکان‌نما. مکان‌نما اول خط جدید می‌رود."""

    def __init__(self, cursor):                 # زمان: O(n)   حافظه: O(1)
        self.cursor = cursor
        self.line = cursor.line_node
        self.col = cursor.column()
        self._new_line = Line_Node()

    def Redo(self):                             # زمان: O(n + L)   حافظه: O(1)
        _split(self.cursor.doc, self.line, self.col, self._new_line)
        _place_cursor(self.cursor, self._new_line, 0)

    def Undo(self):                             # زمان: O(n + L)   حافظه: O(1)
        _merge_next(self.cursor.doc, self.line)
        _place_cursor(self.cursor, self.line, self.col)


class Delete(Command):
    """حذف نویسه‌ی بعد از مکان‌نما؛ در انتهای خط، ادغام با خط بعدی."""

    def __init__(self, cursor):                 # زمان: O(n)   حافظه: O(1)
        if cursor.at_document_end():
            raise ValueError("nothing to delete")
        self.cursor = cursor
        self.line = cursor.line_node
        self.col = cursor.column()
        self._before = (self.line, self.col)    # جای مکان‌نما بعد از Undo
        self._char = None                       # نویسه‌ی حذف‌شده
        self._old_line = None                   # یا خط ادغام‌شده

    def Redo(self):                             # زمان: O(n + L)   حافظه: O(1)
        if self.col < len(self.line.chars):
            self._char = _take(self.line, self.col, self.col + 1)
        else:
            self._old_line = _merge_next(self.cursor.doc, self.line)
        _place_cursor(self.cursor, self.line, self.col)

    def Undo(self):                             # زمان: O(n + L)   حافظه: O(1)
        if self._old_line is None:
            chars = self.line.chars
            chars.splice_before(node_at_column(chars, self.col), self._char)
        else:
            _split(self.cursor.doc, self.line, self.col, self._old_line)
        _place_cursor(self.cursor, *self._before)


class Backspace(Delete):
    """حذف نویسه‌ی قبل از مکان‌نما؛ در ابتدای خط، ادغام با خط قبلی."""

    def __init__(self, cursor):                 # زمان: O(n)   حافظه: O(1)
        before = (cursor.line_node, cursor.column())
        if not cursor.left():
            raise ValueError("nothing to delete")
        # Backspace یعنی یک قدم به چپ و بعد Delete
        super().__init__(cursor)
        self._before = before
        _place_cursor(cursor, *before)          # تا قبل از اجرا مکان‌نما جابه‌جا نشود
