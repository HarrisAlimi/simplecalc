import unittest

from main import Calculator


class CalculatorTests(unittest.TestCase):
    def test_sequences(self):
        for keys, expected in [
            ("0.1+0.2=", "0.3"),
            ("..5+.5=", "1"),
            ("2+3*4=", "20"),
            ("4+*3=", "12"),
            ("-3*2=", "-6"),
            ("6/±2=", "-3"),
            ("5/0=", "Cannot divide by zero"),
            ("5/0=7+2=", "9"),
            ("2+3=8", "8"),
            ("1-1=-2=", "-2"),
            ("9/3==", "3"),
            ("8-3=+7=", "12"),
            (["1", "2", "BackSpace", "3"], "13"),
            (["4", "+", "Escape", "2", "="], "2"),
        ]:
            with self.subTest(keys=keys):
                calc = Calculator()
                for key in keys:
                    calc.press(key)
                self.assertEqual(calc.display, expected)


class ToolTests(unittest.TestCase):
    def test_history_and_memory(self):
        calc = Calculator()
        for key in ["8", "M+", "Escape", "2", "*", "MR", "="]:
            calc.press(key)
        self.assertEqual(calc.display, "16")
        self.assertEqual(calc.history[0], ("2 × 8", 16))
        calc.press("MC")
        self.assertEqual(calc.memory, 0)

    def test_percent(self):
        for keys, expected in [("200+15%=", "230"), ("80-25%=", "60"),
                               ("50*10%=", "5"), ("50%", "0.5")]:
            calc = Calculator()
            for key in keys:
                calc.press(key)
            self.assertEqual(calc.display, expected)

    def test_science(self):
        from extras import evaluate
        for expression, value in [("sqrt(81)+2^3", 17), ("log(100)", 2),
                                  ("sin(90)", 1), ("ans*2", 12), ("(2+3)*4", 20)]:
            self.assertEqual(evaluate(expression, answer=6), value)
        self.assertEqual(evaluate("sin(pi/2)", degrees=False), 1)

    def test_rejected_inputs(self):
        from extras import evaluate
        for text in ["open('file')", "1/0", "sqrt(-1)", "tan(90)", "2^10001", "log(0)"]:
            with self.assertRaises((ValueError, ArithmeticError)):
                evaluate(text)

    def test_programmer(self):
        from extras import evaluate, bases
        self.assertEqual(evaluate("(0xff & 0b101) << 2", bits=True), 20)
        self.assertEqual(evaluate("6 ^ 3", bits=True), 5)
        self.assertIn("FFFFFFFFFFFFFFFF", bases(-1))
        with self.assertRaises(ValueError):
            evaluate("1 << 64", bits=True)

    def test_conversion(self):
        from extras import convert
        self.assertEqual(convert("32", "Temperature", "°F", "°C"), 0)
        self.assertEqual(convert("1", "Data", "GiB", "MiB"), 1024)
        self.assertEqual(convert("1", "Length", "ft", "inch"), 12)


class StandardTests(unittest.TestCase):
    def test_standard_keys(self):
        for keys, expected in [
            (["4", "1/x"], "0.25"), (["9", "√x", "x²"], "9"),
            (["5", "+", "3", "CE", "4", "="], "9"),
            (["2", "*", "4", "√x", "="], "4"),
            (["7", "MS", "Escape", "MR"], "7"),
            (["1/x"], "Cannot divide by zero"), (["-", "3", "√x"], "Invalid input"),
        ]:
            calc = Calculator()
            for key in keys:
                calc.press(key)
            self.assertEqual(calc.display, expected)
