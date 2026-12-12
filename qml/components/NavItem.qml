import QtQuick
import QtQuick.Controls

Button {
    id: root
    property bool selected: false
    required property string glyph
    hoverEnabled: true
    implicitWidth: contentItem.implicitWidth + 15
    implicitHeight: 44

    // Keep RGB fixed through the fade, including when the pointer reverses.
    property real highlight: selected ? 1 : down ? 0.85 : hovered ? 0.55 : 0
    Behavior on highlight {
        NumberAnimation { duration: root.down ? 75 : 180; easing.type: Easing.OutCubic }
    }
    property real selection: selected ? 1 : 0
    Behavior on selection {
        NumberAnimation { duration: 200; easing.type: Easing.InOutCubic }
    }

    background: Item {
        Rectangle {
            anchors.fill: parent
            radius: 12
            color: Theme.accentSoft
            opacity: root.highlight
        }
        Rectangle {
            anchors.fill: parent
            radius: 12
            color: "transparent"
            border.color: Theme.accent
            opacity: root.selection
        }
        Rectangle {
            opacity: root.selection
            width: (parent.width - 28) * (0.65 + 0.35 * root.selection)
            height: 2
            radius: 1
            color: Theme.accentLight
            anchors.bottom: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            Rectangle {
                anchors.fill: parent
                anchors.margins: -4
                radius: 6
                color: Theme.accentSoft
            }
        }
    }
    contentItem: Row {
        spacing: 10
        leftPadding: 8
        Item {
            width: 20
            height: 18
            anchors.verticalCenter: parent.verticalCenter
            LineIcon {
                anchors.centerIn: parent
                kind: root.glyph
                active: root.hovered
                ink: root.selected || root.hovered ? Theme.accentLight : Theme.textSubtle
                Behavior on ink { ColorAnimation { duration: 150; easing.type: Easing.OutCubic } }
            }
        }
        Text {
            text: root.text
            color: root.selected || root.hovered ? Theme.text : Theme.textMuted
            font.pixelSize: 12
            font.weight: root.selected ? Font.DemiBold : Font.Normal
            anchors.verticalCenter: parent.verticalCenter
            Behavior on color { ColorAnimation { duration: 150; easing.type: Easing.OutCubic } }
        }
    }
}
