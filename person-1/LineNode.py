from CharList import Char_list

class Line_Node:
    """
    Line Node

    وظیفه:
    نمایش یک خط از متن در سند.
    هر گره LineNode شامل یک لیست پیوندی از کاراکترها است
    و با استفاده از اشاره‌گرهای prev و next به خطوط مجاور متصل می‌شود.

    Attributes:
        chars: لیست پیوندی کاراکترهای این خط
        prev: اشاره‌گر به خط قبلی
        next: اشاره‌گر به خط بعدی

    Time Complexity:
        ایجاد گره: O(1)
        تبدیل محتوای خط به رشته: O(m)

    Space Complexity:
        ایجاد گره: O(1)
    """

    def __init__(self):
        # ایجاد لیست پیوندی کاراکترهای خط
        self.chars = Char_list()

        # اشاره‌گر به گره خط قبلی
        self.prev = None

        # اشاره‌گر به گره خط بعدی
        self.next = None

        # Time Complexity: O(1)
        # Space Complexity: O(1)

    def to_string(self):
        """
        تبدیل تمام کاراکترهای موجود در خط به یک رشته متنی.

        Returns:
            str: محتوای متنی خط

        Time Complexity: O(m)
        Space Complexity: O(m)

        m: تعداد کاراکترهای موجود در خط
        """

        return self.chars.to_string()
