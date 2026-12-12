import QtQuick
import QtQuick.Controls
ComboBox {
    id: root
    implicitHeight: 40
    leftPadding: 12
    rightPadding: 34
    font.pixelSize: 11
    delegate: ItemDelegate {
        width: root.width
        height: 36
        highlighted: root.highlightedIndex === index
        contentItem: Text {
            text: root.textRole.length > 0 ? (modelData[root.textRole] || "") : String(modelData)
            color: Theme.text
            font.pixelSize: 11
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        background: Rectangle { radius: 7; color: highlighted ? Theme.hover : "transparent" }
    }
    indicator: LineIcon {
        kind: "chevron"
        ink: Theme.textMuted
        width: 14; height: 14
        rotation: root.popup.visible ? 180 : 0
        Behavior on rotation { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
        anchors.right: parent.right
        anchors.rightMargin: 11
        anchors.verticalCenter: parent.verticalCenter
    }
    contentItem: Text {
        text: root.displayText
        color: Theme.text
        font.pixelSize: 11
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
    background: Rectangle {
        radius: 9
        color: root.hovered || root.activeFocus ? Theme.hover : Theme.input
        border.width: 1
        border.color: root.activeFocus ? Theme.accent : Theme.border
    }
    popup: Popup {
        y: root.height + 4
        width: root.width
        implicitHeight: Math.min(contentItem.implicitHeight + 8, 280)
        padding: 4
        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: root.popup.visible ? root.delegateModel : null
            currentIndex: root.highlightedIndex
            ScrollIndicator.vertical: ScrollIndicator {}
        }
        background: Rectangle { radius: 10; color: Theme.panel; border.width: 1; border.color: Theme.border }
    }
}
