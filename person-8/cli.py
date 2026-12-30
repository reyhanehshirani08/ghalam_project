# cli.py - رابط خط فرمان ویرایشگر و اتصال همه‌ی بخش‌ها (نفر ۸)
#
# run(line) یک دستور را اجرا می‌کند و پیام آن را برمی‌گرداند. خودش چیزی
# چاپ نمی‌کند، پس test_integration.py هم مستقیم از آن استفاده می‌کند.
#
# شماره‌ی خط و ستون برای کاربر از ۱ است و در کد بقیه‌ی اعضا از ۰.

import shlex
import sys
from pathlib import Path

# کد هر نفر در پوشه‌ی خودش است و ماژول‌ها همدیگر را با اسم ساده import می‌کنند
for _number in range(1, 8):
    sys.path.append(str(Path(__file__).resolve().parent.parent / f"person-{_number}"))

from clipboard import Clipboard, CopyCommand, CutCommand, PasteCommand
from cursor import Cursor
from display import render
from Document import Document
from document_stats import get_stats
from editor_operations import Backspace, Delete, InsertString, SplitLine
from file_manager import open_file, save_file
from search_replace import ReplaceAllCommand, find_next, format_match
from selection import selection_from_columns
from undo_redo import UndoRedoManager

HELP = """\
insert TEXT         insert text at the cursor
enter               split the line at the cursor
back [N]            delete N characters before the cursor
del [N]             delete N characters after the cursor
left right up down [N]    move the cursor
home / end          go to start / end of the line
goto LINE COL       go to a line and column (from 1)
copy A B / cut A B  copy / cut characters A to B of this line (from 1, B included)
paste               paste at the cursor
undo / redo         undo / redo the last operation
find TEXT           next match after the cursor
replace OLD NEW     replace all; put text with spaces or empty text in ""
open PATH           open a file (open! discards unsaved changes)
save [PATH]         save; an existing file is overwritten
stats               count lines, words and characters
show                show the whole document
help                show this help
quit                exit (quit! discards unsaved changes)"""


class UsageError(ValueError):
    """آرگومان‌های دستور درست نیست."""


def _numbers(rest, count):
    """دقیقاً count عدد مثبت از ادامه‌ی دستور می‌خواند."""
    parts = rest.split()
    if len(parts) != count:
        raise UsageError(f"This command needs {count} number(s). See: help")
    try:
        numbers = [int(part) for part in parts]
    except ValueError:
        raise UsageError("Expected a number.") from None
    if min(numbers) < 1:
        raise UsageError("The number must be 1 or more.")
    return numbers


