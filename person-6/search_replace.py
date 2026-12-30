"""
search_replace.py -- جست‌وجو و جایگزینی در ویرایشگر قلم (نفر ششم)

کارهای این فایل:
    find_next(doc, pattern, line, col)    اولین رخداد از (line, col) به بعد
    find_all(doc, pattern)                فهرست همه‌ی رخدادها
    count_occurrences(doc, pattern)       تعداد رخدادها
    format_match(doc, position, length)   نمایش موقعیت رخداد با علامت ^^^
    ReplaceAllCommand                     جایگزینی همه، با Redo و Undo
    replace_all(doc, pattern, new)        جایگزینی همه بدون Undo

نمونه‌ی استفاده:
    position = find_next(doc, "list", line, col)     # (خط، ستون) یا None
    cmd = ReplaceAllCommand(doc, "list", "List")
    cmd.Redo()              # جایگزینی را انجام می‌دهد و تعداد را برمی‌گرداند
    print(cmd.summary())    # 4 replacements
    cmd.Undo()              # سند را به حالت قبل برمی‌گرداند

قراردادها:
    - doc.lines لیست پیوندی حلقوی خطوط است و هر خط در .chars یک لیست پیوندی
      حلقوی از نویسه‌هاست. هر لیست یک گره‌ی نگهبان به اسم head دارد.
    - خط و ستون از صفر شروع می‌شوند.
    - جست‌وجو داخل یک خط انجام می‌شود و به حروف بزرگ و کوچک حساس است.
    - رخدادها هم‌پوشانی ندارند ("aa" در "aaa" فقط یک بار می‌آید).
    - عبارت جست‌وجوی خالی یا دارای خط جدید SearchError می‌دهد.
    - Undo فقط وقتی درست کار می‌کند که سند دقیقاً در حالت بعد از Redo باشد
      (پشته‌ی Undo نفر دوم همین را تضمین می‌کند).

چیزهایی که از بقیه‌ی گروه لازم داریم:
    نفر اول: doc.lines، line.chars، head، next، char، len()،
             insert_before(target, char) و remove_node(node)
    نفر دوم: کلاس Command (متدهای Undo و Redo) و LinkedStack (Push، Pop، IsEmpty، Clear)

نمادهای پیچیدگی (کنار هر تابع آمده):
    N = کل نویسه‌های سند       L = تعداد خطوط           p = طول بلندترین خط
    m = طول عبارت جست‌وجو      k = طول عبارت جایگزین     R = تعداد رخدادها
    t = تعداد نویسه‌هایی که یک تابع کمکی حذف یا درج می‌کند
    چون رخدادها هم‌پوشانی ندارند R*m <= N.

نکته‌ی مهم درباره‌ی ضریب p:
    insert_before و remove_node نفر اول برای اطمینان از تعلق گره، کل لیست را می‌گردند
    (contains_node)، پس هرکدام O(p) هستند. به همین دلیل ضریب p در remove_chars،
    insert_text، Redo و Undo دیده می‌شود. اگر آن دو متد O(1) بودند، این ضریب نمی‌آمد.

ایده‌هایی که می‌شود اضافه کرد:
    - KMP: زمان جست‌وجو را به O(N + m) می‌رساند، با یک جدول کمکی به اندازه‌ی m
    - جست‌وجوی بدون حساسیت به حروف و برگشت به ابتدای سند (wrap-around)
    - Undo سریع‌تر با نگه‌داشتن خود گره‌ها (تعویض زیرلیست) به‌جای ستون
"""

from command import Command
from stack import LinkedStack


class SearchError(ValueError):
    """خطای ورودی جست‌وجو: عبارت خالی یا دارای خط جدید."""


def check_pattern(pattern):     # زمان: O(m)   حافظه: O(1)
    """عبارت جست‌وجو باید رشته‌ی غیرخالی و بدون خط جدید باشد."""
    if not isinstance(pattern, str) or pattern == "":
        raise SearchError("search text must not be empty")
    if "\n" in pattern:                                         # O(m)
        raise SearchError("search text must not contain a newline")


def go_forward(node, steps):    # زمان: O(steps)   حافظه: O(1)
    """به اندازه‌ی steps گره جلو می‌رود و گره‌ی رسیده را برمی‌گرداند."""
    for i in range(steps):
        node = node.next
    return node


