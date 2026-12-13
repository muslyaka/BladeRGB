"""Optional offscreen smoke test. No keyboard or real user settings required."""
import os
import tempfile
from pathlib import Path
from types import SimpleNamespace


def main():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    os.environ["QT_QUICK_CONTROLS_STYLE"] = "Basic"
    from PySide6.QtCore import QObject, QUrl, QTimer, qInstallMessageHandler, QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtCore import QPoint
    from PySide6.QtTest import QTest
    from PySide6.QtQuick import QQuickItem
    import json
    from PySide6.QtQml import QQmlApplicationEngine, QQmlPropertyMap
    from PySide6.QtWidgets import QApplication
    from app.sequences import Library
    from blade.layout import KEY_GEOMETRY
    from engine.sequences import Player
    from engine.renderer import DEFAULT_PARAMS
    from engine.effect_config import EFFECT_PARAMETER_SCHEMA, DESCRIPTIONS, controls

    app = QApplication([])
    warnings = []

    def report(level, context, message):
        print(message)
        if "file:" in message:
            warnings.append(message)

    qInstallMessageHandler(report)
    owner = QObject()
    owner.renderer = SimpleNamespace(player=Player())
    owner._hotkeys = SimpleNamespace(enabled=False)
    controller = QQmlPropertyMap()
    for key, value in dict(theme="dark", connected=False, effectName="Wave",
                           params=DEFAULT_PARAMS, palette=["#ff0000","#1122ff"]*8,
                           overviewEffects=[dict(value=n,label=n,group=g,description=d,controls=controls(n))
                                            for n,(g,d) in DESCRIPTIONS.items()],
                           effectItems=[{"label":"Wave","value":"Wave"}],
                           effectParameterItems=EFFECT_PARAMETER_SCHEMA["Wave"],
                           presetItems=[], palettePresetItems=[], savedPalettes={}, running=False, actualFps=0, statusText="READY", logoRgbw=False, accentColor="#41cdbe", paintedColors={},
                           frameColors={}, keyboardLayout=[
                               dict(name=n,x=x,y=y,w=w,h=h)
                               for n,(x,y,w,h) in KEY_GEOMETRY.items()]).items():
        controller.insert(key, value)
    with tempfile.TemporaryDirectory() as folder:
        shows = Library(owner, Path(folder) / "test.json")
        shows.startup()
        assert shows.active() == ["Запуск клавиатуры"]
        shows.player.stop()
        shows.startup()
        assert not shows.active()

        captured = []
        shows.recorded.connect(captured.append)
        shows.record(True, "#33ccff", 0)
        for kind in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            event = QKeyEvent(kind, Qt.Key.Key_W, Qt.KeyboardModifier.NoModifier,
                              17, 87, 0, "w")
            app.sendEvent(owner, event)
        shows.record(False, "", 0)
        notes = json.loads(captured[0])
        assert len(notes) == 1 and notes[0]["keys"] == ["W"]
        assert notes[0]["at"] == 0 and notes[0]["length"] >= 170
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("controller", controller)
        engine.rootContext().setContextProperty("shows", shows)
        url = QUrl.fromLocalFile(str(Path(__file__).resolve().parent / "qml" / "Test.qml"))
        engine.loadData(b'''import QtQuick
import QtQuick.Controls
import "pages"
import "components"
ApplicationWindow {
    width: 1080
    height: 700
    visible: true
    id: win
    flags: Qt.Window | Qt.FramelessWindowHint | Qt.WindowSystemMenuHint | Qt.WindowMinMaxButtonsHint | Qt.WindowCloseButtonHint
    WindowBar { id: bar; host: win; width: parent.width; page: "animator" }
    readonly property color ink: bar.logoInk
    PaletteEditor {
        id: paletteTest
        backend: QtObject {
            property var palette: ["#ff0000","#0000ff"]
            property var savedPalettes: ({})
            function replacePalette(list) { palette=list }
        }
    }
    Dashboard {
        id: overview
        anchors.fill: parent
        anchors.topMargin: 70
        visible: false
    }
    ShowStudio { id: studio; anchors.fill: parent; anchors.topMargin: 70 }
    WindowEdges { anchors.fill: parent; host: win }
    Component.onCompleted: Qt.callLater(function() {
        overview.visible=true
        paletteTest.begin()
        paletteTest.generate(0)
        if (paletteTest.colors.length!==8 || paletteTest.colors[0]!=="#ff0000") throw Error("gradient")
        paletteTest.swap(1)
        paletteTest.generate(1)
        if (paletteTest.colors.length!==8) throw Error("spectrum")
        paletteTest.close()
        studio.loadRow(0)
        studio.add(false)
        studio.pick("W")
        studio.pick("A")
        studio.pick("W")
        if (studio.currentStep.keys.join("") !== "WAW") throw Error("lost repeat")
        studio.pick("W",true)
        if (studio.currentStep.keys.join("") !== "WA") throw Error("right click")
        studio.undo(false)
        studio.removeOccurrence(1)
        if (studio.currentStep.keys.join("") !== "WW") throw Error("wrong occurrence")
        studio.moveStep(5,4)
        if (studio.pos!==4 || studio.currentStep.at!==3000 || studio.doc.steps[5].at!==3700)
            throw Error("bad move: "+[studio.pos,studio.currentStep.at,studio.doc.steps[5].at])
        studio.undo(false)
        if (studio.pos!==5 || studio.currentStep.at!==4000) throw Error("bad undo")
        studio.loadRow(0)
        studio.play()
    })
}''', url)
        assert engine.rootObjects(), "Studio failed to load"
        logo = engine.rootObjects()[0]
        controller.insert("theme", "light")
        QTest.qWait(100)
        tabs = [item for item in logo.findChildren(QQuickItem)
                if item.metaObject().indexOfProperty("highlight") >= 0
                and item.metaObject().indexOfProperty("selection") >= 0
                and item.isVisible() and not item.property("selected")]
        assert len(tabs) >= 2
        def hover(tab):
            center = tab.mapToScene(tab.boundingRect().center())
            QTest.mouseMove(logo, QPoint(round(center.x()), round(center.y())))
            QTest.qWait(75)
        hover(tabs[0])
        assert 0 < tabs[0].property("highlight") <= 0.56
        hover(tabs[1])
        QTest.qWait(200)
        assert tabs[0].property("highlight") == 0
        assert abs(tabs[1].property("highlight") - 0.55) < 0.01
        controller.insert("theme", "dark")
        QTest.qWait(50)
        initial = logo.property("ink")
        controller.insert("logoRgbw", True)
        samples = []
        QTimer.singleShot(90, lambda: samples.append(logo.property("ink")))
        QTimer.singleShot(290, lambda: samples.append(logo.property("ink")))
        QTimer.singleShot(350, app.quit)
        app.exec()
        assert len(samples) == 2 and samples[0] != samples[1]
        controller.insert("logoRgbw", False)
        assert logo.property("ink") == initial
        assert shows.preview and shows.preview.duration == 5000
        for name in DESCRIPTIONS:
            controller.insert("effectName",name)
            QTest.qWait(20)
        assert not warnings, warnings[:3]


if __name__ == "__main__":
    main()
