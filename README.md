# Ghalam text editor

A command-line text editor that stores text in doubly linked lists. Needs only Python 3.

## Run

Keep the folders `person-1` to `person-8` next to each other.

```
cd person-8
python main.py
```

## Commands

```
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
quit                exit (quit! discards unsaved changes)
```

After each command the lines around the cursor are shown. `>` marks the current line and `|` marks the cursor.

```
> insert hello world
>   1  hello world|
> cut 1 5
Cut: hello
>   1   world|
> undo
>   1  hello world|
```

## Notes

- Copy and cut work inside one line only, as the project brief says.
- Copy is also one undo step; undoing it restores the previous clipboard.
- Cursor moves are not part of the undo history.
- Opening a file starts a new undo history.
- Ctrl+D exits without saving.

## Structure

| Folder | Part |
|---|---|
| person-1 | Document and linked lists |
| person-2 | Stack and undo/redo |
| person-3 | Cursor |
| person-4 | Insert, delete, split and merge lines |
| person-5 | Selection and cut/copy/paste |
| person-6 | Search and replace |
| person-7 | Files and statistics |
| person-8 | Command line and integration |

## Integration tests

```
cd person-8
python -m unittest -v test_integration
```
