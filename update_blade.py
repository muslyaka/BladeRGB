"""Update a source installation. Never kill processes or discard Git changes."""
import os
import subprocess
import sys
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"


def desktop_instances():
    for process in psutil.process_iter(["name"]):
        if (process.info["name"] or "").lower() not in ("python.exe", "pythonw.exe"):
            continue
        try:
            args = process.cmdline()
            if len(args) < 2 or Path(args[1]).name.lower() != "main.py":
                continue
            if (Path(process.cwd()) / args[1]).resolve() == ROOT / "main.py":
                yield process
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
            continue


def close_desktop():
    processes = list(desktop_instances())
    requests = []
    try:
        for process in processes:
            request = ROOT / "config" / f"update-{process.pid}.tmp"
            requests.append(request)
            request.touch()
        _, pending = psutil.wait_procs(processes, timeout=7)
        if pending:
            raise RuntimeError("Save your animation and exit BladeRGB from the tray, then retry.")
    finally:
        for request in requests:
            request.unlink(missing_ok=True)


def refresh_autostart():
    import winreg
    from platform_win import APP_RUN_NAME, set_autostart
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
            value, _ = winreg.QueryValueEx(key, APP_RUN_NAME)
    except FileNotFoundError:
        return
    if str(ROOT / "main.py").lower() in str(value).lower():
        set_autostart(True)
    else:
        print("Autostart uses another installation or EXE. Left unchanged.")


def run():
    os.chdir(ROOT)
    if sys.platform != "win32":
        raise RuntimeError("Windows only")
    def git(*args):
        return subprocess.check_output(["git", *args], text=True).strip()

    if git("branch", "--show-current") != "main":
        raise RuntimeError("Switch to main first.")
    before = git("rev-parse", "HEAD")
    dependencies = (ROOT / "requirements.txt").read_bytes()
    close_desktop()
    subprocess.run(["git", "pull", "--ff-only"], check=True)
    stamp = ROOT / ".venv" / "bladergb-requirements"
    current = (ROOT / "requirements.txt").read_bytes()
    if dependencies != current or not stamp.exists() or stamp.read_bytes() != current:
        subprocess.run([str(PYTHON), "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        stamp.write_bytes(current)
    refresh_autostart()
    print(before[:8], "->", git("rev-parse", "--short", "HEAD"))
    subprocess.Popen([str(PYTHON.with_name("pythonw.exe")), str(ROOT / "main.py")],
                     cwd=ROOT, close_fds=True)


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print(exc)
        sys.exit(1)
