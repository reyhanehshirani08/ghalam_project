"""نفر ۵ — کلیپبورد جدا از سند، و فرمان‌های Copy / Cut / Paste.

کاملاً منطبق با قرارداد نفر دوم (command.py و undo_redo.py)
و متصل به ساختارهای نفر ۱ و ۳.
"""

from CharNode import Char_Node
from CharList import Char_list
from command import Command
from selection import node_at_column


def clone_chars(source):
    """رونوشت یک Char_list. هیچ گره‌ای با منبع مشترک نیست. Θ(n)."""
    out = Char_list()
    last = out.head
    count = 0
    node = source.head.next
    while node is not source.head:
        fresh = Char_Node(node.char)
        fresh.prev = last
        last.next = fresh
        last = fresh
        count += 1
        node = node.next
    last.next = out.head
    out.head.prev = last
    out.size = count
    return out


# جای برش و چسباندن با ستون نگه داشته می‌شود، نه با گره: Undo در ReplaceAll
# گره‌ی نویسه‌ی تازه می‌سازد و اشاره‌گر قدیمی به نویسه دیگر معتبر نیست.


def _column_of(chars, node):
    """ستون یک گره؛ نگهبان یعنی انتهای خط. O(n)."""
    col = 0
    current = chars.head.next
    while current is not node and current is not chars.head:
        current = current.next
        col += 1
    return col


def _place_cursor(cursor, line, col):
    cursor.set_position(line, node_at_column(line.chars, col).prev)


class Clipboard:
    """زنجیرهٔ جدا از سند. خالی یعنی Char_list فقط با نگهبان."""

    def __init__(self):
        self.chars = Char_list()

    def is_empty(self):
        return self.chars.is_empty()

    def text(self):
        return self.chars.to_string()

    def replace(self, new_chars):
        """شیء لیست قبلی را برمی‌گرداند. تعویض ارجاع O(1) است."""
        old = self.chars
        self.chars = new_chars
        return old


class CopyCommand(Command):
    """سند ثابت می‌ماند. Undo کلیپبورد قبلی را سر جایش می‌گذارد."""

    def __init__(self, selection, clipboard):
        if selection.is_empty():
            raise ValueError("empty selection")
        self.selection = selection
        self.clipboard = clipboard
        self._copy = None
        self._old = None

    def apply(self, document=None):
        if self._copy is None:
            piece = Char_list()
            last = piece.head
            count = 0
            node = self.selection.start
            while node is not self.selection.end:
                fresh = Char_Node(node.char)
                fresh.prev = last
                last.next = fresh
                last = fresh
                count += 1
                node = node.next
            last.next = piece.head
            piece.head.prev = last
            piece.size = count
            self._copy = piece
        self._old = self.clipboard.replace(self._copy)

    def unapply(self, document=None):
        self.clipboard.replace(self._old)

    # برای سازگاری کامل با کدهای قبلی
    Redo = apply
    Undo = unapply


class CutCommand(Command):
    """
    بازه را از خط جدا می‌کند و رونوشت را در کلیپبورد می‌گذارد.
    در Undo همان گره‌های جداشده را با splice_before به خط برمی‌گرداند.
    """

    def __init__(self, cursor, selection, clipboard):
        if selection.is_empty():
            raise ValueError("empty selection")
        self.cursor = cursor
        self.clipboard = clipboard
        self.line = selection.line_node
        self.start = _column_of(self.line.chars, selection.start)
        self.end = self.start + len(selection)
        self._before = (cursor.line_node, cursor.column())
        self._detached = None
        self._copy = None
        self._old_clip = None

    def apply(self, document=None):
        chars = self.line.chars
        on_line = self.cursor.line_node is self.line
        col = self.cursor.column()
        self._detached = chars.detach_range(
            node_at_column(chars, self.start), node_at_column(chars, self.end)
        )
        if self._copy is None:
            self._copy = clone_chars(self._detached)
        self._old_clip = self.clipboard.replace(self._copy)
        if on_line:
            # مکان‌نمای داخل بازه به ابتدای آن می‌رود؛ بعد از بازه، روی همان نویسه می‌ماند
            _place_cursor(self.cursor, self.line, min(col, self.start) + max(0, col - self.end))

    def unapply(self, document=None):
        chars = self.line.chars
        chars.splice_before(node_at_column(chars, self.start), self._detached)
        self.clipboard.replace(self._old_clip)
        _place_cursor(self.cursor, *self._before)

    Redo = apply
    Undo = unapply


class PasteCommand(Command):
    """
    رونوشت کلیپبورد را قبل از گرهٔ بعد از مکان‌نما وصل می‌کند.
    در Undo همان قطعه جدا می‌شود و کلیپبورد تغییر نمی‌کند.
    """

    def __init__(self, cursor, clipboard):
        if clipboard.is_empty():
            raise ValueError("empty clipboard")
        self.cursor = cursor
        self.clipboard = clipboard
        self.line = cursor.line_node
        self.col = cursor.column()
        self.length = len(clipboard.chars)
        self._held = clone_chars(clipboard.chars)

    def apply(self, document=None):
        chars = self.line.chars
        chars.splice_before(node_at_column(chars, self.col), self._held)
        _place_cursor(self.cursor, self.line, self.col + self.length)

    def unapply(self, document=None):
        chars = self.line.chars
        self._held = chars.detach_range(
            node_at_column(chars, self.col), node_at_column(chars, self.col + self.length)
        )
        _place_cursor(self.cursor, self.line, self.col)

    Redo = apply
    Undo = unapply
