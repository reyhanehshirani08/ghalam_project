from LineList import Line_List
from LineNode import Line_Node

lines = Line_List()

line1 = Line_Node()
line2 = Line_Node()
line3 = Line_Node()

lines.insert_after(lines.head, line1)
lines.insert_after(line1, line2)
lines.insert_after(line2, line3)

assert len(lines) == 3
assert lines.get_line(0) is line1
assert lines.get_line(1) is line2
assert lines.get_line(2) is line3

lines.remove_node(line2)

assert len(lines) == 2
assert lines.get_line(1) is line3