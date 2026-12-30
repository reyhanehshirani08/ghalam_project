"""نفر ۵ — انتخاب داخل یک خط.

سند نفر ۱: هر خط یک Char_list حلقوی با نگهبان است.
مکان‌نمای نفر ۳: prev_char گره‌ی قبل از مکان‌نماست (نگهبان = اول خط).
بازه نیمه‌باز است: [start, end). end می‌تواند نگهبان باشد (انتهای خط).
شماره ستون از صفر است، مثل cursor.column.
"""

from CharList import Char_list


class Selection:
    """انتخاب روی یک Line_Node. گره‌ها مال همان line.chars هستند."""

    def __init__(self, line_node, start, end):
        chars = line_node.chars
        if not isinstance(chars, Char_list):
            raise TypeError("line has no Char_list")
        if start is not end:
            if not chars.contains_node(start):
                raise ValueError("start is not on this line")
            if end is not chars.head and not chars.contains_node(end):
                raise ValueError("end is not on this line")
            node = start
            seen = False
            while node is not chars.head:
                if node is end:
                    seen = True
                    break
                node = node.next
            if not seen and end is not chars.head:
                raise ValueError("end is before start")
            if not seen and end is chars.head:
                pass
            elif not seen:
                raise ValueError("end is before start")
        self.line_node = line_node
        self.start = start
        self.end = end

    def is_empty(self):
        return self.start is self.end

    def __len__(self):
        count = 0
        node = self.start
        while node is not self.end:
            count += 1
            node = node.next
            if node is self.line_node.chars.head and node is not self.end:
                break
        return count


def node_at_column(chars, column):
    """گرهٔ نویسهٔ ستون column. اگر column == طول خط، نگهبان برمی‌گردد."""
    if column < 0:
        raise IndexError("column must not be negative")
    if column > len(chars):
        raise IndexError("column out of range")
    if column == len(chars):
        return chars.head
    return chars.node_at(column)


def selection_from_columns(line_node, col1, col2):
    """بازهٔ نیمه‌باز بین دو ستون. اگر col1 > col2 جابه‌جا می‌شوند."""
    if col1 > col2:
        col1, col2 = col2, col1
    chars = line_node.chars
    return Selection(
        line_node,
        node_at_column(chars, col1),
        node_at_column(chars, col2),
    )