def matches_at(chars, node, pattern):   # زمان: بهترین O(1)، بدترین O(m)   حافظه: O(1)
    """آیا عبارت دقیقاً از گره‌ی node شروع می‌شود؟"""
    for ch in pattern:                                  # حداکثر m بار
        if node is chars.head or node.char != ch:
            return False
        node = node.next
    return True


def scan_line(chars, pattern, node, col):   # زمان: بدترین O(p*m)، معمولاً نزدیک O(p)   حافظه: O(1)
    """
    از گره‌ی node (که ستونش col است) تا آخر خط دنبال عبارت می‌گردد.
    اگر پیدا شد (ستون شروع، گره‌ی شروع) را برمی‌گرداند، وگرنه None.
    """
    while node is not chars.head:                       # حداکثر p بار
        if matches_at(chars, node, pattern):            # هر بار حداکثر O(m)
            return col, node
        node = node.next
        col += 1
    return None


def find_next(doc, pattern, line=0, col=0):     # زمان: O(L + N*m)   حافظه: O(1)
    """
    اولین رخداد عبارت که از (line, col) یا بعد از آن شروع شود.
    خروجی: (خط، ستون) یا None اگر پیدا نشد.
    IndexError اگر خط یا ستون داخل سند نباشد (ستون بین 0 و طول خط).
    SearchError اگر عبارت خالی باشد یا خط جدید داشته باشد.
    """
    check_pattern(pattern)                              # O(m)
    lines = doc.lines
    if len(lines) == 0:
        return None
    if line < 0 or line >= len(lines):
        raise IndexError("line number out of range")

    line_node = go_forward(lines.head.next, line)       # O(line)
    chars = line_node.chars
    if col < 0 or col > len(chars):
        raise IndexError("column number out of range")

    # اول داخل همین خط، از ستون col به بعد
    found = scan_line(chars, pattern, go_forward(chars.head.next, col), col)    # O(col + p*m)
    # اگر پیدا نشد، خطوط بعدی را از ابتدا می‌گردیم
    while found is None:                                # حداکثر L بار
        line_node = line_node.next
        if line_node is lines.head:
            return None
        line += 1
        chars = line_node.chars
        found = scan_line(chars, pattern, chars.head.next, 0)       # O(p*m)
    return line, found[0]


def find_all(doc, pattern):     # زمان: O(L + N*m)   حافظه: O(R) برای فهرست نتیجه
    """فهرست (خط، ستون) همه‌ی رخدادها به ترتیب (بدون هم‌پوشانی)."""
    check_pattern(pattern)
    result = []
    line = 0
    line_node = doc.lines.head.next
    while line_node is not doc.lines.head:              # L بار
        chars = line_node.chars
        node = chars.head.next
        col = 0
        while True:
            found = scan_line(chars, pattern, node, col)
            if found is None:
                break
            col, node = found
            result.append((line, col))
            node = go_forward(node, len(pattern))       # O(m)؛ از روی رخداد می‌پریم (کلاً R*m <= N)
            col += len(pattern)
        line_node = line_node.next
        line += 1
    return result


def count_occurrences(doc, pattern):    # زمان: O(L + N*m)   حافظه: O(R)
    """تعداد رخدادهای عبارت در کل سند."""
    return len(find_all(doc, pattern))


def format_match(doc, position, length):    # زمان: O(L + p)   حافظه: O(p)
    """
    موقعیت رخداد را نمایش می‌دهد: متن خط با شماره‌ی خط (از ۱) و زیرش علامت ^^^
        2: hello world
                 ^^^^^
    position همان (خط، ستون) است و length طول عبارت.
    """
    line, col = position
    chars = go_forward(doc.lines.head.next, line).chars     # O(L)
    text = ""
    node = chars.head.next
    while node is not chars.head:                       # O(p)
        text += node.char
        node = node.next
    prefix = str(line + 1) + ": "
    return prefix + text + "\n" + " " * (len(prefix) + col) + "^" * length


def remove_chars(chars, node, count):   # زمان: O(count*p)   حافظه: O(1)
    """count نویسه از node به بعد را حذف می‌کند و گره‌ی بعد از آن‌ها را برمی‌گرداند."""
    for i in range(count):
        next_node = node.next           # اول گره‌ی بعدی را نگه می‌داریم
        chars.remove_node(node)         # O(p) در پیاده‌سازی نفر اول (بررسی تعلق)
        node = next_node
    return node


