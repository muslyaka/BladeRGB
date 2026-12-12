"""Coordinate the optional boot player and the desktop app across Windows sessions."""
import os
import json
import time


class DeviceBusy(RuntimeError):
    pass


class DeviceLease:
    def __init__(self, folder):
        self.folder = folder
        self.file = None

    def acquire(self):
        if self.file or os.name != "nt":
            return
        import msvcrt
        self.folder.mkdir(exist_ok=True, parents=True)
        handle = (self.folder / "rgb.lock").open("a+b")
        handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            handle.close()
            raise DeviceBusy("BladeRGB уже управляет клавиатурой") from exc
        self.file = handle

    def release(self):
        if self.file:
            self.file.close()
            self.file = None


def boot_id():
    import psutil
    return psutil.boot_time()


def request_desktop(folder):
    try:
        (folder / "intro.request.tmp").touch()
    except OSError:
        pass


def desktop_waiting(folder):
    try:
        return abs(time.time() - (folder / "intro.request.tmp").stat().st_mtime) < 3
    except OSError:
        return False


def mark_played(folder, frame=None):
    path = folder / "intro.played"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps([boot_id(), frame or {}]), encoding="ascii")
    tmp.replace(path)


def take_frame(folder):
    path = folder / "intro.played"
    try:
        data = json.loads(path.read_text(encoding="ascii"))
        path.unlink()
        stamp, frame = data if isinstance(data, list) else (data, {})
        if abs(float(stamp) - boot_id()) < 5 and isinstance(frame, dict):
            return {k: tuple(v) for k, v in frame.items()
                    if isinstance(v, list) and len(v) == 3 and
                    all(isinstance(x, (float, int)) and 0 <= x <= 255 for x in v)}
    except (OSError, TypeError, ValueError):
        pass
    return None


def consume(folder):
    return take_frame(folder) is not None
