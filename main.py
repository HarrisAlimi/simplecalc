"""A small, left-to-right desktop calculator."""

import operator
from extras import show_tools
from decimal import Decimal, DecimalException, localcontext

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
SYMBOL = {"*": "×", "/": "÷", "-": "−", "BackSpace": "⌫", "Escape": "C"}
KEYS = {"BackSpace": "BackSpace", "Escape": "Escape", "Return": "=", "KP_Enter": "=", "Delete": "CE", "c": "Escape",
        "C": "Escape", "x": "*", "X": "*", "F9": "±"}


def formatted(value):
    if not value:
        return "0"
    if not -8 <= value.adjusted() < 16:
        return format(value.normalize(), "E")
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


class Calculator:
    def __init__(self):
        self.memory = Decimal(0)
        self.history = []
        self.clear()

    def value(self):
        return Decimal(self.entry) if self.entry else self.total

    def recall(self, value):
        if self.error or not self.pending:
            self.clear()
            self.total = value
        else:
            self.entry = formatted(value)
            self.recalled = True

    def record(self, expression, value):
        self.history.insert(0, (expression, value))
        del self.history[100:]

    def clear(self):
        self.recalled = False
        self.total = Decimal(0)
        self.pending = ""
        self.entry = ""
        self.caption = ""
        self.error = ""

    @property
    def display(self):
        return self.error or self.entry or formatted(self.total)

    def press(self, key):
        if key == "Escape":
            self.clear()
            return
        if key == "CE":
            if self.pending:
                self.entry = "0"
                self.recalled = True
                self.error = ""
                self.caption = f"{formatted(self.total)} {SYMBOL.get(self.pending, self.pending)} "
            else:
                self.clear()
            return
        if key == "MC":
            self.memory = Decimal(0)
            return
        if key == "MR":
            self.recall(self.memory)
            return
        if self.error:
            if key not in "0123456789.":
                return
            self.clear()

        if key == "MS":
            self.memory = self.value()
            return
        if key in ("1/x", "x²", "√x"):
            x = self.value()
            if key == "1/x" and not x:
                self.error = "Cannot divide by zero"
                return
            try:
                result = {"1/x": lambda: 1 / x, "x²": lambda: x * x,
                          "√x": x.sqrt}[key]()
            except DecimalException:
                self.error = "Invalid input" if x < 0 and key == "√x" else "Out of range"
                return
            expression = key.replace("x", "(" + formatted(x) + ")")
            self.record(expression, result)
            self.recall(result)
            if not self.pending:
                self.caption = expression + " ="
            return
        if key in ("M+", "M-", "%"):
            try:
                if key == "%":
                    value = self.value() / 100
                    if self.pending in ("+", "-"):
                        value *= self.total
                    self.recall(value)
                else:
                    self.memory += self.value() if key == "M+" else -self.value()
            except DecimalException:
                self.error = "Out of range"
            return
        if self.recalled and key != "±":
            self.recalled = False
            if key == "BackSpace" or (len(key) == 1 and key in "0123456789."):
                self.entry = ""
        if len(key) == 1 and key in "0123456789.":
            if not self.pending:
                self.caption = ""
            if key == ".":
                if "." not in self.entry:
                    self.entry = (self.entry or "0") + "."
            elif self.entry in ("0", "-0"):
                self.entry = self.entry[:-1] + key
            elif len(self.entry.lstrip("-").replace(".", "")) < 16:
                self.entry += key
        elif key == "BackSpace":
            self.entry = self.entry[:-1].rstrip("-")
        elif key == "±":
            if self.entry or self.pending:
                self.entry = (self.entry[1:] if self.entry.startswith("-")
                              else "-" + (self.entry or "0"))
            else:
                self.total = -self.total
                self.caption = ""
        elif key in OPS or key == "=":
            if key == "-" and not self.entry and not self.caption and not self.total:
                self.entry = "-0"
                return
            if key == "=" and not self.entry:
                return
            if self.entry:
                operand = Decimal(self.entry)
                self.caption += self.entry + " ="
                if self.pending == "/" and not operand:
                    self.error = "Cannot divide by zero"
                    return
                try:
                    with localcontext() as context:
                        context.prec = 24
                        self.total = (OPS[self.pending](self.total, operand)
                                      if self.pending else operand)
                except DecimalException:
                    self.error = "Out of range"
                    return
                if self.pending:
                    self.record(self.caption[:-2], self.total)
                self.entry = ""
            self.pending = "" if key == "=" else key
            if self.pending:
                self.caption = f"{formatted(self.total)} {SYMBOL.get(key, key)} "


