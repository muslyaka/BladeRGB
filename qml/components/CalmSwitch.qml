import QtQuick
import QtQuick.Controls
Switch {
    id: root
    implicitWidth: 42
    implicitHeight: 24
    indicator: Rectangle {
        implicitWidth: 38
        implicitHeight: 22
        radius: 11
        color: root.checked ? Theme.accent : Theme.border
        Behavior on color { ColorAnimation { duration: 160 } }
        Rectangle {
            anchors.fill: parent
            anchors.margins: -3
            radius: 14
            color: "transparent"
            border.width: 3
            border.color: Theme.accentSoft
            opacity: root.checked ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 160 } }
        }
        border.width: 1
        border.color: root.checked ? Theme.accentHover : Theme.borderStrong
        Rectangle {
            width: 16
            height: 16
            radius: 8
            x: root.checked ? parent.width - width - 3 : 3
            anchors.verticalCenter: parent.verticalCenter
            color: root.checked ? "#FFFFFF" : Theme.textMuted
            Behavior on x { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
        }
    }
    contentItem: Item {}
}
