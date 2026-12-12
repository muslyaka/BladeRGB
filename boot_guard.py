"""Coordinate the optional boot player and the desktop app across Windows sessions."""
import os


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


def mark_played(folder):
    (folder / "intro.played").write_text(str(boot_id()), encoding="ascii")


def consume(folder):
    path = folder / "intro.played"
    try:
        stamp = float(path.read_text(encoding="ascii"))
        path.unlink()
        return abs(stamp - boot_id()) < 5
    except (OSError, ValueError):
        return False
