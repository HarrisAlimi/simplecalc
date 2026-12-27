"""Install per-user launchers. Only the app and generated icons are copied."""
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import zlib


def icon():
    """Draw a calculator with a mint display and a blue equals key."""
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))

    pixels = bytearray()
    for y in range(128):
        pixels.append(0)
        for x in range(128):
            dx, dy = max(0, abs(x-64)-34), max(0, abs(y-64)-44)
            color = "202b42ff" if dx*dx + dy*dy <= 16**2 else "00000000"
            if 26 <= x < 102 and 17 <= y < 45:
                color = "82edceff"
            if 26 <= x < 102 and 54 <= y < 112:
                if (x-26) % 20 < 16 and (y-54) % 20 < 16:
                    color = "d8e5ffff"
                if x >= 86 and 74 <= y < 110:
                    color = "54bfffff"
                    if 89 <= x <= 98 and y in (88, 89, 95, 96):
                        color = "12223aff"
            pixels.extend(bytes.fromhex(color))
    header = struct.pack(">IIBBBBB", 128, 128, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def windows():
    target = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "SimpleCalc"
    target.mkdir(parents=True, exist_ok=True)
    python = Path(sys.executable).with_name("pythonw.exe")
    if not python.is_file():
        raise RuntimeError("Install Python with pythonw and Tk support first.")
    for name in ("main.py", "extras.py", "LICENSE"):
        source = Path(__file__).resolve().with_name(name)
        if source != target / name:
            shutil.copyfile(source, target / name)
    png = icon()
    header = struct.pack("<HHHBBBBHHII", 0, 1, 1, 128, 128, 0, 0, 1, 32, len(png), 22)
    (target / "SimpleCalc.ico").write_bytes(header + png)
    script = r"""
    $ErrorActionPreference = 'Stop'
    $shell = New-Object -ComObject WScript.Shell
    foreach ($folder in @('Desktop', 'Programs')) {
        $path = Join-Path ([Environment]::GetFolderPath($folder)) 'SimpleCalc.lnk'
        $link = $shell.CreateShortcut($path)
        $link.TargetPath = $env:CALC_PYTHON
        $link.Arguments = '"' + (Join-Path $env:CALC_DIR 'main.py') + '"'
        $link.WorkingDirectory = $env:CALC_DIR
        $link.IconLocation = (Join-Path $env:CALC_DIR 'SimpleCalc.ico') + ',0'
        $link.Save()
    }
    """
    ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    subprocess.run([str(ps), "-NoProfile", "-NonInteractive", "-Command", script],
                   env=dict(os.environ, CALC_PYTHON=str(python), CALC_DIR=str(target)), check=True)


def linux():
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    desktop = Path.home() / "Desktop"
    if shutil.which("xdg-user-dir"):
        desktop = Path(subprocess.check_output(["xdg-user-dir", "DESKTOP"], text=True).strip())
    image = data / "icons/hicolor/128x128/apps/simplecalc.png"
    image.parent.mkdir(parents=True, exist_ok=True)
    image.write_bytes(icon())

    def quote(path):
        text = str(path).replace("%", "%%")
        for char in ('\\', '"', '$', '`'):
            text = text.replace(char, '\\' + char)
        return '"' + text.replace('\\', '\\\\') + '"'

    app = Path(__file__).resolve().with_name("main.py")
    entry = f"""[Desktop Entry]
Type=Application
Name=SimpleCalc
GenericName=Calculator
Comment=Offline scientific and standard calculator
Exec={quote(sys.executable) if " " in sys.executable else sys.executable} {quote(app)}
Icon={image}
Terminal=false
Categories=Utility;Calculator;
Keywords=calculator;math;scientific;programmer;converter;
StartupWMClass=SimpleCalc
"""
    for folder in (data / "applications", desktop):
        folder.mkdir(parents=True, exist_ok=True)
        shortcut = folder / "simplecalc.desktop"
        shortcut.write_text(entry, encoding="utf-8")
        shortcut.chmod(0o755)


if __name__ == "__main__":
    import tkinter
    if sys.platform == "win32":
        windows()
    elif sys.platform.startswith("linux"):
        linux()
    else:
        sys.exit("This installer supports Windows and Linux.")
    print("Installed. Search for SimpleCalc.")
