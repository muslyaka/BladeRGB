"""Timed key lighting, shared by the offline preview and the HID renderer."""
import json
import math
import threading
import time

from blade.layout import KEY_GEOMETRY
from .colors import hex_to_rgb, mix, multiply

BLACK = (0, 0, 0)


def step(keys, at, length, color, gap=0, effect=0, attack=60, fade=220):
    return dict(keys=list(keys), at=at, length=length, color=color, gap=gap,
                effect=effect, attack=attack, fade=fade, level=100, order=int(gap > 0))


def factory():
    letters = sorted("QWERTYUIOPASDFGHJKLZXCVBNM", key=lambda k: KEY_GEOMETRY[k][0])
    return [
        dict(name="Запуск клавиатуры", start=True, loop=False, hot=0, dark=True, tail=1000, steps=[
            step(["ESC"], 300, 600, "#57F9EE", attack=250),
            step([f"F{i}" for i in range(1, 13)], 800, 700, "#37DAFF", 75),
            step("1234567890", 1200, 850, "#588CFF", 90),
            step(letters, 1550, 850, "#AA70FF", 45),
            step(KEY_GEOMETRY, 3000, 1000, "#78DFFF", effect=1, attack=0, fade=0),
        ]),
        dict(name="Ледяная волна", start=False, loop=True, hot=0, dark=False, tail=0,
             steps=[step(sorted(KEY_GEOMETRY, key=lambda k: KEY_GEOMETRY[k][0]),
                         0, 760, "#26EACC", 18, attack=150, fade=560)]),
        dict(name="Пульс WASD", start=False, loop=True, hot=0, dark=False, tail=0,
             steps=[step("WASD", 0, 1500, "#FF568C", effect=1, attack=0, fade=0)])]


def number(value, low=0, high=600000):
    value = int(value)
    if not low <= value <= high:
        raise ValueError("Проверьте диапазон параметров")
    return value


class Sequence:
    def __init__(self, data):
        self.dark = bool(data["dark"])
        self.loop = bool(data["loop"])
        self.tail = number(data["tail"], 0, 10000)
        self.duration = 0
        self.clips = []
        for item in data["steps"]:
            keys = list(item["keys"])
            if not keys or any(k not in KEY_GEOMETRY for k in keys):
                raise ValueError("Выберите клавиши для каждого шага")
            order = number(item["order"], 0, 3)
            if not order:
                keys = list(dict.fromkeys(keys))
            if order == 2:
                keys.reverse()
            if order == 3:
                keys += keys[-2::-1]
            gap = number(item["gap"], 0, 10000) if order else 0
            length = number(item["length"], 1)
            at = number(item["at"])
            spans = tuple((key, at + i * gap) for i, key in enumerate(keys))
            self.duration = max(self.duration, spans[-1][1] + length)
            self.clips.append((spans, length, hex_to_rgb(item["color"]),
                               number(item["level"], 0, 100) / 100,
                               number(item["attack"]), number(item["fade"]),
                               number(item["effect"], 0, 3)))
        if not self.clips:
            raise ValueError("Добавьте хотя бы один шаг")
        self.duration += self.tail

    def draw(self, base, ms):
        if self.loop:
            ms %= self.duration
        if ms >= self.duration or ms < 0:
            return base
        weight = min(1, (self.duration - ms) / self.tail) if self.tail else 1
        frame = {k: BLACK for k in base} if self.dark else dict(base)
        for spans, length, color, level, attack, fade, effect in self.clips:
            for key, start in spans:
                t = ms - start
                if not 0 <= t < length:
                    continue
                alpha = min(1, t / attack if attack else 1,
                            (length - t) / fade if fade else 1)
                if effect == 1:
                    alpha *= math.sin(math.pi * t / length) ** 2
                elif effect == 2:
                    alpha *= (t % 300 < 150)
                elif effect == 3:
                    alpha *= 1 - t / length
                frame[key] = mix(frame.get(key, BLACK), multiply(color, level), alpha)
        if weight < 1:
            return {k: mix(base.get(k, BLACK), v, weight) for k, v in frame.items()}
        return frame


class Player:
    def __init__(self):
        self.lock = threading.Lock()
        self.active = {}

    def play(self, name, sequence, toggle=False):
        with self.lock:
            old = self.active.pop(name, None)
            if not (toggle and old):
                self.active[name] = (sequence, time.perf_counter())

    def stop(self, name=None):
        with self.lock:
            if name is None:
                self.active.clear()
            else:
                self.active.pop(name, None)

    def names(self):
        with self.lock:
            return list(self.active)

    def render(self, frame, now):
        with self.lock:
            for name, (seq, start) in list(self.active.items()):
                ms = max(0, (now - start) * 1000)
                if not seq.loop and ms >= seq.duration:
                    del self.active[name]
                else:
                    frame = seq.draw(frame, ms)
        return frame


def validate(items):
    if not isinstance(items, list):
        raise ValueError("Нужен список анимаций")
    names, hotkeys = set(), set()
    for item in items:
        name = item["name"].strip()
        if not name or name in names:
            raise ValueError("Укажите уникальное название")
        item["name"] = name
        names.add(name)
        hot = number(item["hot"], 0, 12)
        if hot and hot in hotkeys:
            raise ValueError("Эта комбинация уже назначена")
        hotkeys.add(hot)
        Sequence(item)
    if sum(bool(item["start"]) for item in items) > 1:
        raise ValueError("Выберите одну стартовую анимацию")
    return items


def save(path, items):
    validate(items)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
