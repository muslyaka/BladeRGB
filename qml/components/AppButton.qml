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

    property string symbol: ""
    property real angle: 0
    property bool flipped: false
    readonly property color foreground: danger ? Theme.danger : accent ? "#FFFFFF" : Theme.text
    ToolTip.visible: hovered && symbol!=="" && text.length===0 && Accessible.name.length>0
    ToolTip.text: Accessible.name
    ToolTip.delay: 500
    contentItem: Item {
        implicitWidth: label.implicitWidth + (root.symbol ? (root.text ? 19 : 14) : 0)
        implicitHeight: Math.max(14,label.implicitHeight)
        Row {
            anchors.centerIn: parent
            spacing: 5
            LineIcon {
                visible: !!root.symbol
                width: 14; height: 14
                anchors.verticalCenter: parent.verticalCenter
                ink: root.foreground
                kind: root.symbol
                rotation: root.angle
                transform: Scale { origin.x: 7; xScale: root.flipped ? -1 : 1 }
            }
            Text {
                id: label
                visible: root.text.length>0
                text: root.text
                color: root.foreground
                font.pixelSize: 11
                font.weight: Font.DemiBold
                width: Math.max(0, Math.min(implicitWidth,root.availableWidth-(root.symbol ? 19 : 0)))
                elide: Text.ElideRight
            }
        }
    }
}
