# display.py - نمایش متن اطراف مکان‌نما (نفر ۸)
#
# در تحلیل‌ها: L = تعداد خطوط، r = شعاع نمایش، p = طول بلندترین خط نمایش‌داده‌شده

RADIUS = 3          # چند خط بالا و پایین مکان‌نما نشان داده شود
CURSOR_MARK = "|"


def render(doc, cursor, radius=RADIUS):     # زمان: O(L + r*p)   حافظه: O(r*p)
    """
    خطوط اطراف مکان‌نما را با شماره‌ی خط (از ۱) برمی‌گرداند.
    خط فعلی با > و جای مکان‌نما با | مشخص می‌شود:
          1  سلام
        > 2  hel|lo
    اگر radius برابر None باشد کل سند نمایش داده می‌شود.
    """
    head = doc.lines.head
    line, col = cursor.get_line_col()       # O(L + p)

    # با اشاره‌گر prev حداکثر radius خط به بالا می‌رویم
    node = cursor.line_node
    number = line + 1
    while node.prev is not head and (radius is None or line + 1 - number < radius):
        node = node.prev
        number -= 1

    rows = []
    while node is not head and (radius is None or number <= line + 1 + radius):
        text = node.to_string()
        mark = " "
        if node is cursor.line_node:
            text = text[:col] + CURSOR_MARK + text[col:]
            mark = ">"
        rows.append(f"{mark} {number:>3}  {text}")
        node = node.next
        number += 1
    return "\n".join(rows)
