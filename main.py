import json
import logging
import os
import sys
from pathlib import Path

from PySide6.QtCore import QTimer, QUrl, Qt, QPointF
from PySide6.QtGui import QAction, QColor, QFont, QIcon, QPainter, QPixmap, QPolygonF, QLinearGradient
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from app.controller import BladeController

BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
DATA_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
LOG_DIR = DATA_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "bladergb.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def build_icon():
    pix = QPixmap(64, 64)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#161C2B"))
    painter.drawRoundedRect(2, 2, 60, 60, 15, 15)
    gradient = QLinearGradient(14, 14, 48, 50)
    gradient.setColorAt(0, QColor("#41FFDC"))
    gradient.setColorAt(0.55, QColor("#55BAFF"))
    gradient.setColorAt(1, QColor("#B088FF"))
    painter.setBrush(gradient)
    for x in (9, 27):
        painter.drawPolygon(QPolygonF([QPointF(x, 49), QPointF(x+16, 15),
                                       QPointF(x+28, 15), QPointF(x+12, 49)]))
    painter.end()
    return QIcon(pix)


def main():
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    os.environ.setdefault("QSG_RENDER_LOOP", "threaded")

    app = QApplication(sys.argv)
    app.setApplicationName("BladeRGB")
    app.setOrganizationName("BladeRGB")
    app.setQuitOnLastWindowClosed(False)
    app_font = QFont("Segoe UI Variable")
    app_font.setPointSize(10)
    app.setFont(app_font)
    # BUNDLE_DIR points to the source folder or PyInstaller _MEIPASS.
    # The generated icon is used at runtime, so startup does not depend
    # on an external icon file being accessible.
    icon = build_icon()
    app.setWindowIcon(icon)

    controller = BladeController()

    # Restore the exact last scene, including unsaved slider/palette/reactive
    # adjustments. If there is no autosaved scene yet, fall back to the last
    # explicitly loaded named profile.
    restored_state = controller.settings.get("last_state")
    if not isinstance(restored_state, dict):
        last_profile = controller.settings.get("last_profile", "")
        if last_profile:
            try:
                restored_state = controller.profile_store.load(last_profile)
            except Exception:
                restored_state = None
    if isinstance(restored_state, dict):
        try:
            controller.apply_state(restored_state)
        except Exception:
            logging.exception("Failed to restore last lighting state")

    # Save only when the scene actually changes. Polling also covers future UI
    # controls without requiring a persistence hook in each setter.
    last_saved_fingerprint = {"value": None}

    def save_current_scene(force=False):
        try:
            state = controller.capture_state()
            fingerprint = json.dumps(
                state,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            if force or fingerprint != last_saved_fingerprint["value"]:
                controller.settings.set("last_state", state)
                last_saved_fingerprint["value"] = fingerprint
        except Exception:
            logging.exception("Failed to autosave lighting state")

    save_current_scene(force=True)
    autosave_timer = QTimer(app)
    autosave_timer.setInterval(300)
    autosave_timer.timeout.connect(save_current_scene)
    autosave_timer.start()

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("controller", controller)

    engine.rootContext().setContextProperty("shows", controller.library)
    qml_file = BUNDLE_DIR / "qml" / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_file)))
    if not engine.rootObjects():
        raise RuntimeError(f"Unable to load QML: {qml_file}")

    window = engine.rootObjects()[0]

    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("BladeRGB")
    menu = QMenu()
    show_action = QAction("Открыть BladeRGB", menu)
    toggle_action = QAction("Запустить / остановить подсветку", menu)
    blackout_action = QAction("Выключить подсветку", menu)
    quit_action = QAction("Выход", menu)
    menu.addAction(show_action)
    menu.addAction(toggle_action)
    menu.addAction(blackout_action)
    menu.addSeparator()
    menu.addAction(quit_action)
    tray.setContextMenu(menu)
    tray.show()

    def show_window():
        window.show()
        window.raise_()
        window.requestActivate()

    def hide_window():
        window.hide()

    def quit_app():
        save_current_scene(force=True)
        controller.shutdown()
        tray.hide()
        app.quit()

    if not getattr(sys, "frozen", False):
        request = DATA_DIR / "config" / f"update-{os.getpid()}.tmp"
        request.unlink(missing_ok=True)

        def check_for_update():
            if not request.exists():
                return
            request.unlink(missing_ok=True)
            if window.property("pendingAnimation"):
                show_window()
                controller.toast.emit("Обновление приостановлено", "Завершите запись и сохраните анимацию.")
                return
            quit_app()

        update_timer = QTimer(app)
        update_timer.setInterval(750)
        update_timer.timeout.connect(check_for_update)
        update_timer.start()

    show_action.triggered.connect(show_window)
    toggle_action.triggered.connect(controller.toggleEngine)
    blackout_action.triggered.connect(controller.blackout)
    quit_action.triggered.connect(quit_app)
    controller.requestShowWindow.connect(show_window)
    controller.requestHideWindow.connect(hide_window)
    controller.requestQuit.connect(quit_app)
    app.aboutToQuit.connect(lambda: save_current_scene(force=True))

    def tray_activated(reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            show_window()

    tray.activated.connect(tray_activated)

    if "--minimized" in sys.argv:
        window.hide()

    code = app.exec()
    save_current_scene(force=True)
    controller.shutdown()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
