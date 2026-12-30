class Node:
    def __init__(self,action):  #O(1)
        self._action=action
        self._next=None
# stack with linked list
class LinkedStack:
    def __init__(self):     #O(1)
        self._head=None
        self._size=0
    def Size(self):     #O(1):size will increase/decrease with each push/pop so no need to traverse
        return self._size
    def Peek(self):     #O(1):return the top element(head in linked list)
        if self.IsEmpty():# if the stack is empty then an error will be raised
            raise Exception("you haven't written anything")
        return self._head._action
    def IsEmpty(self):     #O(1):if size==0 returns True otherwise it returns False
        return self._size==0
    def Push(self,action):   #O(1): the element will be added at the beginning of the linked list
        newNode=Node(action)
        newNode._next=self._head
        self._head=newNode
        self._size+=1
        return action
    def Pop(self):    #O(1) : the element will be removed at the beginning of the linked list
        if self.IsEmpty(): # if the stack is empty then an error will be raised
            raise Exception("you haven't written anything")
        popAction=self._head._action
        self._head=self._head._next
        self._size-=1
        return popAction
    def Clear(self):      #O(1):head and size will reset and other element will be abandoned
        self._head=None
        self._size=0
