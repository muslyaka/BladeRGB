import QtQuick
import QtQuick.Controls
Button {
    id: root
    property bool selected: false
    property string glyph: "•"
    implicitWidth: contentItem.implicitWidth + 15
    implicitHeight: 44
    background: Rectangle {
        radius: 12
        border.color: root.selected ? Theme.accent : "transparent"
        Behavior on border.color { ColorAnimation { duration: 160 } }
        Behavior on color { ColorAnimation { duration: 160 } }
        color: root.selected ? Theme.accentSoft : root.hovered ? Theme.hover : "transparent"
        Rectangle {
            opacity: root.selected ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 150 } }
            Rectangle {
                anchors.fill: parent
                anchors.margins: -4
                radius: 6
                color: Theme.accentSoft
            }
            width: parent.width - 28
            height: 2
            radius: 1
            color: Theme.accentLight
            anchors.bottom: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
        }
    }
    contentItem: Row {
        spacing: 10
        leftPadding: 8
        Text { width: 20; text: root.glyph; color: root.selected ? Theme.accentLight : Theme.textSubtle; font.pixelSize: 14; anchors.verticalCenter: parent.verticalCenter; horizontalAlignment: Text.AlignHCenter }
        Text { text: root.text; color: root.selected ? Theme.text : Theme.textMuted; font.pixelSize: 12; font.weight: root.selected ? Font.DemiBold : Font.Normal; anchors.verticalCenter: parent.verticalCenter }
    }
}
