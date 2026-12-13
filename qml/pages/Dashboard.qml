import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: root
    readonly property var catalog: controller.overviewEffects
    readonly property string chosen: controller.effectName
    readonly property var current: catalog.find(item => item.value === chosen) || catalog[0]
    readonly property var family: catalog.filter(item => item.group === current.group)
    onChosenChanged: if (scroll) scroll.contentY = 0

    PaletteEditor { id: editor }
    RGBWPicker {
        id: picker
        property int slotIndex: 0
        onColorEdited: function(hex) { controller.setPaletteColor(slotIndex, hex) }
    }

    component Heading: Text {
        color: Theme.text
        font.pixelSize: 16
        font.weight: Font.DemiBold
    }
    component Note: Text {
        Layout.fillWidth: true
        color: Theme.textSecondary
        font.pixelSize: 11
        wrapMode: Text.WordWrap
        lineHeight: 1.18
    }
    ColumnLayout {
        anchors.fill: parent
        spacing: 14
        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            PageHeader {
                Layout.fillWidth: true
                title: "Обзор"
                subtitle: "Подсветка клавиатуры"
            }
            StatusPill { online: controller.connected; label: controller.statusText }
            AppButton {
                accent: true
                text: !controller.connected ? "Подключить" : controller.running ? "Остановить" : "Запустить"
                onClicked: controller.connected ? controller.toggleEngine() : controller.connectDevice()
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14
            ColumnLayout {
                Layout.fillHeight: true
                Layout.fillWidth: true
                spacing: 12
                Panel {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 16
                        spacing: 6
                        RowLayout {
                            Heading { text: root.current.label; Layout.fillWidth: true; elide: Text.ElideRight }
                            Text {
                                color: Theme.accentLight
                                font.pixelSize: 12
                                text: controller.running ? controller.actualFps.toFixed(1) + " кад/с" : "Остановлено"
                            }
                        }
                        KeyboardView { Layout.fillWidth: true; Layout.fillHeight: true }
                        RowLayout {
                            spacing: 20
                            MetricSlider {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 3
                                label: "Общая яркость"
                                from: 0; to: 100; stepSize: 1; decimals: 0; suffix: " %"
                                value: controller.params.brightness * 100
                                onChanged: function(v) { controller.setParam("brightness", v/100) }
                            }
                            MetricSlider {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 2
                                label: "Лимит кадров"
                                from: 10; to: 60; stepSize: 1; decimals: 0; suffix: " кад/с"
                                value: controller.params.fps
                                onChanged: function(v) { controller.setParam("fps",v) }
                            }
                        }
                    }
                }
                Panel {
                    Layout.fillWidth: true
                    Layout.preferredHeight: paletteBody.implicitHeight + 28
                    ColumnLayout {
                        id: paletteBody
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 9
                        RowLayout {
                            Heading { text: "Палитра  ·  " + controller.palette.length; Layout.fillWidth: true }
                            AppButton { compact: true; text: "Редактор палитры"; onClicked: editor.begin() }
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 4
                            Repeater {
                                model: controller.palette.length
                                Rectangle {
                                    required property int index
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 34
                                    radius: 7
                                    color: controller.palette[index] || "transparent"
                                    border.color: hover.containsMouse ? Theme.text : Theme.border
                                    border.width: hover.containsMouse ? 2 : 1
                                    scale: hover.containsMouse ? 1.04 : 1
                                    Behavior on scale { NumberAnimation { duration: 125 } }
                                    MouseArea {
                                        id: hover
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: {
                                            picker.slotIndex = parent.index
                                            picker.openFor(controller.palette[parent.index])
                                        }
                                    }
                                }
                            }
                        }
                        Note {
                            text: root.chosen === "Rainbow" ? "Радуга использует свой спектр. Палитра сохранится для других эффектов."
                                : "Нажми на цвет, чтобы изменить его. В редакторе можно добавить и переставить цвета."
                        }
                        RowLayout {
                            CalmComboBox {
                                id: colors
                                Layout.fillWidth: true
                                Layout.minimumWidth: 0
                                model: controller.palettePresetItems
                                textRole: "label"
                            }
                            AppButton {
                                compact: true; text: "Применить палитру"
                                enabled: colors.currentIndex >= 0
                                onClicked: controller.applyPalettePreset(colors.model[colors.currentIndex].value)
                            }
                        }
                        RowLayout {
                            CalmComboBox {
                                id: scenes
                                Layout.fillWidth: true
                                Layout.minimumWidth: 0
                                model: controller.presetItems
                                textRole: "label"
                            }
                            AppButton {
                                compact: true; text: "Применить сцену"
                                enabled: scenes.currentIndex >= 0
                                onClicked: controller.applyPreset(scenes.model[scenes.currentIndex].value)
                            }
                        }
                        Note { text: "Сцена заменит эффект, палитру и яркость." }
                    }
                }
            }
            Panel {
                Layout.preferredWidth: Math.max(330, root.width * 0.385)
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    spacing: 11
                    RowLayout {
                        Heading { text: "Эффект"; Layout.fillWidth: true }
                        AppButton {
                            compact: true; text: "Сбросить"
                            enabled: root.current.controls.length > 0
                            onClicked: controller.resetEffectParameters()
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 4
                        Repeater {
                            model: ["Волны","Цвет","Свет","Природа"]
                            Rectangle {
                                required property string modelData
                                readonly property bool active: root.current.group === modelData
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                Layout.preferredHeight: 32
                                radius: 10
                                color: active ? Theme.accentSoft : area.containsMouse ? Theme.input : "transparent"
                                border.color: active ? Theme.accent : "transparent"
                                Behavior on color { ColorAnimation { duration: 150 } }
                                Text {
                                    anchors.centerIn: parent
                                    text: parent.modelData
                                    color: parent.active ? Theme.text : Theme.textSecondary
                                    font.pixelSize: 11
                                    font.weight: Font.DemiBold
                                }
                                MouseArea {
                                    id: area
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: if (!parent.active) controller.setEffect(root.catalog.find(e => e.group === parent.modelData).value)
                                }
                            }
                        }
                    }
                    CalmComboBox {
                        Layout.fillWidth: true
                        model: root.family
                        textRole: "label"
                        currentIndex: root.family.findIndex(e => e.value === root.chosen)
                        onActivated: function(i) { controller.setEffect(root.family[i].value) }
                    }
                    Note { text: root.current.description; font.pixelSize: 12 }
                    Rectangle { Layout.fillWidth: true; implicitHeight: 1; color: Theme.border }
                    Flickable {
                        id: scroll
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        contentWidth: width
                        contentHeight: settings.implicitHeight + 8
                        clip: true
                        boundsBehavior: Flickable.StopAtBounds
                        ScrollBar.vertical: ScrollBar {}
                        ColumnLayout {
                            id: settings
                            width: scroll.width - 12
                            spacing: 16
                            Note {
                                visible: !root.current.controls.length
                                text: "Выбери первый цвет слева и настрой общую яркость."
                            }
                            Repeater {
                                model: root.current.controls
                                ColumnLayout {
                                    required property var modelData
                                    id: field
                                    readonly property real number: controller.params[modelData.key] ?? modelData.default
                                    Layout.fillWidth: true
                                    spacing: 2
                                    MetricSlider {
                                        visible: !field.modelData.toggle
                                        Layout.fillWidth: true
                                        label: field.modelData.label
                                        value: field.number
                                        from: field.modelData.min
                                        to: field.modelData.max
                                        stepSize: field.modelData.step
                                        decimals: field.modelData.decimals
                                        suffix: field.modelData.suffix
                                        onChanged: function(v) { controller.setParam(field.modelData.key,v) }
                                    }
                                    RowLayout {
                                        visible: field.modelData.toggle
                                        Note { text: field.modelData.label }
                                        CalmSwitch {
                                            checked: field.number >= 0.5
                                            onToggled: controller.setParam(field.modelData.key,checked ? 1 : 0)
                                        }
                                    }
                                    Note { visible: text.length > 0; text: field.modelData.hint }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
