# test case for undo_redo.py which contains testing the exceptions ,functions ,and inputs in big scale
from undo_redo import UndoRedoManager
import command
e=UndoRedoManager()
p=command.FakeText()
try:
    print(e.Undo()._text.Value())
except:
    print("nothing to undo")
try:
    print(e.Redo()._text.Value())
except:
    print("nothing to redo")
print(e.Execute(command.AddLetter(p,'a'))._text.Value())
print(e.Execute(command.AddLetter(p,'b'))._text.Value())
print(e.Undo()._text.Value())
print(e.Redo()._text.Value())
print(e.Undo()._text.Value())
print(e.Execute(command.AddLetter(p,'c'))._text.Value())
try:
    print(e.Redo()._text.Value())
except:
    print("nothing to redo")
print(e.Undo()._text.Value())
print(e.Undo()._text.Value())
try:
    print(e.Undo()._text.Value())
except:
    print("nothing to undo")
# for i in range(1000):
#     e.Execute(command.AddLetter(p,str(i)+','))
# print(e.Undo()._text.Value())
# print(e.Undo()._text.Value())
