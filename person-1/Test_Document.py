from Document import Document
from LineNode import Line_Node

doc = Document()

assert doc.line_count() == 1
assert doc.get_text() == ""

doc.insert_char(0, 0, "H")
doc.insert_char(0, 1, "i")

assert doc.get_text() == "Hi"

world = Line_Node()
for i, ch in enumerate("World"):
    world.chars.insert_at(i, ch)
doc.insert_line_after(0, world)

assert doc.line_count() == 2
assert doc.get_text() == "Hi\nWorld"

doc.delete_char(0, 1)

assert doc.get_text() == "H\nWorld"

doc.delete_line(1)

assert doc.line_count() == 1
assert doc.get_text() == "H"