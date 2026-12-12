"""One shot, no Qt, hotkeys or input polling. Run by the optional boot task."""
import json
import logging
import time
from pathlib import Path

from boot_guard import DeviceBusy, DeviceLease, mark_played, desktop_waiting
from blade.layout import KEY_OFFSETS
from engine.colors import hex_to_rgb
from engine.renderer import Renderer
from engine.sequences import Sequence, factory

ROOT = Path(__file__).resolve().parent


def read_intro(folder):
    path = folder / "animations.json"
    items = json.loads(path.read_text(encoding="utf-8")) if path.exists() else factory()
    item = next((a for a in items if a.get("start")), None)
    if not item:
        return None
    return Sequence(dict(item, loop=False))


def boot_renderer(folder):
    renderer = Renderer(None)
    renderer.reactive_enabled = False
    try:
        settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
        scene = settings["last_state"]
        effect = scene["effect"]
        # No interactive desktop, microphone or keyboard input before login.
        renderer.set_effect("Static" if effect.startswith("Screen") else effect)
        renderer._previous_colors = None
        renderer.set_palette([hex_to_rgb(c) for c in scene["palette"]])
        renderer.update_params(**scene.get("params", {}))
        renderer.set_animation(scene.get("animation") or {})
        layers = [layer for layer in scene.get("layers", [])
                  if layer.get("type") not in ("Audio", "Reactive")
                  and not str(layer.get("source", "")).startswith("Screen")]
        renderer.set_layers(layers)
        paint = scene.get("paint", {})
        renderer.overlay_enabled = bool(paint.get("enabled", True))
        renderer.set_param("overlay_opacity", paint.get("opacity", 1.0))
        renderer.overlay_key_colors = {
            k: hex_to_rgb(c) for k, c in paint.get("colors", {}).items() if k in KEY_OFFSETS
        }
        renderer.overlay_keys = set(renderer.overlay_key_colors)
        logging.info("Restored %s, %d layers, %d painted keys",
                     effect, len(layers), len(renderer.overlay_keys))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        logging.exception("No usable saved scene, staying dark until login")
        return None
    return renderer


def play(device, sequence, base, clock=time.perf_counter, sleep=time.sleep,
         *, waiting=lambda: True, deadline=0):
    device.enable_manual_mode()
    start = clock()
    while True:
        now = clock()
        elapsed = (now - start) * 1000
        current = base(now) if callable(base) else base
        if elapsed >= sequence.duration:
            device.send_colors(current)
            if now >= deadline or waiting():
                return current
        else:
            device.send_colors(sequence.draw(current, elapsed))
        sleep(max(0, 1 / 40 - (clock() - now)))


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
    finish_by = time.perf_counter() + 108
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
                renderer = boot_renderer(folder)
                def scene(now):
                    return renderer.render_frame(now, desktop=False)

                base = scene if renderer else {key: (0, 0, 0) for key in KEY_OFFSETS}
                frame = play(device, seq, base, waiting=lambda: desktop_waiting(folder),
                             deadline=finish_by if renderer else 0)
                mark_played(folder, frame)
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
