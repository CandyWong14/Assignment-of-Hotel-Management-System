import math
import tkinter.font as tkfont
from tkinter import ttk

from config import MUTED_COLOR


class SearchPlaceholder:

    def __init__(self, entry, variable, text):

        self.entry = entry
        self.variable = variable
        self.text = text
        self.visible = False

        style = ttk.Style(entry)
        style.configure(
            "SearchPlaceholder.TEntry",
            foreground=MUTED_COLOR
        )

        font_name = style.lookup(
            entry.cget("style") or "TEntry",
            "font"
        ) or "TkDefaultFont"
        font = tkfont.Font(root=entry, font=font_name)
        character_width = max(font.measure("0"), 1)
        required_width = math.ceil(font.measure(text) / character_width) + 2
        entry.configure(width=max(int(entry.cget("width")), required_width))

        entry.bind("<Button-1>", self.keep_cursor_at_start)
        entry.bind("<KeyPress>", self.on_keypress)
        entry.bind("<<Paste>>", self.clear)
        entry.bind("<<PasteSelection>>", self.clear)
        entry.bind("<FocusOut>", self.show)

    def show(self, event=None):

        if self.entry.winfo_manager() and not self.variable.get():
            self.visible = True
            self.entry.configure(style="SearchPlaceholder.TEntry")
            self.variable.set(self.text)
            self.entry.icursor(0)

    def clear(self, event=None):

        if self.visible:
            self.visible = False
            self.entry.configure(style="TEntry")
            self.variable.set("")

    def keep_cursor_at_start(self, event=None):

        if self.visible:
            self.entry.after_idle(lambda: self.entry.icursor(0))

    def on_keypress(self, event):

        if (
            self.visible
            and (event.char.isprintable() or event.keysym in ("BackSpace", "Delete"))
        ):
            self.clear()

    def filter_value(self):

        if self.visible:
            return ""
        return self.variable.get().strip().casefold()
