from CharNode import Char_Node
class Char_list:
    """
    Circular Doubly Linked List of Characters

    وظیفه:
    مدیریت مجموعه‌ای از گره‌های کاراکتر با استفاده از
    لیست پیوندی دوطرفه و گره نگهبان (Sentinel).

    Attributes:
        head: گره نگهبان لیست
        size: تعداد کاراکترهای موجود در لیست

    Time Complexity:
        عملیات درج و حذف با داشتن گره هدف: O(n)
        پیمایش و جست‌وجو: O(n)

    Space Complexity:
        O(n) برای نگهداری n کاراکتر
    """

    def __init__(self):
        # ساخت گره نگهبان
        self.head = Char_Node()

        # اتصال گره نگهبان به خودش
        self.head.prev = self.head
        self.head.next = self.head

        # تعداد گره‌های واقعی لیست
        self.size = 0

        # Time: O(1)
        # Space: O(1)

    def __len__(self):
        """برگرداندن تعداد کاراکترهای لیست."""
        # Time: O(1)
        # Space: O(1)
        return self.size

    def is_empty(self):
        """بررسی خالی بودن لیست."""
        # Time: O(1)
        # Space: O(1)
        return self.size == 0

    def __iter__(self):
        """پیمایش کاراکترهای لیست از ابتدا تا انتها."""
        current = self.head.next

        while current != self.head:
            following = current.next
            yield current.char
            current = following

        # Time: O(n)
        # Space: O(1)

    def nodes(self):
        """پیمایش گره‌های واقعی لیست و برگرداندن خود گره‌ها."""
        current = self.head.next

        while current != self.head:
            following = current.next
            yield current
            current = following

        # Time: O(n)
        # Space: O(1)

    def contains_node(self, node):
        """بررسی اینکه آیا یک گره متعلق به این لیست است یا خیر."""
        current = self.head.next

        while current != self.head:
            if current is node:
                return True

            current = current.next

        # Time: O(n)
        # Space: O(1)
        return False

    def node_at(self, index):
        """برگرداندن گره موجود در موقعیت مشخص‌شده."""

        if index < 0 or index >= self.size:
            raise IndexError("Index out of range")

        current = self.head.next

        for _ in range(index):
            current = current.next

        # Time: O(n)
        # Space: O(1)
        return current

    def insert_before(self, target, char):
        """درج یک کاراکتر جدید قبل از گره هدف."""

        if not isinstance(char, str) or len(char) != 1 or char == "\n":
            raise ValueError("char must be a single non-newline character")

        if not self.contains_node(target) and target is not self.head:
            raise ValueError("Target does not belong to this list")

        new_node = Char_Node(char)
        previous = target.prev

        # اتصال گره جدید به گره‌های اطراف
        new_node.prev = previous
        new_node.next = target

        previous.next = new_node
        target.prev = new_node

        self.size += 1

        # Time: O(n) به دلیل بررسی تعلق target
        # Space: O(1)
        return new_node

    def insert_at(self, index, char):
        """درج کاراکتر در موقعیت مشخص‌شده."""

        if not isinstance(char, str) or len(char) != 1 or char == "\n":
            raise ValueError("char must be a single non-newline character")

        if index < 0 or index > self.size:
            raise IndexError("Index out of range")

        target = self.node_at(index) if index < self.size else self.head

        # استفاده از درج قبل از گره هدف
        return self.insert_before(target, char)

        # Time: O(n)
        # Space: O(1)

    def remove_node(self, node):
        """حذف یک گره مشخص از لیست."""

        if node is self.head or not self.contains_node(node):
            raise ValueError("Node does not belong to this list")

        previous = node.prev
        following = node.next

        # اتصال گره قبلی به گره بعدی
        previous.next = following
        following.prev = previous

        # جدا کردن گره حذف‌شده از لیست
        node.next = None
        node.prev = None

        self.size -= 1

        # Time: O(n) به دلیل بررسی تعلق node
        # Space: O(1)
        return node.char

    def delete_at(self, index):
        """حذف کاراکتر موجود در موقعیت مشخص‌شده."""

        node = self.node_at(index)

        return self.remove_node(node)

        # Time: O(n)
        # Space: O(1)

    def clear(self):
        """حذف تمام گره‌ها و خالی کردن لیست."""

        current = self.head.next

        while current != self.head:
            following = current.next

            # جدا کردن گره از لیست
            current.prev = None
            current.next = None

            current = following

        # بازنشانی گره نگهبان
        self.head.next = self.head
        self.head.prev = self.head

        self.size = 0

        # Time: O(n)
        # Space: O(1)

    def detach_range(self, start, end):
        """
        جدا کردن یک بازه از گره‌ها از لیست اصلی.

        start: اولین گره بازه (شامل بازه)
        end: گره انتهایی (خارج از بازه)

        بازه به صورت [start, end) در نظر گرفته می‌شود.
        گره‌های جداشده به یک Char_list جدید منتقل می‌شوند.
        """

        if not self.contains_node(start):
            raise ValueError("Start does not belong to this list")

        if end is not self.head and not self.contains_node(end):
            raise ValueError("End does not belong to this list")

        if start is end:
            return Char_list()

        first = start
        last = end.prev
        before = start.prev

        count = 0
        current = first

        # شمارش گره‌های بازه و بررسی رسیدن به end
        while current is not end:
            if current is self.head:
                raise ValueError("Invalid range")

            count += 1
            current = current.next

        source = Char_list()

        # جدا کردن بازه از لیست اصلی
        before.next = end
        end.prev = before

        # اتصال بازه به لیست جدید
        source.head.next = first
        first.prev = source.head

        source.head.prev = last
        last.next = source.head

        # به‌روزرسانی اندازه دو لیست
        self.size -= count
        source.size = count

        # Time: O(n + k) با در نظر گرفتن جست‌وجوی گره‌ها
        # Space: O(1) فضای کمکی؛ k تعداد گره‌های منتقل‌شده است
        return source

    def splice_before(self, target, source):
        """
        انتقال تمام گره‌های source به لیست فعلی،
        قبل از گره target، بدون ساخت گره‌های جدید.
        """

        if source is self:
            raise ValueError("Cannot splice a list into itself")

        if not self.contains_node(target) and target is not self.head:
            raise ValueError("Target does not belong to this list")

        if source.is_empty():
            return

        first = source.head.next
        last = source.head.prev
        previous = target.prev

        # اتصال ابتدای لیست منبع به گره قبلی target
        previous.next = first
        first.prev = previous

        # اتصال انتهای لیست منبع به target
        last.next = target
        target.prev = last

        # به‌روزرسانی اندازه لیست مقصد
        self.size += source.size

        # خالی کردن لیست منبع
        source.head.next = source.head
        source.head.prev = source.head
        source.size = 0

        # Time: O(n) به دلیل بررسی تعلق target
        # Space: O(1)

    def to_string(self):
        """تبدیل کاراکترهای لیست به یک رشته متنی."""

        return "".join(self)

        # Time: O(n)
        # Space: O(n) برای ساخت رشته خروجی
