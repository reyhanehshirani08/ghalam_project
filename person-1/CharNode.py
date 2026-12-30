class Char_Node:
    """
    کلاس گره کاراکتر (Character Node)

    وظیفه:
    ذخیره یک کاراکتر از متن و نگهداری آدرس گره قبلی و بعدی.
    این کلاس یکی از اجزای اصلی لیست پیوندی دوطرفه کاراکترها است.

    Attributes:
        char: کاراکتر ذخیره‌شده در گره
        prev: اشاره‌گر به گره قبلی
        next: اشاره‌گر به گره بعدی

    Time Complexity:
        O(1) برای ساخت و مقداردهی اولیه گره

    Space Complexity:
        O(1) برای هر گره
    """

    def __init__(self, char = None):
        self.char = char  # ذخیره کاراکتر در گره
        self.prev = None  # اشاره‌گر به گره قبلی
        self.next = None  # اشاره‌گر به گره بعدی

        # Time Complexity: O(1)
        # Space Complexity: O(1)


