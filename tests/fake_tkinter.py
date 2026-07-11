"""
Дуже примітивна заглушка tkinter - лише щоб перевірити, що наш код
викликає існуючі методи/атрибути правильно, без реального вікна.
НЕ малює нічого насправді, просто мовчки "приймає" виклики.
"""

import sys
import types


class FakeWidget:
    def __init__(self, master=None, *a, **kw):
        self.master = master
        self._children = []
        if master is not None and hasattr(master, "_children"):
            master._children.append(self)

    def pack(self, *a, **kw): return self
    def pack_forget(self, *a, **kw): return self
    def destroy(self, *a, **kw): return self
    def config(self, *a, **kw): return self
    def winfo_children(self): return self._children
    def bind(self, *a, **kw): return self
    def after(self, ms, func=None, *a, **kw):
        if func:
            func()
    def resizable(self, *a, **kw): return self


class FakeCanvas(FakeWidget):
    def __init__(self, master=None, width=0, height=0, **kw):
        super().__init__(master)
        self.width = width
        self.height = height
        self._items = {}
        self._next_id = 1

    def create_polygon(self, *coords, **kw):
        item_id = self._next_id
        self._next_id += 1
        self._items[item_id] = {"tags": kw.get("tags", ())}
        return item_id

    def create_text(self, *a, **kw):
        item_id = self._next_id
        self._next_id += 1
        return item_id

    def itemconfig(self, item_id, **kw):
        pass

    def gettags(self, item_id):
        return self._items.get(item_id, {}).get("tags", ())

    def find_closest(self, x, y):
        if not self._items:
            return ()
        return (next(iter(self._items)),)


class FakeVar:
    def __init__(self, value=None):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


fake_tk = types.ModuleType("tkinter")
fake_tk.Frame = FakeWidget
fake_tk.Label = FakeWidget
fake_tk.Button = FakeWidget
fake_tk.Radiobutton = FakeWidget
fake_tk.Checkbutton = FakeWidget
fake_tk.Toplevel = FakeWidget
fake_tk.Canvas = FakeCanvas
fake_tk.StringVar = FakeVar
fake_tk.BooleanVar = FakeVar
fake_tk.Tk = FakeWidget

fake_messagebox = types.ModuleType("tkinter.messagebox")
fake_messagebox.showwarning = lambda *a, **kw: None
fake_tk.messagebox = fake_messagebox

sys.modules["tkinter"] = fake_tk
sys.modules["tkinter.messagebox"] = fake_messagebox
