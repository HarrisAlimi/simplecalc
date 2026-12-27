"""Offline tools for Simple Calculator."""

import ast
import math
import operator
from decimal import Decimal, localcontext

D = Decimal
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}
BITS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.BitOr: operator.or_, ast.BitAnd: operator.and_, ast.BitXor: operator.xor,
        ast.LShift: operator.lshift, ast.RShift: operator.rshift,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}


def evaluate(text, degrees=True, bits=False, answer=0):
    """Interpret a bounded expression using only the operations listed here."""
    if len(text) > 256:
        raise ValueError("Expression too long")
    source = text.strip().replace("×", "*").replace("÷", "/").replace("−", "-")
    if not bits:
        source = source.replace("^", "**")
    tree = ast.parse(source, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 128:
        raise ValueError("Too many operations")
    ops = BITS if bits else BINARY
    names = {"pi": D(str(math.pi)), "e": D(str(math.e)), "ans": D(answer)}

    def visit(node):
        if isinstance(node, ast.Constant):
            if bits and type(node.value) is int:
                return node.value
            if not bits and type(node.value) in (int, float):
                return +D(ast.get_source_segment(source, node))
        if isinstance(node, ast.Name) and not bits and node.id in names:
            return names[node.id]
        if isinstance(node, ast.UnaryOp):
            x = visit(node.operand)
            if isinstance(node.op, ast.USub):
                return -x
            if isinstance(node.op, ast.UAdd):
                return x
            if bits and isinstance(node.op, ast.Invert):
                return ~x
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            x, y = visit(node.left), visit(node.right)
            if isinstance(node.op, (ast.LShift, ast.RShift)) and not 0 <= y <= 63:
                raise ValueError("Shift must be 0–63")
            if isinstance(node.op, ast.Pow) and abs(y) > 10000:
                raise ValueError("Exponent too large")
            result = ops[type(node.op)](x, y)
            if bits and result.bit_length() > 256:
                raise ValueError("Integer too large")
            return result
        if (not bits and isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and len(node.args) == 1 and not node.keywords):
            name = node.func.id
            x = visit(node.args[0])
            if name in ("sin", "cos", "tan"):
                if degrees:
                    x %= 360
                    if name == "tan" and abs(x) % 180 == 90:
                        raise ValueError("Undefined tangent")
                    x = math.radians(x)
                return D(str(getattr(math, name)(x)))
            if name in ("sqrt", "ln", "log", "abs", "pct"):
                return {"sqrt": D.sqrt, "ln": D.ln, "log": D.log10,
                        "abs": abs, "pct": lambda v: v / 100}[name](x)
        raise ValueError("Unsupported expression")

    with localcontext() as ctx:
        ctx.prec = 24
        ctx.Emax = 9999
        ctx.Emin = -9999
        result = visit(tree.body)
        if bits:
            if not -(1 << 63) <= result < 1 << 64:
                raise ValueError("Outside 64-bit range")
        elif not result.is_finite():
            raise ValueError("Undefined result")
        return result


UNITS = {
    "Length": dict(m="1", ft=".3048", km="1000", mi="1609.344", cm=".01",
                   mm=".001", inch=".0254", yd=".9144"),
    "Mass": dict(kg="1", lb=".45359237", g=".001", oz=".028349523125"),
    "Temperature": {"°C": "1", "°F": "1", "K": "1"},
    "Speed": {"km/h": "1", "mph": "1.609344", "m/s": "3.6", "kn": "1.852"},
    "Data": dict(GB="1000000000", GiB="1073741824", MB="1000000",
                 MiB="1048576", KiB="1024", TB="1000000000000", B="1"),
    "Time": dict(hours="3600", minutes="60", seconds="1", days="86400", weeks="604800"),
}


def convert(value, category, start, end):
    x = D(value)
    if not x.is_finite() or abs(x.adjusted()) > 9999:
        raise ValueError("Invalid amount")
    if start == end:
        return x
    if category == "Temperature":
        if start == "°F":
            x = (x - 32) * 5 / 9
        elif start == "K":
            x -= D("273.15")
        return {"°C": x, "°F": x * 9 / 5 + 32, "K": x + D("273.15")}[end]
    units = UNITS[category]
    return x * D(units[start]) / D(units[end])


def bases(value):
    word = value & ((1 << 64) - 1)
    return f"DEC   {value}\nHEX   {word:X}\nOCT   {word:o}\nBIN   {word:b}"


def show_tools(root, current, use, formatted):
    import tkinter as tk
    from tkinter import ttk

    win = tk.Toplevel(root, bg="#111822", padx=12, pady=12)
    win.title("Calculator tools")
    book = ttk.Notebook(win)
    book.pack(fill="both", expand=True)

    def page(title):
        frame = tk.Frame(book, bg="#111822", padx=12, pady=12)
        book.add(frame, text=title)
        return frame

    def label(frame, text):
        return tk.Label(frame, text=text, bg="#111822", fg="#86eee0",
                        justify="left", anchor="w", font=("Monospace", 11), wraplength=450)

    def expression(bits):
        frame = page("Programmer" if bits else "Scientific")
        hint = ("64-bit output · use 0xff, 0b101, 0o77 or decimal" if bits else
                "Use parentheses, ^ for powers and ans for the main display")
        label(frame, hint).pack(fill="x", pady=6)
        source = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=source, font=("Monospace", 15), width=36)
        entry.pack(fill="x")
        degrees = tk.BooleanVar(value=True)
        result = label(frame, "")
        result.pack(fill="x", pady=12)

        def refresh(*_, send=False):
            try:
                value = evaluate(source.get(), degrees.get(), bits, current())
                result.config(text=bases(value) if bits else formatted(value))
                if send:
                    use(D(value), entry.get())
                    win.destroy()
            except (ValueError, ArithmeticError, SyntaxError):
                result.config(text="Check the expression or range")

        def insert(key):
            entry.insert("insert", key)
            refresh()
            entry.focus_set()

        pad = tk.Frame(frame, bg="#111822")
        pad.pack(fill="x")
        keys = ("0x 0b 0o << >> & | ^ ~ // % ( )" if bits else
                "sin( cos( tan( sqrt( ln( log( abs( pct( pi e ans ^ ( )")
        for i, key in enumerate(keys.split()):
            ttk.Button(pad, text=key, width=6, command=lambda k=key: insert(k)).grid(
                row=i // 5, column=i % 5, sticky="ew", pady=2)
            pad.columnconfigure(i % 5, weight=1)
        if not bits:
            ttk.Checkbutton(frame, text="Degrees (uncheck for radians)",
                            variable=degrees, command=refresh).pack(pady=6)
        source.trace_add("write", refresh)
        entry.bind("<Return>", lambda _: refresh(send=True))
        ttk.Button(frame, text="Use result", command=lambda: refresh(send=True)).pack(pady=8)
        return entry

    first = expression(False)
    expression(True)
    frame = page("Convert")
    category, start, end = [ttk.Combobox(frame, state="readonly") for _ in range(3)]
    category.config(values=list(UNITS))
    category.current(0)
    amount = tk.StringVar(value=formatted(current()))
    field = ttk.Entry(frame, textvariable=amount, font=("Monospace", 15))
    result = label(frame, "")

    def refresh(*_, send=False):
        try:
            value = convert(amount.get(), category.get(), start.get(), end.get())
            result.config(text=formatted(value) + " " + end.get())
            if send:
                use(value, amount.get() + " " + start.get() + " → " + end.get())
                win.destroy()
        except (ValueError, ArithmeticError):
            result.config(text="Enter a number")

    def reset(*_):
        for index, box in enumerate((start, end)):
            box.config(values=list(UNITS[category.get()]))
            box.current(index)
        refresh()

    def swap():
        a, b = start.get(), end.get()
        start.set(b)
        end.set(a)
        refresh()

    for item in (category, field, start, ttk.Button(frame, text="⇅ Swap", command=swap),
                 end, result, ttk.Button(frame, text="Use result", command=lambda: refresh(send=True))):
        item.pack(fill="x", pady=5)
    category.bind("<<ComboboxSelected>>", reset)
    for box in (start, end):
        box.bind("<<ComboboxSelected>>", refresh)
    amount.trace_add("write", refresh)
    reset()
    first.focus_set()
