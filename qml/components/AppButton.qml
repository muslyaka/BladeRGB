import QtQuick
import QtQuick.Controls

Button {
    id: root
    property bool accent: false
    property bool danger: false
    property bool compact: false

    scale: down ? 0.975 : 1
    Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
    implicitHeight: compact ? 34 : 38
    leftPadding: compact ? 12 : 15
    rightPadding: compact ? 12 : 15

    background: Rectangle {
        radius: 11
        color: root.accent
            ? (root.down ? Theme.accentPressed : root.hovered ? Theme.accentHover : Theme.accent)
            : root.danger
                ? (root.hovered ? (Theme.light ? "#FCE8EC" : "#2A1D23") : (Theme.light ? "#FFF3F5" : "#211A1E"))
                : (root.hovered ? Theme.hover : Theme.input)
        border.width: 1
        border.color: root.accent
            ? Theme.accentHover
            : root.danger
                ? (Theme.light ? "#E8BAC5" : "#55303A")
                : Theme.border

        Rectangle {
            anchors.fill: parent
            anchors.margins: -3
            radius: 14
            color: "transparent"
            border.width: 3
            border.color: Theme.accentSoft
            opacity: root.accent && (root.hovered || root.visualFocus) ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 160 } }
        }
        Behavior on color { ColorAnimation { duration: 110 } }
    }

    contentItem: Text {
        text: root.text
        color: root.danger ? Theme.danger : root.accent ? "#FFFFFF" : Theme.text
        font.pixelSize: 11
        font.weight: Font.DemiBold
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
}
