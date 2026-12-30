# تست آمار سند - نفر هفتم

from Document import Document
from LineNode import Line_Node
from document_stats import count_lines, count_words, count_chars, get_stats


def build_doc(lines):
    """ساخت سند برای تست"""
    doc = Document()
    for i, text in enumerate(lines):
        if i > 0:
            doc.insert_line_after(i - 1, Line_Node())
        for j, ch in enumerate(text):
            doc.insert_char(i, j, ch)
    return doc


def test_empty_document():
    doc = Document()
    assert count_lines(doc) == 1
    assert count_words(doc) == 0
    assert count_chars(doc) == 0


def test_one_line():
    doc = build_doc(["Hello world"])
    assert count_lines(doc) == 1
    assert count_words(doc) == 2
    assert count_chars(doc) == 11


def test_multiple_lines():
    doc = build_doc(["I love python", "", "this is a test"])
    assert count_lines(doc) == 3
    assert count_words(doc) == 7
    assert count_chars(doc) == 27


def test_persian_text():
    line1 = "سلام دنیا"
    line2 = "من دانشجو هستم"
    doc = build_doc([line1, line2])
    assert get_stats(doc) == (2, 5, len(line1) + len(line2))


def test_stats_change_after_edit():
    doc = build_doc(["ab"])
    assert get_stats(doc) == (1, 1, 2)

    doc.insert_char(0, 2, "c")
    assert get_stats(doc) == (1, 1, 3)

    doc.insert_line_after(0, Line_Node())
    doc.insert_char(1, 0, "x")
    assert get_stats(doc) == (2, 2, 4)


if __name__ == "__main__":
    test_empty_document()
    test_one_line()
    test_multiple_lines()
    test_persian_text()
    test_stats_change_after_edit()
    print("Test passed: document_stats")