def insert_text(chars, node, text):     # زمان: O(len(text)*p)   حافظه: O(1)
    """نویسه‌های text را به ترتیب قبل از گره‌ی node درج می‌کند."""
    for ch in text:
        chars.insert_before(node, ch)   # O(p) در پیاده‌سازی نفر اول (بررسی تعلق)


class Record:
    """یک جایگزینی که انجام شده: لیست نویسه‌های آن خط و ستون (در متن جدید)."""

    def __init__(self, chars, col):     # زمان: O(1)   حافظه: O(1)
        self.chars = chars
        self.col = col


class ReplaceAllCommand(Command):
    """
    جایگزینی همه‌ی رخدادهای pattern با replacement (یک فرمان Undo/Redo).

    Redo کار را انجام می‌دهد (بار اول هم با Redo) و تعداد جایگزینی‌ها را برمی‌گرداند.
    Undo همه‌ی جایگزینی‌ها را برمی‌گرداند.

    برای Undo، هر جایگزینی را با Push روی یک LinkedStack (نفر دوم) می‌گذاریم.
    Undo با Pop از جدیدترین شروع می‌کند تا ستون‌های رکوردهای قبلی همان خط
    جابه‌جا نشوند. فقط از Push و Pop استفاده می‌کنیم و داخل پشته را نمی‌بینیم.
    """

    def __init__(self, doc, pattern, replacement):  # زمان: O(m + k)   حافظه: O(1)
        check_pattern(pattern)
        if not isinstance(replacement, str) or "\n" in replacement:
            raise SearchError("replacement must be a string without a newline")
        self.doc = doc
        self.pattern = pattern
        self.replacement = replacement
        self.count = 0                  # تعداد جایگزینی‌ها
        self.records = LinkedStack()    # پشته‌ی رکوردهای Undo
        self.applied = False

    @property
    def changed(self):      # زمان: O(1)   حافظه: O(1)
        """اگر False باشد چیزی عوض نشده و لازم نیست فرمان روی پشته‌ی Undo برود."""
        return self.count > 0

    def summary(self):      # زمان: O(1)   حافظه: O(1)
        """پیام تعداد جایگزینی‌ها برای نمایش به کاربر."""
        return str(self.count) + " replacements"

    def Redo(self):     # زمان: O(L + N*m + R*(m+k)*p)   حافظه: O(R) برای پشته‌ی رکوردها
        """جایگزینی را انجام می‌دهد و تعداد جایگزینی‌ها را برمی‌گرداند."""
        if self.applied:
            return self.count           # همین حالا انجام شده؛ کاری نمی‌کنیم
        self.count = 0
        self.records.Clear()            # O(1)
        line_node = self.doc.lines.head.next
        while line_node is not self.doc.lines.head:             # L بار
            chars = line_node.chars
            node = chars.head.next
            col = 0
            while node is not chars.head:                       # روی هر نویسه یک بار
                if matches_at(chars, node, self.pattern):                         # O(m)
                    node = remove_chars(chars, node, len(self.pattern))           # رخداد را حذف کن: O(m*p)
                    insert_text(chars, node, self.replacement)                    # متن جدید را درج کن: O(k*p)
                    self.records.Push(Record(chars, col))                         # ثبت برای Undo: O(1)
                    self.count += 1
                    col += len(self.replacement)
                else:
                    node = node.next
                    col += 1
            line_node = line_node.next
        self.applied = True
        return self.count

    def Undo(self):     # زمان: O(R*(m+k+1)*p)   حافظه: O(1) اضافه (پشته در پایان خالی می‌شود)
        """جایگزینی‌ها را از جدیدترین به قدیمی‌ترین برمی‌گرداند."""
        if not self.applied:
            raise RuntimeError("this command has not been run yet")
        while not self.records.IsEmpty():                       # R بار
            record = self.records.Pop()                         # جدیدترین رکورد: O(1)
            node = go_forward(record.chars.head.next, record.col)                   # رسیدن به ستون: O(p)
            node = remove_chars(record.chars, node, len(self.replacement))          # متن جدید را حذف کن: O(k*p)
            insert_text(record.chars, node, self.pattern)                           # عبارت اصلی را برگردان: O(m*p)
        self.applied = False


def replace_all(doc, pattern, replacement):     # زمان: مثل Redo   حافظه: O(R)
    """جایگزینی همه بدون Undo؛ تعداد جایگزینی‌ها را برمی‌گرداند."""
    return ReplaceAllCommand(doc, pattern, replacement).Redo()
