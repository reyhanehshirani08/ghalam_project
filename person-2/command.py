class Command: #base class: every command must provide Undo and Redo
    def Undo(self):#O(1)
        raise NotImplementedError #must be implemented by every subclass; raises NotImplementedError otherwise
    def Redo(self):#O(1)
        raise NotImplementedError #must be implemented by every subclass; raises NotImplementedError otherwise
class AddLetter(Command):# appends a string to a text; Undo is the exact inverse of Redo
    def __init__(self,text,letter):#O(1) : stores the text object and the string to add
        self._text=text
        self._letter=letter
    def Redo(self):#O(n): appends the letter(s) to the end of the text
        self._text._value +=self._letter
    def Undo(self):#O(len(self._letter)*n):removes the len(self._letter) letters added by Redo, one at a time, from the end of the text
        for i in range(len(self._letter)):
            self._text._value=self._text._value[:-1]
class FakeText:# a minimal text object used only for testing
    def __init__(self):#O(1):creates a text
        self._value=""
    def Value(self):#O(1): returns that text
        return self._value
