from CharNode import Char_Node
from CharList import Char_list
from LineNode import Line_Node
from LineList import Line_List

class Document:
    """
    Document

    وظیفه:
    مدیریت کل محتوای یک سند متنی.
    این کلاس از LineList برای نگهداری خطوط و از Char_list
    برای مدیریت کاراکترهای هر خط استفاده می‌کند.

    هر سند باید حداقل شامل یک خط باشد.

    Attributes:
        lines: لیست پیوندی خطوط سند

    Time Complexity:
        وابسته به تعداد خطوط و تعداد کاراکترهای هر خط است.

    Space Complexity:
        O(n + C)

        n: تعداد خطوط
        C: تعداد کل کاراکترهای سند
    """

    def __init__(self):
        # ایجاد لیست پیوندی خطوط سند
        self.lines = Line_List()

        # هر سند باید حداقل یک خط خالی داشته باشد
        self.lines.insert_after(self.lines.head, Line_Node())

        # Time Complexity: O(1)
        # Space Complexity: O(1)

    def line_count(self):
        """
        برگرداندن تعداد خطوط موجود در سند.

        Returns:
            int: تعداد خطوط سند

        Time Complexity: O(1)
        Space Complexity: O(1)
        """

        return len(self.lines)

    def get_line(self, index):
        """
        دریافت گره خط در موقعیت مشخص‌شده.

        Args:
            index: شماره خط موردنظر (از صفر)

        Returns:
            LineNode: گره خط موردنظر

        Time Complexity: O(n)
        Space Complexity: O(1)
        """

        return self.lines.get_line(index)

    def insert_char(self, line_index, char_index, char):
        """
        درج یک کاراکتر در موقعیت مشخص‌شده از یک خط.

        Args:
            line_index: شماره خط موردنظر
            char_index: موقعیت درج کاراکتر در خط
            char: کاراکتری که باید درج شود

        Returns:
            Char_Node: گره کاراکتر درج‌شده

        Time Complexity: O(n + m)
        Space Complexity: O(1)
        """

        # دریافت خط موردنظر
        line = self.get_line(line_index)

        # درج کاراکتر در لیست کاراکترهای همان خط
        return line.chars.insert_at(char_index, char)

    def delete_char(self, line_index, char_index):
        """
        حذف یک کاراکتر از موقعیت مشخص‌شده در یک خط.

        Args:
            line_index: شماره خط موردنظر
            char_index: موقعیت کاراکتر موردنظر

        Returns:
            str: کاراکتر حذف‌شده

        Time Complexity: O(n + m)
        Space Complexity: O(1)
        """

        # دریافت خط موردنظر
        line = self.get_line(line_index)

        # حذف کاراکتر از لیست کاراکترهای خط
        return line.chars.delete_at(char_index)

    def insert_line_after(self, index, line_node):
        """
        درج یک خط جدید بعد از خط مشخص‌شده.

        Args:
            index: شماره خطی که خط جدید بعد از آن درج می‌شود
            line_node: گره خط جدید

        Returns:
            LineNode: گره خط درج‌شده

        Time Complexity: O(n)
        Space Complexity: O(1)
        """

        if index < 0 or index >= len(self.lines):
            raise IndexError("Index out of range")

        # دریافت خط هدف
        target = self.get_line(index)

        # درج خط جدید بعد از خط هدف
        return self.lines.insert_after(target, line_node)

    def delete_line(self, index):
        """
        حذف یک خط از سند.

        محدودیت:
        سند نباید بدون خط باقی بماند.

        Args:
            index: شماره خطی که باید حذف شود

        Returns:
            LineNode: گره خط حذف‌شده

        Time Complexity: O(n)
        Space Complexity: O(1)
        """

        if len(self.lines) <= 1:
            raise ValueError("Document must have at least one line")

        # دریافت خط موردنظر
        line = self.get_line(index)

        # حذف خط از لیست خطوط
        return self.lines.remove_node(line)

    def get_text(self):
        """
        تبدیل تمام خطوط سند به یک رشته متنی.
        خطوط با کاراکتر newline از هم جدا می‌شوند.

        Returns:
            str: متن کامل سند

        Time Complexity: O(n + C)
        Space Complexity: O(C + n)
        """

        return "\n".join(
            line.to_string() for line in self.lines
        )

    def char_count(self):
        """
        محاسبه تعداد کل کاراکترهای موجود در سند.

        توجه:
        کاراکترهای newline بین خطوط در این شمارش محاسبه نمی‌شوند.

        Returns:
            int: تعداد کل کاراکترهای خطوط

        Time Complexity: O(n)
        Space Complexity: O(1)
        """

        total = 0

        for line in self.lines:
            total += len(line.chars)

        return total

    def iter_lines(self):
        """
        فراهم کردن امکان پیمایش خطوط سند.

        Returns:
            iterator: پیمایشگر خطوط سند

        Time Complexity: O(1) برای ساخت iterator
        Space Complexity: O(1)
        """

        return iter(self.lines)

    def show(self):
        """
        نمایش تمام خطوط سند همراه با شماره خط.

        Time Complexity: O(n + C)
        Space Complexity: O(1)
        """

        for index, line in enumerate(self.lines):
            print(f"{index + 1}: {line.to_string()}")