def main():
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk(className="SimpleCalc")
    root.title("SimpleCalc")
    root.geometry("700x590")
    root.minsize(360, 515)
    bg, fg, muted, accent = "#202020", "#fafafa", "#bbbbbb", "#76c7f4"
    root.configure(bg=bg)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", background="#323232", foreground=fg, fieldbackground="#323232",
                    bordercolor=bg, insertcolor=fg, arrowcolor=fg)
    style.map("TButton", background=[("active", "#414141")])
    style.map("TCombobox", fieldbackground=[("readonly", "#323232")])
    calc = Calculator()
    body = tk.Frame(root, bg=bg)
    top = tk.Frame(body, bg=bg)
    top.pack(fill="x", padx=6, pady=6)
    content = tk.Frame(body, bg=bg)
    content.pack(fill="both", expand=True)
    standard = tk.Frame(content, bg=bg)
    standard.pack(fill="both", expand=True)
    drawer = tk.Frame(root, bg=bg)
    menu = tk.Frame(root, bg="#292929", padx=6, pady=6)
    mode = "Standard"
    tab = "History"
    opened = True
    offset = 284
    timer = None

    def button(parent, text, action, color=bg, size=11):
        b = tk.Button(parent, text=text, command=action, bg=color, fg=fg,
                      font=("Sans", size), relief="flat", bd=0, highlightthickness=0,
                      activebackground="#555555", activeforeground=fg, cursor="hand2")
        b.bind("<Enter>", lambda _: b.config(bg="#87d4ff" if color == accent else "#404040"))
        b.bind("<Leave>", lambda _: b.config(bg=color))
        return b

    def layout(event=None):
        if event and event.widget != root:
            return
        # Keep a full keypad on narrow windows and slide over it instead.
        reserve = offset if root.winfo_width() >= 644 else 0
        body.place(x=0, y=0, relwidth=1, width=-reserve, relheight=1)
        drawer.place(relx=1, x=-offset, y=0, width=284, relheight=1)
        drawer.lift()
        menu.lift()

    def slide():
        nonlocal offset, timer
        target = 284 if opened else 0
        delta = target - offset
        offset += delta if abs(delta) <= 3 else round(delta * .32)
        layout()
        timer = root.after(15, slide) if offset != target else None

    def toggle(which=None):
        nonlocal opened, tab
        menu.place_forget()
        opened = not opened if which is None or which == tab else True
        if which:
            tab = which
        refresh_panel()
        if timer is not None:
            root.after_cancel(timer)
        slide()

    def select(which):
        nonlocal tab
        tab = which
        refresh_panel()

    def clear_panel():
        if tab == "History":
            calc.history.clear()
        else:
            calc.press("MC")
        render()

    tabs = tk.Frame(drawer, bg=bg)
    tabs.pack(fill="x", pady=6)
    headings = {}
    for name in ("History", "Memory"):
        headings[name] = button(tabs, name, lambda n=name: select(n))
        headings[name].pack(side="left", padx=5)
    button(tabs, "×", toggle, size=15).pack(side="right", padx=5)
    clear = button(drawer, "Clear history", clear_panel)
    clear.pack(side="bottom", anchor="e", padx=8, pady=8)
    canvas = tk.Canvas(drawer, bg=bg, highlightthickness=0, width=1)
    scroll = ttk.Scrollbar(drawer, command=canvas.yview)
    scroll.pack(side="right", fill="y")
    canvas.pack(fill="both", expand=True)
    canvas.config(yscrollcommand=scroll.set)
    items = tk.Frame(canvas, bg=bg)
    window = canvas.create_window(0, 0, anchor="nw", window=items)
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
    items.bind("<Configure>", lambda _: canvas.config(scrollregion=canvas.bbox("all")))
    panel_state = None

    def reuse(value):
        switch("Standard")
        calc.recall(value)
        if root.winfo_width() < 644 and opened:
            toggle()
        render()

    def refresh_panel():
        nonlocal panel_state
        state = (tab, tuple(calc.history), calc.memory)
        if state == panel_state:
            return
        panel_state = state
        for name, heading in headings.items():
            heading.config(fg=accent if tab == name else fg)
        clear.config(text="Clear " + tab.lower())
        for child in items.winfo_children():
            child.destroy()
        rows = calc.history if tab == "History" else [("Memory", calc.memory)]
        if not rows:
            tk.Label(items, text="There’s no history yet.", bg=bg, fg=fg).pack(pady=24)
        for expression, value in rows:
            row = button(items, expression + "\n" + formatted(value),
                         lambda v=value: reuse(v), size=12)
            row.config(anchor="e", justify="right", wraplength=240, pady=10)
            row.pack(fill="x", padx=6, pady=2)
            for event, step in [("<Button-4>", -1), ("<Button-5>", 1)]:
                row.bind(event, lambda _, n=step: canvas.yview_scroll(n, "units"))
        canvas.yview_moveto(0)

    def render():
        caption.config(text=calc.caption)
        size = max(10, min(36, int(max(330, output.winfo_width()) / (len(calc.display) * .93))))
        output.config(text=calc.display, font=("Sans", size, "bold"))
        recall.config(fg=accent if calc.memory else muted)
        refresh_panel()

    def press(key):
        menu.place_forget()
        calc.press(key)
        render()

    def use(value, expression):
        calc.record(expression, value)
        reuse(value)

    def switch(name):
        nonlocal mode
        menu.place_forget()
        mode = name
        title.config(text=name)
        for child in content.winfo_children():
            if child == standard:
                child.pack_forget()
            else:
                child.destroy()
        if mode == "Standard":
            standard.pack(fill="both", expand=True)
            root.focus_set()
            render()
        else:
            show_tools(content, calc.value, use, formatted, mode)

    def navigation():
        if menu.winfo_ismapped():
            menu.place_forget()
        else:
            if opened and root.winfo_width() < 644:
                toggle()
            menu.place(x=0, y=0, width=230, relheight=1)
            menu.lift()

    def pin():
        enabled = not root.attributes("-topmost")
        root.attributes("-topmost", enabled)
        pin_button.config(fg=accent if enabled else muted)

    def copy():
        if not calc.error:
            root.clipboard_clear()
            root.clipboard_append(calc.display)

    button(top, "☰", navigation, size=16).pack(side="left")
    title = tk.Label(top, text=mode, bg=bg, fg=fg, font=("Sans", 15, "bold"))
    title.pack(side="left", padx=6)
    pin_button = button(top, "Pin", pin, size=10)
    pin_button.pack(side="left")
    button(top, "◷", lambda: toggle("History"), size=17).pack(side="right")
    button(menu, "☰   Calculator", navigation, "#292929", 14).pack(fill="x", pady=6)
    for name in ("Standard", "Scientific", "Programmer", "Converter"):
        b = button(menu, name, lambda n=name: switch(n), "#292929", 12)
        b.config(anchor="w", padx=16, pady=10)
        b.pack(fill="x")

    caption = tk.Label(standard, anchor="e", width=1, bg=bg, fg=muted, font=("Sans", 12))
    caption.pack(fill="x", padx=14)
    output = tk.Label(standard, anchor="e", width=1, bg=bg, fg=fg)
    output.pack(fill="x", padx=12, pady=6)
    output.bind("<Button-1>", lambda _: copy())
    output.bind("<Configure>", lambda _: render())
    memory = tk.Frame(standard, bg=bg)
    memory.pack(fill="x", padx=4)
    for i, key in enumerate(("MC", "MR", "M+", "M-", "MS", "M⌄")):
        b = button(memory, key, lambda k=key: toggle("Memory") if k == "M⌄" else press(k), size=10)
        b.grid(row=0, column=i, sticky="ew")
        memory.columnconfigure(i, weight=1, uniform="mem")
        if key == "MR":
            recall = b
    pad = tk.Frame(standard, bg=bg)
    pad.pack(fill="both", expand=True, padx=4, pady=4)
    rows = [("%", "CE", "Escape", "BackSpace"), ("1/x", "x²", "√x", "/"),
            "789*", "456-", "123+", "±0.="]
    for i, row in enumerate(rows):
        pad.rowconfigure(i, weight=1, uniform="row")
        for j, key in enumerate(row):
            pad.columnconfigure(j, weight=1, uniform="col")
            color = "#3b3b3b" if key in "0123456789.±" else "#303030"
            if key == "=":
                color = accent
            b = button(pad, SYMBOL.get(key, key), lambda k=key: press(k), color, 15)
            b.grid(row=i, column=j, sticky="nsew", padx=2, pady=2)
            if key == "=":
                b.config(fg="#101010")

    def keyboard(event):
        if event.keysym == "Escape" and menu.winfo_ismapped():
            navigation()
        elif mode == "Standard":
            if event.state & 4:
                if event.keysym.lower() == "c":
                    copy()
                elif event.keysym.lower() == "h":
                    toggle("History")
                return
            key = KEYS.get(event.keysym, event.char)
            if key:
                press(key)

    root.bind("<KeyPress>", keyboard)
    root.bind("<Configure>", layout)
    layout()
    render()
    root.mainloop()


if __name__ == "__main__":
    main()
