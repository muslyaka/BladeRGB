"""One shot, no Qt, hotkeys or input polling. Run by the optional boot task."""
import json
import logging
import time
from pathlib import Path

from boot_guard import DeviceBusy, DeviceLease, mark_played
from blade.layout import KEY_OFFSETS
from engine.colors import hex_to_rgb, multiply
from engine.sequences import Sequence, factory

ROOT = Path(__file__).resolve().parent


def read_intro(folder):
    path = folder / "animations.json"
    items = json.loads(path.read_text(encoding="utf-8")) if path.exists() else factory()
    item = next((a for a in items if a.get("start")), None)
    if not item:
        return None
    return Sequence(dict(item, loop=False))


def resting_frame(folder):
    # Approximate the desktop palette until the full renderer takes over.
    try:
        settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
        scene = settings["last_state"]
        palette = [hex_to_rgb(c) for c in scene["palette"]]
        level = float(scene["params"]["brightness"])
        if not palette:
            raise ValueError("Empty palette")
    except (OSError, ValueError, KeyError, TypeError):
        palette, level = [(36, 90, 130)], 0.6
    return {key: multiply(palette[i * len(palette) // len(KEY_OFFSETS)], level)
            for i, key in enumerate(KEY_OFFSETS)}


def play(device, sequence, base, clock=time.perf_counter, sleep=time.sleep):
    device.enable_manual_mode()
    start = clock()
    while True:
        now = clock()
        elapsed = (now - start) * 1000
        if elapsed >= sequence.duration:
            break
        device.send_colors(sequence.draw(base, elapsed))
        sleep(max(0, 1 / 40 - (clock() - now)))
    device.send_colors(base)


def run():
    from blade.device import BladeDevice
    folder = ROOT / "config"
    seq = read_intro(folder)
    if not seq:
        logging.info("No animation selected")
        return
    if seq.duration > 60000:
        logging.warning("Intro over 60s, leaving playback to desktop")
        return
    lease = DeviceLease(folder)
    device = BladeDevice()
    deadline = time.monotonic() + 35
    while True:
        try:
            lease.acquire()
        except DeviceBusy:
            logging.info("Desktop or boot player already running")
            return
        try:
            try:
                device.connect()
            except (OSError, RuntimeError):
                if time.monotonic() >= deadline:
                    raise
            else:
                logging.info("Playing intro (%d ms)", seq.duration)
                play(device, seq, resting_frame(folder))
                mark_played(folder)
                logging.info("Intro complete")
                return
        finally:
            try:
                device.close()
            finally:
                lease.release()
        time.sleep(0.5)


if __name__ == "__main__":
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(filename=ROOT / "logs" / "boot.log", level=logging.INFO,
                        format="%(asctime)s %(message)s")
    try:
        run()
    except Exception:
        logging.exception("Boot animation failed, desktop will retry")
        raise
