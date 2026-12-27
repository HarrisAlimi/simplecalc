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
