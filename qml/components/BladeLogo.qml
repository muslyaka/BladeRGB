import QtQuick
import QtQuick.Window

Row {
    id: logo
    property color cycle: "#FF495C"
    readonly property color ink: controller.logoRgbw ? cycle : Theme.accentLight
    readonly property bool outline: controller.logoRgbw && Theme.light
    readonly property var host: Window.window

    SequentialAnimation on cycle {
        running: controller.logoRgbw && logo.visible && !!logo.host
                 && logo.host.visible && logo.host.visibility !== Window.Minimized
        loops: Animation.Infinite
        ColorAnimation { from: "#FF495C"; to: "#31E89C"; duration: 1800; easing.type: Easing.InOutSine }
        ColorAnimation { to: "#498AFF"; duration: 1800; easing.type: Easing.InOutSine }
        ColorAnimation { to: "#FFFFFF"; duration: 1800; easing.type: Easing.InOutSine }
        ColorAnimation { to: "#FF495C"; duration: 1800; easing.type: Easing.InOutSine }
    }

    Text {
        text: "〃"; color: logo.ink; font.bold: true; font.pixelSize: 23
        style: logo.outline ? Text.Outline : Text.Normal
        styleColor: "#80405268"
    }
    Text { text: "Blade"; color: Theme.text; font.pixelSize: 21; font.bold: true }
    Text {
        text: "RGB"; color: logo.ink; font.pixelSize: 21; font.bold: true
        style: logo.outline ? Text.Outline : Text.Normal
        styleColor: "#80405268"
    }
}
