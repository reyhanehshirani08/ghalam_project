from LineNode import Line_Node

line = Line_Node()

assert line.to_string() == ""

line.chars.insert_at(0, "H")
line.chars.insert_at(1, "i")

assert line.to_string() == "Hi"