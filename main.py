"""A small, left-to-right desktop calculator."""

import operator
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
        self.clear()

    def clear(self):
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
        if self.error:
            if key not in "0123456789.":
                return
            self.clear()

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
                self.entry = ""
            self.pending = "" if key == "=" else key
            if self.pending:
                self.caption = f"{formatted(self.total)} {SYMBOL.get(key, key)} "


def main():
    import tkinter as tk

    root = tk.Tk()
    root.title("Simple Calculator")
    root.configure(bg="#111822", padx=14, pady=14)
    root.minsize(340, 450)
    calc = Calculator()
    caption = tk.Label(root, anchor="e", bg="#111822", fg="#9eb4cc", font=("Sans", 12))
    caption.grid(row=0, column=0, columnspan=4, sticky="ew", padx=6)
    output = tk.Label(root, anchor="e", width=1, bg="#111822", fg="#f4f8ff")
    output.grid(row=1, column=0, columnspan=4, sticky="ew", padx=6, pady=(4, 18))

    def press(key):
        calc.press(key)
        caption.configure(text=calc.caption)
        size = min(30, max(10, 320 // len(calc.display)))
        output.configure(text=calc.display, font=("Monospace", size, "bold"))

    def keyboard(event):
        key = KEYS.get(event.keysym, event.char or event.keysym)
        if key:
            press(key)

    root.bind("<KeyPress>", keyboard)
    rows = [("Escape", "±", "BackSpace", "/"), "789*", "456-", "123+", "0 .="]
    for i, row in enumerate(rows, 2):
        root.rowconfigure(i, weight=1, uniform="row")
        for j, key in enumerate(row):
            root.columnconfigure(j, weight=1, uniform="column")
            if key == " ":
                continue
            bg, fg = "#243142", "#f4f8ff"
            if key in OPS or i == 2:
                bg, fg = "#193e46", "#86eee0"
            if key == "=":
                bg, fg = "#76e6d4", "#10232b"
            button = tk.Button(root, text=SYMBOL.get(key, key), font=("Sans", 16),
                               bg=bg, fg=fg, relief="flat", highlightthickness=0,
                               command=lambda k=key: press(k))
            button.grid(row=i, column=j, columnspan=2 if key == "0" else 1,
                        sticky="nsew", padx=3, pady=3)
    press("Escape")
    root.mainloop()


if __name__ == "__main__":
    main()
