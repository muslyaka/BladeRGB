import QtQuick
import QtQuick.Window

Item {
    id: edges
    required property var host
    visible: host.visibility !== Window.Maximized && host.visibility !== Window.FullScreen
    z: 100
    readonly property int grip: 6
    readonly property int corner: 12
    Rectangle {
        anchors.fill: parent
        color: "transparent"
        border.color: Theme.borderStrong
    }
    Repeater {
        model: [Qt.LeftEdge, Qt.RightEdge, Qt.TopEdge, Qt.BottomEdge,
                Qt.TopEdge | Qt.LeftEdge, Qt.TopEdge | Qt.RightEdge,
                Qt.BottomEdge | Qt.LeftEdge, Qt.BottomEdge | Qt.RightEdge]
        MouseArea {
            required property int modelData
            readonly property bool side: !!(modelData & (Qt.LeftEdge | Qt.RightEdge))
            readonly property bool endEdge: !!(modelData & (Qt.TopEdge | Qt.BottomEdge))
            readonly property bool diagonal: side && endEdge
            width: diagonal ? edges.corner : side ? edges.grip : edges.width - 2*edges.corner
            height: diagonal ? edges.corner : endEdge ? edges.grip : edges.height - 2*edges.corner
            x: !side ? edges.corner : (modelData & Qt.LeftEdge) ? 0 : edges.width-width
            y: !endEdge ? edges.corner : (modelData & Qt.TopEdge) ? 0 : edges.height-height
            cursorShape: !diagonal ? (side ? Qt.SizeHorCursor : Qt.SizeVerCursor)
                         : ((modelData === (Qt.TopEdge | Qt.LeftEdge) ||
                             modelData === (Qt.BottomEdge | Qt.RightEdge)) ? Qt.SizeFDiagCursor : Qt.SizeBDiagCursor)
            onPressed: edges.host.startSystemResize(modelData)
        }
    }
}
