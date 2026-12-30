# test cases for stack.py: they check the functions, the exceptions on an empty stack, and the behavior on large inputs
#every operation is O(1) in time
from stack import LinkedStack
s=LinkedStack()
try:
    s.Peek()
except Exception as e:
    print(e)
try:
    s.Pop()
except Exception as e:
    print(e)
print(s.Push("a"))
print(s.Push(1))
print(s.Push(5))
print(s.Push("b"))
print(s.Size())
print(s.Peek())
print(s.Pop())
print(s.Pop())
print(s.Pop())
print(s.IsEmpty())
print(s.Clear())
print(s.Size())
try:
    s.Pop()
except Exception as e:
    print(e)
for i in range(10000):
    s.Push(i)
print(s.Size())
print(s.Pop())