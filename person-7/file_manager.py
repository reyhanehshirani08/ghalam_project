# مدیریت فایل - نفر هفتم
# باز کردن و ذخیره فایل متنی با UTF-8

from LineNode import Line_Node


def read_text_file(path):
    """
    کل محتوای فایل متنی رو میخونه.
    خروجی: (True, متن) یا (False, پیام خطا)
    پیچیدگی زمانی: O(C)
    """
    if path.strip() == "":
        return False, "File path is empty."

    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        return True, text
    except FileNotFoundError:
        return False, "File not found."
    except PermissionError:
        return False, "No permission to read this file."
    except UnicodeDecodeError:
        return False, "File is not valid UTF-8."
    except OSError:
        return False, "Could not read the file."


def write_text_file(path, text):
    """
    متن رو داخل فایل مینویسه.
    خروجی: (True, پیام) یا (False, پیام خطا)
    پیچیدگی زمانی: O(C)
    """
    if path.strip() == "":
        return False, "Save path is empty."

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return True, "File saved."
    except FileNotFoundError:
        return False, "Target folder does not exist."
    except PermissionError:
        return False, "No permission to write to this path."
    except OSError:
        return False, "Could not write the file."


def load_text_into_document(doc, text):
    """
    متن رو داخل سند میریزه و محتوای قبلی رو پاک میکنه.
    پیچیدگی زمانی: تقریباً O(n^2) به خاطر نحوه درج در لیست‌های نفر اول
    """
    doc.lines.clear()
    last_line = doc.lines.head

    for line_text in text.split("\n"):
        new_line = Line_Node()
        for ch in line_text:
            new_line.chars.insert_at(len(new_line.chars), ch)
        doc.lines.insert_after(last_line, new_line)
        last_line = new_line


def open_file(path, doc):
    """
    فایل رو میخونه و محتواش رو داخل سند میریزه.
    اگه خطا بخوره سند قبلی تغییر نمیکنه.
    خروجی: (ok, message)
    """
    ok, result = read_text_file(path)

    if not ok:
        return False, result

    load_text_into_document(doc, result)

    if result == "":
        return True, "File was empty; opened an empty document."

    return True, "File opened."


def save_file(path, doc):
    """
    محتوای سند رو داخل فایل ذخیره میکنه.
    پیچیدگی زمانی: O(n + C)
    """
    text = doc.get_text()
    return write_text_file(path, text)
