import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Window

Rectangle {
    id: bar
    required property var host
    required property string page
    signal navigate(string destination)
    readonly property bool maximized: host.visibility === Window.Maximized
    readonly property color logoInk: brand.ink
    implicitHeight: 70
    color: Theme.sidebar

    function toggleSize() {
        if (maximized) host.showNormal()
        else host.showMaximized()
    }

    Rectangle { height: 1; width: parent.width; anchors.bottom: parent.bottom; color: Theme.border }
    MouseArea {
        anchors.fill: parent
        property point origin
        onPressed: function(mouse) { origin = Qt.point(mouse.x,mouse.y) }
        onPositionChanged: function(mouse) {
            if (pressed && Math.hypot(mouse.x-origin.x,mouse.y-origin.y) >= Qt.styleHints.startDragDistance)
                bar.host.startSystemMove()
        }
        onDoubleClicked: bar.toggleSize()
    }

    component CaptionButton: AbstractButton {
        id: control
        required property int actionIndex
        implicitWidth: 38
        implicitHeight: 34
        hoverEnabled: true
        Accessible.name: text
        ToolTip.visible: hovered && !down
        ToolTip.delay: 550
        ToolTip.text: text
        readonly property color ink: actionIndex===2 && hovered ? "white" :
                                     hovered ? Theme.accentLight : Theme.textSecondary
        background: Rectangle {
            radius: 10
            color: control.down ? (control.actionIndex===2 ? "#C32E49" : Theme.accentPressed)
                  : control.hovered ? (control.actionIndex===2 ? "#E34058" : Theme.accentSoft)
                  : "transparent"
            border.color: control.visualFocus ? Theme.accent : "transparent"
            Behavior on color { ColorAnimation { duration: 120 } }
        }
        contentItem: Item {
            Rectangle {
                visible: control.actionIndex===0
                anchors.centerIn: parent
                width: 12; height: 1.5; radius: 1; color: control.ink
            }
            Item {
                visible: control.actionIndex===1
                anchors.centerIn: parent
                width: 13; height: 13
                Rectangle {
                    visible: bar.maximized
                    anchors.top: parent.top; anchors.right: parent.right
                    width: 10; height: 10; radius: 2
                    color: "transparent"; border.color: control.ink
                }
                Rectangle {
                    anchors.left: parent.left; anchors.bottom: parent.bottom
                    width: bar.maximized ? 10 : 12; height: width; radius: 2
                    color: bar.maximized ? control.background.color : "transparent"
                    border.color: control.ink
                }
            }
            Repeater {
                model: control.actionIndex===2 ? 2 : 0
                Rectangle {
                    required property int index
                    anchors.centerIn: parent
                    width: 15; height: 1.5; radius: 1
                    rotation: index ? 45 : -45
                    color: control.ink
                }
            }
        }
    }

    RowLayout {
        id: row
        anchors.fill: parent
        anchors.leftMargin: 16
        anchors.rightMargin: 10
        spacing: bar.width < 1160 ? 3 : 6
        BladeLogo { id: brand; Layout.rightMargin: 10 }
        NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Обзор"; glyph: "○"; selected: bar.page === "dashboard"; onClicked: bar.navigate("dashboard") }
        NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Покраска"; glyph: "✦"; selected: bar.page === "studio"; onClicked: bar.navigate("studio") }
        NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Слои"; glyph: "≡"; selected: bar.page === "layers"; onClicked: bar.navigate("layers") }
        NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Анимация"; glyph: "◇"; selected: bar.page === "animator"; onClicked: bar.navigate("animator") }
        NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Профили"; glyph: "◎"; selected: bar.page === "profiles"; onClicked: bar.navigate("profiles") }
        NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Настройки"; glyph: "⚙"; selected: bar.page === "settings"; onClicked: bar.navigate("settings") }
        Item { Layout.preferredWidth: bar.width>1200 ? 34 : 8 }
        Rectangle { width: 7; height: 7; radius: 4; color: controller.running ? Theme.success : Theme.textSubtle }
        Column {
            visible: bar.width>=1270
            Text { text: "ARDOR BLADE"; color: Theme.text; font.pixelSize: 10; font.bold: true }
            Text { text: controller.statusText + (controller.running ? "  ·  " + controller.actualFps.toFixed(0) + " FPS" : ""); color: Theme.textMuted; font.pixelSize: 9 }
        }
        Rectangle { Layout.leftMargin: 7; Layout.rightMargin: 5; width: 1; height: 24; color: Theme.borderStrong }
        CaptionButton { actionIndex: 0; text: "Свернуть"; onClicked: bar.host.showMinimized() }
        CaptionButton { actionIndex: 1; text: bar.maximized ? "Восстановить" : "Развернуть"; onClicked: bar.toggleSize() }
        CaptionButton { objectName: "closeButton"; actionIndex: 2; text: "Закрыть"; onClicked: bar.host.close() }
    }
}
