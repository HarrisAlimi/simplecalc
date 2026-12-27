"""A small, left-to-right desktop calculator."""

import operator
from extras import show_tools
from decimal import Decimal, DecimalException, localcontext

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
SYMBOL = {"*": "×", "/": "÷", "-": "−", "BackSpace": "⌫", "Escape": "AC"}
KEYS = {"BackSpace": "BackSpace", "Escape": "Escape", "Return": "=", "KP_Enter": "=", "Delete": "Escape", "c": "Escape",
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

    root = tk.Tk()
    root.title("Simple Calculator")
    root.configure(bg="#111822", padx=14, pady=14)
    root.minsize(400, 560)
    calc = Calculator()
    caption = tk.Label(root, anchor="e", width=1, bg="#111822", fg="#9eb4cc", font=("Sans", 12))
    caption.grid(row=0, column=0, columnspan=4, sticky="ew", padx=6)
    output = tk.Label(root, anchor="e", width=1, bg="#111822", fg="#f4f8ff")
    output.grid(row=1, column=0, columnspan=4, sticky="ew", padx=6, pady=(4, 18))

    def press(key):
        calc.press(key)
        caption.configure(text=calc.caption)
        memory.configure(text="MR •" if calc.memory else "MR")
        size = min(30, max(10, 320 // len(calc.display)))
        output.configure(text=calc.display, font=("Monospace", size, "bold"))

    def keyboard(event):
        key = KEYS.get(event.keysym, event.char or event.keysym)
        if key:
            press(key)

    def use(value, expression):
        calc.record(expression, value)
        calc.recall(value)
        press("Refresh")

    def history():
        win = tk.Toplevel(root)
        win.title("History · double-click to reuse")
        items = tk.Listbox(win, width=54, height=14, bg="#111822", fg="#86eee0",
                           selectbackground="#245961", font=("Monospace", 12))
        items.pack(fill="both", expand=True)
        snapshot = calc.history.copy()
        for expression, value in snapshot:
            items.insert("end", f"{formatted(value)}    ←    {expression}")
        if not snapshot:
            items.insert("end", "Your calculations will appear here.")

        def reuse(_):
            if snapshot and items.curselection():
                calc.recall(snapshot[items.curselection()[0]][1])
                press("Refresh")
                win.destroy()

        items.bind("<Double-1>", reuse)
        items.bind("<Return>", reuse)
        tk.Button(win, text="Clear history", command=lambda: (calc.history.clear(), win.destroy())).pack()

    def copy():
        if not calc.error:
            root.clipboard_clear()
            root.clipboard_append(calc.display)

    root.bind("<KeyPress>", keyboard)
    root.bind("<Control-c>", lambda _: copy())
    toolbar = tk.Frame(root, bg="#111822")
    toolbar.grid(row=2, column=0, columnspan=4, sticky="ew")
    actions = {"Tools": lambda: show_tools(root, calc.value, use, formatted),
               "History": history, "Copy": copy,
               "Pin": lambda: root.attributes("-topmost", not root.attributes("-topmost"))}
    for i, key in enumerate([*actions, "MC", "MR", "M+", "M-"]):
        button = tk.Button(toolbar, text=key, relief="flat", bg="#192636", fg="#b5d4ef",
                           command=actions.get(key, lambda k=key: press(k)))
        button.grid(row=i // 4, column=i % 4, sticky="ew", padx=3, pady=3)
        toolbar.columnconfigure(i % 4, weight=1, uniform="tools")
        if key == "MR":
            memory = button
    rows = [("Escape", "±", "BackSpace", "/"), "789*", "456-", "123+", "0.%="]
    for i, row in enumerate(rows, 3):
        root.rowconfigure(i, weight=1, uniform="row")
        for j, key in enumerate(row):
            root.columnconfigure(j, weight=1, uniform="column")
            bg, fg = "#243142", "#f4f8ff"
            if key in OPS or i == 3 or key == "%":
                bg, fg = "#193e46", "#86eee0"
            if key == "=":
                bg, fg = "#76e6d4", "#10232b"
            button = tk.Button(root, text=SYMBOL.get(key, key), font=("Sans", 16),
                               bg=bg, fg=fg, relief="flat", highlightthickness=0,
                               command=lambda k=key: press(k))
            button.grid(row=i, column=j,
                        sticky="nsew", padx=3, pady=3)
    press("Escape")
    root.mainloop()


if __name__ == "__main__":
    main()
