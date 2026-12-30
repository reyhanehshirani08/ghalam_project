from stack import LinkedStack
class UndoRedoManager:
    def __init__(self):#O(1): makes two stacks, one for undo and one for redo
        self._undo=LinkedStack()
        self._redo=LinkedStack()
    def Execute(self,action):#O(1): runs the new command, pushes it into _undo stack and clears _redo stack
        action.Redo()
        self._undo.Push(action)
        self._redo.Clear()
        return action
    def Undo(self):#O(1): does the undo action by popping from the _undo stack and pushing into the _redo stack
        if self._undo.IsEmpty():
            raise Exception("nothing to undo")
        action=self._undo.Pop()
        action.Undo()
        self._redo.Push(action)
        return action
    def Redo(self):#O(1): does the redo action by popping from the _redo stack and pushing into the _undo stack
        if self._redo.IsEmpty():
            raise Exception("nothing to redo")
        action=self._redo.Pop()
        action.Redo()
        self._undo.Push(action)
        return action
