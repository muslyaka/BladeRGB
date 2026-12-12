import json
import time
from PySide6.QtCore import QObject, Signal, Slot, QEvent, Qt
from PySide6.QtWidgets import QApplication

from blade.layout import KEY_GEOMETRY
from engine.colors import rgb_to_hex, hex_to_rgb
from engine.reactive import VK_MAP
from engine.sequences import Sequence, factory, validate, save, step


class Library(QObject):
    recorded = Signal(str)
    changed = Signal()

    def __init__(self, owner, path):
        super().__init__(owner)
        self.owner = owner
        self.path = path
        self.player = owner.renderer.player
        self.preview = None
        self.pending = True
        self.capture = False
        self.last_names = []
        self.shortcut_error = None
        self.failure = ""
        try:
            self.items = validate(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else factory()
        except Exception as exc:
            self.items = []
            self.failure = str(exc)
        self.register()

    def register(self):
        self.owner._hotkeys.custom = {
            100 + a["hot"]: (f'Ctrl+Shift+F{a["hot"]}', 0x4006, 0x6F + a["hot"], "seq:" + a["name"])
            for a in self.items if a["hot"]
        }

    def startup(self):
        if self.pending:
            self.pending = False
            for a in self.items:
                if a["start"]:
                    self.player.play(a["name"], Sequence(a))

    def poll(self):
        error = self.owner._hotkeys.error
        if error and error != self.shortcut_error:
            self.owner.toast.emit("Горячие клавиши", error)
        self.shortcut_error = error
        names = self.player.names()
        if names != self.last_names:
            self.last_names = names
            self.changed.emit()

    @Slot(result="QStringList")
    def active(self):
        return self.player.names()

    @Slot(result=str)
    def read(self):
        return json.dumps(self.items)

    @Slot(result=str)
    def templates(self):
        return json.dumps(factory())

    @Slot(str, result=bool)
    def write(self, raw):
        try:
            if self.failure:
                raise ValueError("Ошибка чтения animations.json: " + self.failure)
            items = json.loads(raw)
            save(self.path, items)
            old = self.owner._hotkeys.custom
            for item in self.items:
                if item not in items:
                    self.player.stop(item["name"])
            self.items = items
            self.register()
            if old != self.owner._hotkeys.custom and self.owner._hotkeys.enabled:
                self.owner._hotkeys.restart()
            self.owner.toast.emit("Анимации", "Библиотека сохранена")
            return True
        except Exception as exc:
            self.owner.toast.emit("Не удалось сохранить", str(exc))
            return False

    @Slot(str)
    def toggle(self, name):
        for item in self.items:
            if item["name"] == name:
                if not self.owner.running:
                    self.owner.toast.emit("Анимации", "Включите RGB или используйте предпросмотр")
                    return
                self.player.play(name, Sequence(item), toggle=True)
                self.poll()
                break

    @Slot(str, result=int)
    def prepare(self, raw):
        try:
            self.preview = Sequence(json.loads(raw))
            return self.preview.duration
        except Exception as exc:
            self.owner.toast.emit("Предпросмотр", str(exc))
            return 0

    @Slot(int, result="QVariantMap")
    def sample(self, ms):
        if not self.preview:
            return {}
        base = {k: (17, 21, 31) for k in KEY_GEOMETRY}
        frame = self.preview.draw(base, ms)
        return {k: rgb_to_hex(v) for k, v in frame.items()}

    @Slot(bool, str, int)
    def record(self, enabled, color, grid):
        if enabled and not self.capture:
            self.capture = True
            self.color = rgb_to_hex(hex_to_rgb(color))
            self.grid = grid
            self.down = {}
            self.notes = []
            self.origin = None
            QApplication.instance().installEventFilter(self)
        elif not enabled and self.capture:
            self.capture = False
            QApplication.instance().removeEventFilter(self)
            for name in list(self.down):
                self.finish(name)
            self.recorded.emit(json.dumps(sorted(self.notes, key=lambda x: x["at"])))

    def finish(self, name):
        began, at = self.down.pop(name)
        duration = max(50, round((time.perf_counter() - began) * 1000))
        self.notes.append(step([name], at, min(duration + 120, 600000),
                               self.color, attack=0, fade=120))

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.Type.ApplicationDeactivate:
            self.record(False, "", 0)
        if kind not in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            return False
        if event.isAutoRepeat():
            return True
        if event.key() == Qt.Key.Key_Escape:
            self.record(False, "", 0)
            return True
        name = VK_MAP.get(event.nativeVirtualKey())
        if name not in KEY_GEOMETRY:
            return False
        if kind == QEvent.Type.KeyPress and name not in self.down:
            now = time.perf_counter()
            if self.origin is None:
                self.origin = now
            at = round((now - self.origin) * 1000)
            if at > 599000 or len(self.notes) >= 500:
                self.record(False, "", 0)
                return True
            if self.grid:
                at = round(at / self.grid) * self.grid
            self.down[name] = (now, at)
        elif kind == QEvent.Type.KeyRelease and name in self.down:
            self.finish(name)
        return True
