import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "pages"

ApplicationWindow {
    id: win
    visible: true
    width: 1360
    height: 840
    minimumWidth: 1080
    minimumHeight: 700
    title: "BladeRGB"
    color: Theme.background

    readonly property bool pendingAnimation: !!editor.item && (editor.item.dirty || editor.item.recording)
    property string page: "dashboard"
    property string toastTitle: ""
    property string toastText: ""

    onClosing: function(close) {
        close.accepted = false
        if (controller.closeToTray) controller.hideWindow()
        else controller.quitApp()
    }

    Rectangle {
        anchors.fill: parent
        color: Theme.background
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0; color: Theme.accentSoft }
                GradientStop { position: 0.7; color: "transparent" }
                GradientStop { position: 1; color: Theme.light ? "#087061ED" : "#187061ED" }
            }
        }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 70
            color: Theme.sidebar
            Rectangle { height: 1; width: parent.width; anchors.bottom: parent.bottom; color: Theme.border }
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 22
                anchors.rightMargin: 22
                spacing: 6
                Row {
                    Layout.rightMargin: 16
                    Text { text: "〃"; color: Theme.accentLight; font.bold: true; font.pixelSize: 23 }
                    Text { text: "Blade"; color: Theme.text; font.pixelSize: 21; font.bold: true }
                    Text { text: "RGB"; color: Theme.accentLight; font.pixelSize: 21; font.bold: true }
                }
                NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Обзор"; glyph: "○"; selected: win.page === "dashboard"; onClicked: win.page = "dashboard" }
                NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Покраска"; glyph: "✦"; selected: win.page === "studio"; onClicked: win.page = "studio" }
                NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Слои"; glyph: "≡"; selected: win.page === "layers"; onClicked: win.page = "layers" }
                NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Анимация"; glyph: "◇"; selected: win.page === "animator"; onClicked: win.page = "animator" }
                NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Профили"; glyph: "◎"; selected: win.page === "profiles"; onClicked: win.page = "profiles" }
                NavItem { Layout.fillWidth: true; Layout.minimumWidth: implicitWidth; text: "Настройки"; glyph: "⚙"; selected: win.page === "settings"; onClicked: win.page = "settings" }
                Rectangle { Layout.leftMargin: 12; width: 7; height: 7; radius: 4; color: controller.running ? Theme.success : Theme.textSubtle }
                Column {
                    visible: win.width > 1160
                    Text { text: "ARDOR BLADE"; color: Theme.text; font.pixelSize: 10; font.bold: true }
                    Text { text: controller.statusText + (controller.running ? "  ·  " + controller.actualFps.toFixed(0) + " FPS" : ""); color: Theme.textMuted; font.pixelSize: 9 }
                }
            }
        }

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Loader {
                id: editor
                anchors.fill: parent
                anchors.margins: 18
                visible: win.page === "animator"
                active: false
                onVisibleChanged: if (visible) active = true
                sourceComponent: animator
            }
            Loader {
                id: pages
                visible: win.page !== "animator"
                active: visible
                anchors.fill: parent
                anchors.leftMargin: 28
                anchors.rightMargin: 28
                anchors.topMargin: 24
                anchors.bottomMargin: 24
                onLoaded: reveal.restart()
                NumberAnimation {
                    id: reveal
                    target: pages
                    property: "opacity"
                    from: 0.55
                    to: 1
                    duration: 175
                    easing.type: Easing.OutCubic
                }
                sourceComponent: win.page === "dashboard" ? dashboard : win.page === "studio" ? studio : win.page === "layers" ? layers : win.page === "profiles" ? profiles : settings
            }
        }
    }

    Component { id: dashboard; Dashboard {} }
    Component { id: studio; Studio {} }
    Component { id: layers; Layers {} }
    Component { id: animator; ShowStudio {} }
    Component { id: profiles; Profiles {} }
    Component { id: settings; Settings {} }

    Rectangle {
        id: toast
        width: Math.min(400, parent.width - 40)
        height: toastColumn.implicitHeight + 26
        radius: 12
        color: Theme.panel
        border.width: 1
        border.color: Theme.border
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 18
        opacity: 0
        visible: opacity > 0
        Column {
            id: toastColumn
            anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top; anchors.margins: 13; spacing: 4
            Text { text: win.toastTitle; color: Theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
            Text { width: parent.width; text: win.toastText; color: Theme.textMuted; font.pixelSize: 10; wrapMode: Text.WordWrap }
        }
        Behavior on opacity { NumberAnimation { duration: 140 } }
        Timer { id: hideToast; interval: 3000; onTriggered: toast.opacity = 0 }
    }

    Connections {
        target: controller
        function onToast(title, message) { win.toastTitle = title; win.toastText = message; toast.opacity = 1; hideToast.restart() }
    }
}
