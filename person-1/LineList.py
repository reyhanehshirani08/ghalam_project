from LineNode import Line_Node

class Line_List:
    """
    LineList

    وظیفه:
    مدیریت مجموعه خطوط یک سند با استفاده از
    لیست پیوندی دوطرفه حلقوی و گره نگهبان.

    Attributes:
        head: گره نگهبان لیست خطوط
        size: تعداد خطوط واقعی موجود در لیست

    Time Complexity:
        درج و حذف با احتساب بررسی تعلق گره: O(n)
        جست‌وجو و پیمایش: O(n)

    Space Complexity:
        O(n) برای نگهداری n خط
    """

    def __init__(self):
        # ایجاد گره نگهبان از نوع LineNode
        self.head = Line_Node()

        # اتصال گره نگهبان به خودش
        self.head.prev = self.head
        self.head.next = self.head

        # تعداد خطوط واقعی سند
        self.size = 0

        # Time Complexity: O(1)
        # Space Complexity: O(1)

    def __len__(self):
        """برگرداندن تعداد خطوط موجود در لیست."""

        # Time Complexity: O(1)
        # Space Complexity: O(1)
        return self.size

    def is_empty(self):
        """بررسی خالی بودن لیست خطوط."""

        # Time Complexity: O(1)
        # Space Complexity: O(1)
        return self.size == 0

    def __iter__(self):
        """پیمایش خطوط از ابتدا تا انتهای لیست."""

        current = self.head.next

        while current != self.head:
            following = current.next
            yield current
            current = following

        # Time Complexity: O(n)
        # Space Complexity: O(1)

    def _contains_node(self, node):
        """بررسی تعلق یک گره خط به این لیست."""

        current = self.head.next

        while current != self.head:
            if current is node:
                return True

            current = current.next

        # Time Complexity: O(n)
        # Space Complexity: O(1)
        return False

    def get_line(self, index):
        """
        دریافت گره خط در موقعیت مشخص‌شده.

        Args:
            index: شماره خط موردنظر (از صفر)

        Returns:
            LineNode: گره خط موردنظر
        """

        if index < 0 or index >= self.size:
            raise IndexError("Index out of range")

        current = self.head.next

        for _ in range(index):
            current = current.next

        # Time Complexity: O(n)
        # Space Complexity: O(1)
        return current

    def insert_after(self, target, line_node):
        """
        درج یک گره خط جدید بعد از گره هدف.

        Args:
            target: گره‌ای که خط جدید بعد از آن قرار می‌گیرد
            line_node: گره خطی که باید درج شود

        Returns:
            LineNode: گره درج‌شده
        """

        if not self._contains_node(target) and target is not self.head:
            raise ValueError("Target does not belong to this list")

        if line_node is self.head or line_node.prev is not None or line_node.next is not None:
            raise ValueError("Node is already connected")

        following = target.next

        # اتصال گره جدید به گره‌های مجاور
        line_node.prev = target
        line_node.next = following

        target.next = line_node
        following.prev = line_node

        # افزایش تعداد خطوط
        self.size += 1

        # Time Complexity: O(n)
        # Space Complexity: O(1)
        return line_node

    def insert_before(self, target, line_node):
        """
        درج یک گره خط جدید قبل از گره هدف.

        Args:
            target: گره‌ای که خط جدید قبل از آن قرار می‌گیرد
            line_node: گره خطی که باید درج شود

        Returns:
            LineNode: گره درج‌شده
        """

        if not self._contains_node(target) and target is not self.head:
            raise ValueError("Target does not belong to this list")

        if line_node is self.head or line_node.prev is not None or line_node.next is not None:
            raise ValueError("Node is already connected")

        previous = target.prev

        # اتصال گره جدید به گره‌های مجاور
        line_node.prev = previous
        line_node.next = target

        previous.next = line_node
        target.prev = line_node

        # افزایش تعداد خطوط
        self.size += 1

        # Time Complexity: O(n)
        # Space Complexity: O(1)
        return line_node

    def remove_node(self, node):
        """
        حذف یک گره خط مشخص از لیست.

        Args:
            node: گره خطی که باید حذف شود

        Returns:
            LineNode: گره حذف‌شده
        """

        if node is self.head or not self._contains_node(node):
            raise ValueError("Invalid node")

        previous = node.prev
        following = node.next

        # اتصال گره قبلی به گره بعدی
        previous.next = following
        following.prev = previous

        # جدا کردن گره حذف‌شده از لیست
        node.prev = None
        node.next = None

        # کاهش تعداد خطوط
        self.size -= 1

        # Time Complexity: O(n)
        # Space Complexity: O(1)
        return node

    def clear(self):
        """حذف تمام گره‌های خط و خالی کردن لیست."""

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

        # Time Complexity: O(n)
        # Space Complexity: O(1)

    def to_list(self):
        """
        تبدیل خطوط سند به یک لیست پایتونی از رشته‌ها.

        Returns:
            list: محتوای متنی تمام خطوط
        """

        result = []

        current = self.head.next

        while current != self.head:
            result.append(current.to_string())
            current = current.next

        # Time Complexity: O(n + C)
        # Space Complexity: O(n + C)

        return result
