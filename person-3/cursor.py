# cursor.py - مکان‌نمای ویرایشگر قلم
#
# مکان نما:عدد ( شماره‌ی خط و ستون) نیست؛ دو اشاره گر است
#   line_node : گره‌ی خطی که مکان‌نما توی آن است
#   prev_char : گره‌ی نویسه‌ی «قبل از» مکان‌نما
# باشد(head)اگر نگهبان 
# یعنی مکان نمااول خط است
#
# (head)ساختار سند:لیست حلقوی دوطرفه با یک نگهبان
#   head.next = اولین گره   |   head.prev = آخرین گره
#  است head همان head.next در لیست خالی
# شماره‌ی خط و ستون از صفر شروع می‌شود


class Cursor:
    def __init__(self, doc):
        self.doc = doc
        first_line = doc.lines.head.next        # اولین خط واقعی (بعد از نگهبان)
        self.line_node = first_line
        self.prev_char = first_line.chars.head  # نگهبان = اول خط

    def _lines_head(self):
        # نگهبان لیست خطوط؛ رسیدن به آن یعنی از سند بیرون زده‌ایم
        return self.doc.lines.head

    @staticmethod
    def _node_at_column(chars, col):
        # از نگهبان شروع می‌کند و col قدم جلو می‌رود (یا تا آخر خط)
        node = chars.head
        steps = 0
        while steps < col and node.next is not chars.head:
            node = node.next
            steps += 1
        return node

    # ---------- چپ و راست: O(1) ----------
    def left(self):
        chars = self.line_node.chars
        # حالت ۱: وسط خط هستیم، یک نویسه به عقب
        if self.prev_char is not chars.head:
            self.prev_char = self.prev_char.prev
            return True
        # حالت ۲: اول خط هستیم، برو آخر خط قبلی
        prev_line = self.line_node.prev
        if prev_line is self._lines_head():
            return False                        # اول سند است، جایی نیست
        self.line_node = prev_line
        # head.prev آخرین نویسه است (اگر خط خالی باشد، خود نگهبان)
        self.prev_char = prev_line.chars.head.prev
        return True

    def right(self):
        chars = self.line_node.chars
        nxt = self.prev_char.next
        # حالت ۱: هنوز نویسه‌ای بعد از مکان‌نما هست
        if nxt is not chars.head:
            self.prev_char = nxt
            return True
        # حالت ۲: آخر خط هستیم، برو اول خط بعدی
        next_line = self.line_node.next
        if next_line is self._lines_head():
            return False                        # آخر سند است
        self.line_node = next_line
        self.prev_char = next_line.chars.head
        return True

    # ---------- بالا و پایین: O(c) ----------
    # c = ستون فعلی. ستون را نگه نمی‌داریم، هر بار از روی اشاره‌گر می‌شماریم
    def up(self):
        prev_line = self.line_node.prev
        if prev_line is self._lines_head():
            return False                        # اولین خط است
        col = self.column()                     # ستون را قبل از جابه‌جایی بگیر
        self.line_node = prev_line
        # اگر خط بالا کوتاه‌تر بود، تا آخر خط می‌رود
        self.prev_char = self._node_at_column(prev_line.chars, col)
        return True

    def down(self):
        next_line = self.line_node.next
        if next_line is self._lines_head():
            return False                        # آخرین خط است
        col = self.column()
        self.line_node = next_line
        self.prev_char = self._node_at_column(next_line.chars, col)
        return True

    # ---------- پرش ----------
    def home(self):                             # O(1)
        self.prev_char = self.line_node.chars.head

    def end(self):                              # O(1)
        self.prev_char = self.line_node.chars.head.prev

    def goto(self, line_index, col):            # O(L + c)
        # خط نامعتبر: خطا؛ ستون بزرگ‌تر از طول خط: آخر خط
        if line_index < 0 or col < 0:
            raise IndexError("line and column must not be negative")
        node = self._lines_head().next
        for _ in range(line_index):
            node = node.next
            if node is self._lines_head():
                raise IndexError("line index out of range")
        if node is self._lines_head():          # سند بدون خط
            raise IndexError("line index out of range")
        self.line_node = node
        self.prev_char = self._node_at_column(node.chars, col)

       # ---------- واسط برای اعضای دیگر ----------
    def get_position(self):                     # O(1) - نفر ۲ برای Undo
        return self.line_node, self.prev_char

    def set_position(self, line_node, prev_char):   # O(1) - نفر ۴ و ۵
        self.line_node = line_node
        self.prev_char = prev_char

    def line_index(self):                       # O(L)
        index = 0
        node = self._lines_head().next
        while node is not self.line_node:
            node = node.next
            index += 1
        return index

    def column(self):                           # O(c)
        # از prev_char به عقب می‌رویم تا به نگهبان برسیم
        chars = self.line_node.chars
        col = 0
        node = self.prev_char
        while node is not chars.head:
            node = node.prev
            col += 1
        return col

    def get_line_col(self):                     # (خط، ستون) از صفر
        return self.line_index(), self.column()

    def at_line_start(self):
        return self.prev_char is self.line_node.chars.head

    def at_line_end(self):
        return self.prev_char.next is self.line_node.chars.head

    def at_document_start(self):
        return self.line_node.prev is self._lines_head() and self.at_line_start()

    def at_document_end(self):
        return self.line_node.next is self._lines_head() and self.at_line_end()

    def char_before(self):                      # None اگر اول خط باشد
        return None if self.at_line_start() else self.prev_char.char

    def char_after(self):                       # None اگر آخر خط باشد
        return None if self.at_line_end() else self.prev_char.next.char