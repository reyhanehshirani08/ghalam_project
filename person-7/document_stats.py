# آمار سند - نفر هفتم

def count_lines(doc):
    """
    تعداد خطوط سند رو برمیگردونه.
    سند خالی هم حداقل یه خط داره.
    پیچیدگی زمانی: O(1)
    """
    return doc.line_count()


def count_words(doc):
    """
    تعداد کلمات سند رو برمیگردونه.
    پیچیدگی زمانی: O(n + C)
    """
    text = doc.get_text()
    words = text.split()
    return len(words)


def count_chars(doc):
    """
    تعداد کاراکترهای سند رو برمیگردونه.
    فاصله‌ها شمرده میشن ولی newline حساب نمیشه.
    پیچیدگی زمانی: O(n)
    """
    return doc.char_count()


def get_stats(doc):
    """
    آمار کامل سند رو به صورت (خطوط, کلمات, کاراکترها) برمیگردونه.
    پیچیدگی زمانی: O(n + C)
    """
    lines = count_lines(doc)
    words = count_words(doc)
    chars = count_chars(doc)
    return lines, words, chars
