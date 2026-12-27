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

## Tools

Open the ☰ menu, choose a mode and press **Use result** to send a value to the calculator.
If an operator is pending, the value becomes its second operand.

- **Scientific** uses normal precedence. Try `sqrt(81) + 2^3` or `ans * (1 + pct(15))`.
  Use degrees or radians. Trigonometry and constants use floating-point precision.
- **Programmer** shows decimal, hexadecimal, octal and binary together.
  Try `(0xff & 0b101) << 2`. Here ^ means XOR. Negative values display in
  64-bit two's complement. Intermediate calculations do not wrap.
- **Convert** covers length, mass, temperature, speed, data and time.
  Swap units to reverse the conversion.

## Daily shortcuts

- Use `200 + 15 % =` to add 15 percent, or `200 × 15 % =` to find 15 percent.
- M+ and M- add to and subtract from memory. MR recalls it and MC clears it. MS stores the current value.
- Click a history row to reuse its result. The last 100 calculations
  and memory are discarded on exit.
- Clicking the standard display or pressing Ctrl+C puts the display on the system clipboard.
  **Pin** toggles always-on-top where supported by the desktop.

## Window layout

Click the clock or press Ctrl+H in Standard mode to toggle History.
M⌄ opens Memory in the same panel. Click × to slide the panel closed.
The panel docks beside the keypad at 644 pixels or wider and overlays it
in compact windows. Choose Standard from ☰ to return from any tool.

CE clears the current entry while C resets the calculation.
The second keypad row offers reciprocal, square and square root.
