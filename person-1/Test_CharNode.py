from CharNode import Char_Node

node = Char_Node("A")

assert node.char == "A"
assert node.prev is None
assert node.next is None