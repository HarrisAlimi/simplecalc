# Simple Calculator

A small offline desktop calculator for Python 3 with Tkinter.
Run `python3 main.py` from this directory in a graphical session.

Click the buttons or use the keyboard. Enter or = gives the result,
Backspace edits the current number, F9 changes its sign, and Escape clears.
After an error, type a number to start again.

Operations run left to right, so 2 + 3 × 4 gives 20.
Input is limited to 16 digits. Arithmetic uses 24 significant decimal digits.
The app keeps calculations in memory only.

Run `python3 -m unittest -v` to test the arithmetic without a display.