class Editor:
    def __init__(self):
        self.clipboard = Clipboard()
        self.running = True
        self._load(Document(), None)
        self.commands = {
            "insert": self.insert,
            "enter": self.enter,
            "back": lambda rest: self.erase(Backspace, rest),
            "del": lambda rest: self.erase(Delete, rest),
            "left": lambda rest: self.move(self.cursor.left, rest),
            "right": lambda rest: self.move(self.cursor.right, rest),
            "up": lambda rest: self.move(self.cursor.up, rest),
            "down": lambda rest: self.move(self.cursor.down, rest),
            "home": lambda rest: self.cursor.home(),
            "end": lambda rest: self.cursor.end(),
            "goto": self.goto,
            "copy": self.copy,
            "cut": self.cut,
            "paste": self.paste,
            "undo": self.undo,
            "redo": self.redo,
            "find": self.find,
            "replace": self.replace,
            "open": self.open,
            "open!": lambda rest: self.open(rest, force=True),
            "save": self.save,
            "stats": self.stats,
            "show": lambda rest: render(self.doc, self.cursor, radius=None),
            "help": lambda rest: HELP,
            "quit": self.quit,
            "quit!": lambda rest: self.quit(rest, force=True),
        }

    def _load(self, doc, path):
        # سند تازه مکان‌نما و تاریخچه‌ی تازه می‌خواهد؛ قبلی‌ها به گره‌های سند قدیم وصل‌اند
        self.doc = doc
        self.path = path
        self.cursor = Cursor(doc)
        self.history = UndoRedoManager()
        self.saved_text = doc.get_text()

    def run(self, line):
        """یک خط دستور را اجرا می‌کند و پیام (یا None) برمی‌گرداند."""
        name, _, rest = line.lstrip().partition(" ")
        name = name.strip()
        if not name:
            return None
        if name not in self.commands:
            return f"Unknown command: {name}. See: help"
        try:
            # نویسه‌ی غیرقابل ذخیره همین‌جا رد شود، نه وسط نوشتن فایل
            line.encode("utf-8")
            return self.commands[name](rest)
        except UnicodeEncodeError:
            return "Input is not valid UTF-8."
        except UsageError as error:
            return str(error)
        except (ValueError, IndexError) as error:
            return f"Failed: {error}"

    def view(self):
        return render(self.doc, self.cursor)

    # ---------- ویرایش ----------
    def insert(self, rest):
        if not rest:
            raise UsageError("No text to insert.")
        self.history.Execute(InsertString(self.cursor, rest))

    def enter(self, rest):
        self.history.Execute(SplitLine(self.cursor))

    def erase(self, kind, rest):
        count = _numbers(rest or "1", 1)[0]
        for done in range(count):
            try:
                command = kind(self.cursor)
            except ValueError:
                return "Nothing to delete." if done == 0 else None
            self.history.Execute(command)

    # ---------- مکان‌نما ----------
    def move(self, step, rest):
        for _ in range(_numbers(rest or "1", 1)[0]):
            if not step():
                break

    def goto(self, rest):
        line, col = _numbers(rest, 2)
        if line > self.doc.line_count():
            raise UsageError(f"The document has {self.doc.line_count()} line(s).")
        self.cursor.goto(line - 1, col - 1)

    # ---------- کلیپبورد ----------
    def _select(self, rest):
        first, last = sorted(_numbers(rest, 2))
        size = len(self.cursor.line_node.chars)
        if last > size:
            raise UsageError(f"This line has {size} character(s).")
        return selection_from_columns(self.cursor.line_node, first - 1, last)

    def copy(self, rest):
        self.history.Execute(CopyCommand(self._select(rest), self.clipboard))
        return f"Copied: {self.clipboard.text()}"

    def cut(self, rest):
        self.history.Execute(CutCommand(self.cursor, self._select(rest), self.clipboard))
        return f"Cut: {self.clipboard.text()}"

    def paste(self, rest):
        if self.clipboard.is_empty():
            return "Clipboard is empty."
        self.history.Execute(PasteCommand(self.cursor, self.clipboard))

    # ---------- Undo و Redo ----------
    def _keep_cursor(self, action):
        """
        کاری را اجرا می‌کند که شاید ReplaceAll باشد. ReplaceAll مکان‌نما را
        نمی‌شناسد و شاید گره‌ی زیر آن را حذف کند، پس به همان خط و ستون برمی‌گردیم.
        بقیه‌ی فرمان‌ها خودشان مکان‌نما را درست می‌کنند.
        """
        line, col = self.cursor.get_line_col()
        command = action()
        if isinstance(command, ReplaceAllCommand):
            self.cursor.goto(line, col)
        return command

    def undo(self, rest):
        if self.history._undo.IsEmpty():
            return "Nothing to undo."
        self._keep_cursor(self.history.Undo)

    def redo(self, rest):
        if self.history._redo.IsEmpty():
            return "Nothing to redo."
        self._keep_cursor(self.history.Redo)

    # ---------- جست‌وجو ----------
    def find(self, rest):
        position = find_next(self.doc, rest, *self.cursor.get_line_col())
        if position is None:
            return "No match after the cursor."
        # مکان‌نما بعد از رخداد می‌رود تا find بعدی رخداد بعدی را پیدا کند
        self.cursor.goto(position[0], position[1] + len(rest))
        return format_match(self.doc, position, len(rest))

    def replace(self, rest):
        try:
            parts = shlex.split(rest)
        except ValueError:
            raise UsageError('Missing closing quote.') from None
        if len(parts) != 2:
            raise UsageError('Usage: replace OLD NEW or replace "a b" "c d"')
        command = ReplaceAllCommand(self.doc, *parts)
        if find_next(self.doc, parts[0]) is None:
            return "Not found: 0 replacements."       # چیزی وارد تاریخچه نشود
        self._keep_cursor(lambda: self.history.Execute(command))
        return command.summary()

    # ---------- فایل ----------
    def _unsaved(self):
        return self.doc.get_text() != self.saved_text

    def open(self, rest, force=False):
        path = rest.strip()
        if self._unsaved() and not force:
            return "Unsaved changes. Use save first, or: open! PATH"
        doc = Document()
        ok, message = open_file(path, doc)
        if ok:
            self._load(doc, path)
        return message

    def save(self, rest):
        path = rest.strip() or self.path
        if path is None:
            raise UsageError("Give a file path: save PATH")
        ok, message = save_file(path, self.doc)
        if ok:
            self.path = path
            self.saved_text = self.doc.get_text()
        return message

    def stats(self, rest):
        lines, words, chars = get_stats(self.doc)
        return f"Lines: {lines}  Words: {words}  Characters: {chars}"

    def quit(self, rest, force=False):
        if self._unsaved() and not force:
            return "Unsaved changes. Use save first, or: quit!"
        self.running = False


def main():
    # در ویندوز کدگذاری پیش‌فرض ورودی و خروجی شاید فارسی را پشتیبانی نکند
    sys.stdin.reconfigure(encoding="utf-8", errors="surrogateescape")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    editor = Editor()
    print("Ghalam text editor. Type help for commands.")
    while editor.running:
        try:
            line = input("> ")
        except KeyboardInterrupt:           # Ctrl+C فقط خط فعلی را لغو می‌کند
            print()
            continue
        except EOFError:                    # Ctrl+D یا پایان ورودی
            print()
            break
        message = editor.run(line)
        if message:
            print(message)
        if editor.running and line.split()[:1] not in (["show"], ["help"]):
            print(editor.view())
