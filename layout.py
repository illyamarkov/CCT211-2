import tkinter as tk
from colours import BG, PANEL

GAP = 6
OUTER = 15
WIDTH = 1000
HEIGHT = 760

# honestly, this was a mostly unnecessary thing
# it was supposed to accommodate different screen sizes and resizing
# it acts by essentially doing recursive cuts on some screen sized box and using those cuts to ground elements on the UI
# because the width and height a fixed, this doesn't really need to exist
# it is left so things don't break, but it was mostly an exploration

# used to create the layout on the game screen
class Box():
    def __init__(self, parent, x, y, w, h, bg=None):
        # inherits parent bg
        if bg == None:
            bg = parent.cget("bg")
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.frame = tk.Frame(parent, bg=bg)
        self.frame.place(x=x, y=y, width=w, height=h)

    # fixed slice relative to call

    def top(self, size, gap=GAP):
        piece = Box(self.frame, 0, 0, self.w, size)
        rest = Box(self.frame, 0, size + gap, self.w, self.h - size - gap)
        return piece, rest

    def bottom(self, size, gap=GAP):
        piece = Box(self.frame, 0, self.h - size, self.w, size)
        rest = Box(self.frame, 0, 0, self.w, self.h - size - gap)
        return piece, rest

    def left(self, size, gap=GAP):
        piece = Box(self.frame, 0, 0, size, self.h)
        rest = Box(self.frame, size + gap, 0, self.w - size - gap, self.h)
        return piece, rest

    def right(self, size, gap=GAP):
        piece = Box(self.frame, self.w - size, 0, size, self.h)
        rest = Box(self.frame, 0, 0, self.w - size - gap, self.h)
        return piece, rest

    # split width by ratio
    def row(self, ratios, gap=GAP):
        return self.split(True, ratios, gap)

    # split height by ratio
    def column(self, ratios, gap=GAP):
        return self.split(False, ratios, gap)

    def split(self, horizontal, ratios, gap):
        total = sum(ratios)
        count = len(ratios)
        # remove gaps before splitting
        usable = (self.w if horizontal else self.h) - gap * (count - 1)
        sizes = []
        used = 0
        for i in range(count):
            # leftover case
            if i == count - 1:
                size = usable - used
            else:
                size = usable * ratios[i] // total
                used += size
            sizes.append(size)

        boxes = []
        offset = 0
        for i in range(count):
            if horizontal:
                piece = Box(self.frame, offset, 0, sizes[i], self.h)
            else:
                piece = Box(self.frame, 0, offset, self.w, sizes[i])
            boxes.append(piece)
            # adds gap offsets
            offset += sizes[i] + gap
        return boxes

    def pad(self, amount=GAP):
        # resolves weird bug with border misalignment
        border = int(self.frame.cget("bd"))
        width = self.w - amount * 2 - border * 2
        height = self.h - amount * 2 - border * 2
        return Box(self.frame, amount, amount, width, height)

    def middle(self, size):
        return Box(self.frame, 0, (self.h - size) // 2, self.w, size)

    def panel(self, bg=PANEL, border=2):
        self.frame.config(bg=bg, bd=border, relief=tk.RAISED)
        return self

# screen area helper
def screen_box(parent):
    return Box(parent, OUTER, OUTER, WIDTH - OUTER * 2, HEIGHT - OUTER * 2)
