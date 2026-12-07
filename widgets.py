""" Author: Sissi Lin / Date: 2026-12-04

    Under the macOS Aqua theme, tk.Button can ignore the bg option, 
    causing light text to blend into the white button background. 
    GameButton subclasses tk.Label and binds mouse events to keep 
    the game's 256-colour palette consistent across macOS and Windows.
"""


import tkinter as tk

class GameButton(tk.Label):
    def __init__(self, parent=None, **configs):
        self._command = configs.pop("command", None)
        self._active_bg = configs.pop("activebackground", configs.get("bg", ""))
        self._active_fg = configs.pop("activeforeground", configs.get("fg", ""))

        self._bg = configs.get("bg", "")
        self._fg = configs.get("fg", "")
        self._relief = configs.get("relief", tk.RAISED)
        self._state = configs.get("state", tk.NORMAL)

        configs.setdefault("cursor", "hand2")
        configs.setdefault("relief", self._relief)
        tk.Label.__init__(self, parent, **configs)

        self._bg = self.cget("bg")
        self._fg = self.cget("fg")
        self._active_bg = self._active_bg or self._bg
        self._active_fg = self._active_fg or self._fg

        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)

    def on_enter(self, event: tk.Event) -> None:
        if self._state != tk.DISABLED:
            tk.Label.config(self, bg=self._active_bg, fg=self._active_fg)

    def on_leave(self, event: tk.Event) -> None:
        tk.Label.config(self, bg=self._bg, fg=self._fg, relief=self._relief)

    def on_press(self, event: tk.Event) -> None:
        if self._state == tk.DISABLED:
            return

        tk.Label.config(
            self, bg=self._active_bg, fg=self._active_fg, relief=tk.SUNKEN
        )

    def on_release(self, event: tk.Event) -> None:
        if self._state == tk.DISABLED:
            return

        tk.Label.config(self, bg=self._bg, fg=self._fg, relief=self._relief)
        if (
            0 <= event.x <= self.winfo_width()
            and 0 <= event.y <= self.winfo_height()
            and self._command is not None
        ):
            self._command()

    def configure(self, cnf=None, **configs):
        if isinstance(cnf, dict):
            configs = {**cnf, **configs}
            cnf = None
        if not configs:
            return tk.Label.configure(self, cnf)

        self._command = configs.pop("command", self._command)
        self._active_bg = configs.pop("activebackground", self._active_bg)
        self._active_fg = configs.pop("activeforeground", self._active_fg)

        self._bg = configs.get("bg", self._bg)
        self._fg = configs.get("fg", self._fg)
        self._relief = configs.get("relief", self._relief)
        self._state = configs.get("state", self._state)

        if "state" in configs:
            if self._state == tk.DISABLED:
                configs["cursor"] = ""
            elif self._state == tk.NORMAL:
                configs["cursor"] = "hand2"

        if configs:
            return tk.Label.configure(self, cnf, **configs)

    config = configure

class IconButton(tk.Frame):
    #Use separate labels to avoid a macOS Tk 8.6 compound redraw bug.

    def __init__(
        self, parent, text, image, command, bg, fg, activebackground,
        activeforeground, font, relief=tk.RAISED, bd=2
    ):
        tk.Frame.__init__(
            self, parent, bg=bg, relief=relief, bd=bd, cursor="hand2"
        )
        self._command = command
        self._photo = image
        self._bg = bg
        self._fg = fg
        self._active_bg = activebackground
        self._active_fg = activeforeground
        self._relief = relief

        self.image_label = tk.Label(
            self, image=image, bg=bg, anchor="s", cursor="hand2"
        )
        self.image_label.pack(fill=tk.BOTH, expand=True)

        self.text_label = tk.Label(
            self, text=text, bg=bg, fg=fg, font=font,
            anchor="n", cursor="hand2"
        )
        self.text_label.pack(fill=tk.BOTH, expand=True)

        for widget in (self, self.image_label, self.text_label):
            widget.bind("<Enter>", self.on_enter)
            widget.bind("<Leave>", self.on_leave)
            widget.bind("<Button-1>", self.on_press)
            widget.bind("<ButtonRelease-1>", self.on_release)

    def _set_style(self, bg, fg, relief):
        self.configure(bg=bg, relief=relief)
        self.image_label.configure(bg=bg)
        self.text_label.configure(bg=bg, fg=fg)

    def on_enter(self, event: tk.Event) -> None:
        self._set_style(self._active_bg, self._active_fg, self._relief)

    def on_leave(self, event: tk.Event) -> None:
        self._set_style(self._bg, self._fg, self._relief)

    def on_press(self, event: tk.Event) -> None:
        self._set_style(self._active_bg, self._active_fg, tk.SUNKEN)

    def on_release(self, event: tk.Event) -> None:
        self._set_style(self._bg, self._fg, self._relief)

        left = self.winfo_rootx()
        top = self.winfo_rooty()
        if (
            left <= event.x_root < left + self.winfo_width()
            and top <= event.y_root < top + self.winfo_height()
            and self._command is not None
        ):
            self._command()