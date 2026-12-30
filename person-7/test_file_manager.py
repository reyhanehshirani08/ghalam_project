# تست مدیریت فایل - نفر هفتم

import os
from Document import Document
from LineNode import Line_Node
from file_manager import open_file, save_file
from document_stats import get_stats

TEST_FILE = "temp_test_file.txt"


def build_doc(lines):
    """ساخت سند برای تست"""
    doc = Document()
    for i, text in enumerate(lines):
        if i > 0:
            doc.insert_line_after(i - 1, Line_Node())
        for j, ch in enumerate(text):
            doc.insert_char(i, j, ch)
    return doc


def write_raw(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read_raw(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def remove_test_file():
    if os.path.exists(TEST_FILE):
        os.remove(TEST_FILE)


def test_save_empty_document():
    ok, message = save_file(TEST_FILE, Document())
    assert ok is True
    assert read_raw(TEST_FILE) == ""


def test_save_multiple_lines():
    doc = build_doc(["Hello", "سلام دنیا", "", "end"])
    ok, message = save_file(TEST_FILE, doc)
    assert ok is True
    assert read_raw(TEST_FILE) == "Hello\nسلام دنیا\n\nend"


def test_save_to_missing_folder():
    path = os.path.join("no_such_folder", "a.txt")
    ok, message = save_file(path, build_doc(["x"]))
    assert ok is False
    assert message != ""


def test_open_empty_file():
    write_raw(TEST_FILE, "")
    doc = build_doc(["old text"])
    ok, message = open_file(TEST_FILE, doc)
    assert ok is True
    assert doc.get_text() == ""
    assert doc.line_count() == 1


def test_open_one_line():
    write_raw(TEST_FILE, "Hello world")
    doc = Document()
    ok, message = open_file(TEST_FILE, doc)
    assert ok is True
    assert doc.line_count() == 1
    assert doc.get_text() == "Hello world"


def test_open_multiple_lines():
    write_raw(TEST_FILE, "line one\nخط دوم\nline three")
    doc = Document()
    ok, message = open_file(TEST_FILE, doc)
    assert ok is True
    assert doc.line_count() == 3
    assert doc.get_line(0).to_string() == "line one"
    assert doc.get_line(1).to_string() == "خط دوم"
    assert doc.get_line(2).to_string() == "line three"


def test_open_replaces_old_content():
    write_raw(TEST_FILE, "new content")
    doc = build_doc(["old line 1", "old line 2", "old line 3"])
    ok, message = open_file(TEST_FILE, doc)
    assert ok is True
    assert doc.line_count() == 1
    assert doc.get_text() == "new content"


def test_open_file_not_found():
    remove_test_file()
    doc = build_doc(["keep me"])
    ok, message = open_file(TEST_FILE, doc)
    assert ok is False
    assert message != ""
    assert doc.get_text() == "keep me"


def test_save_then_open_gives_same_text():
    texts = ["", "hello", "line one\nخط دوم\n\nline four"]
    for text in texts:
        write_raw(TEST_FILE, text)

        first = Document()
        ok, message = open_file(TEST_FILE, first)
        assert ok is True

        ok, message = save_file(TEST_FILE, first)
        assert ok is True

        second = Document()
        ok, message = open_file(TEST_FILE, second)
        assert ok is True

        assert second.get_text() == text


def test_stats_after_open():
    write_raw(TEST_FILE, "a b\nc\n\nd")
    doc = Document()
    ok, message = open_file(TEST_FILE, doc)
    assert ok is True
    assert get_stats(doc) == (4, 4, 5)


if __name__ == "__main__":
    test_save_empty_document()
    test_save_multiple_lines()
    test_save_to_missing_folder()
    test_open_empty_file()
    test_open_one_line()
    test_open_multiple_lines()
    test_open_replaces_old_content()
    test_open_file_not_found()
    test_save_then_open_gives_same_text()
    test_stats_after_open()
    remove_test_file()
    print("Test passed: file_manager")
