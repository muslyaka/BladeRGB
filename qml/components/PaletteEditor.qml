import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Popup {
    id: root
    property var backend: controller
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: 570
    height: 552
    padding: 22
    modal: true
    focus: true
    closePolicy: Popup.CloseOnEscape
    background: Rectangle { color: Theme.panel; radius: 18; border.color: Theme.borderStrong }
    property var colors: []
    property var original: []
    property var past: []
    property int slot: 0
    readonly property color firstColor: colors[0] || "#ffffff"
    readonly property color lastColor: colors[colors.length-1] || "#ffffff"
    property bool accepted: false
    property string feedback: ""
    readonly property var names: Object.keys(backend.savedPalettes || {}).sort()
    function begin() {
        original = Array.from(backend.palette)
        colors = original.slice()
        accepted=false
        slot=0
        past=[]
        feedback=""
        titleField.clear()
        open()
    }
    onClosed: if (!accepted) backend.replacePalette(original)
    function remember() {
        past = past.slice(-29).concat([{colors:colors.slice(),slot:slot}])
    }
    function change(list, index, saveUndo=true) {
        if (list.length<1 || list.length>16) return
        if (saveUndo) remember()
        colors=list
        slot=Math.max(0,Math.min(index,list.length-1))
        feedback=""
        backend.replacePalette(list)
    }
    function swap(delta) {
        let list=colors.slice()
        list.splice(slot+delta,0,list.splice(slot,1)[0])
        change(list,slot+delta)
    }
    function parseHex() {
        let parts=hexField.text.trim().split(/[\s,;]+/)
        if (parts.length>16 || !parts.every(c=>/^#?[0-9a-f]{6}$/i.test(c))) {
            feedback="Введите от 1 до 16 цветов в формате #RRGGBB"
            return
        }
        parts=parts.map(c=>"#"+c.replace("#","").toUpperCase())
        if (parts.length===1) {
            let list=colors.slice()
            list[slot]=parts[0]
            change(list,slot)
        } else change(parts,0)
    }
    function generate(mode) {
        let n=amount.value
        let a=firstColor, b=lastColor
        let list=[]
        for (let i=0;i<n;i++) {
            let f=i/(n-1)
            let color=mode===0 ? Qt.rgba(a.r+(b.r-a.r)*f,a.g+(b.g-a.g)*f,a.b+(b.b-a.b)*f,1)
                      : Qt.hsva(((a.hsvHue<0 ? 0 : a.hsvHue)+i/n)%1,0.88,1,1)
            list.push(color.toString())
        }
        change(list,0)
    }
    function storePalette() {
        let name=titleField.text.trim()
        if (backend.savePalette(name,colors)) {
            saved.currentIndex=names.indexOf(name)
            feedback="Гамма сохранена"
        }
    }
    component Hint: Text {
        color: Theme.textMuted
        font.pixelSize: 11
    }
    component Input: TextField {
        color: Theme.text
        placeholderTextColor: Theme.textMuted
        selectByMouse: true
        font.pixelSize: 12
        implicitHeight: 34
        leftPadding: 10
        background: Rectangle { radius: 9; color: Theme.input; border.color: parent.activeFocus ? Theme.accent : Theme.borderStrong }
    }
    RGBWPicker {
        id: picker
        onColorEdited: function(hex) {
            let list=root.colors.slice()
            list[root.slot]=hex
            root.change(list,root.slot,false)
        }
    }
    Dialog {
        id: confirm
        parent: Overlay.overlay
        anchors.centerIn: parent
        modal: true
        property string deleteName: ""
        title: deleteName ? "Удалить гамму «"+deleteName+"»?" : "Заменить сохранённую гамму?"
        standardButtons: Dialog.Yes | Dialog.No
        onAccepted: {
            if (deleteName) backend.removePalette(deleteName)
            else root.storePalette()
        }
    }
    ColumnLayout {
        anchors.fill: parent
        spacing: 9
        RowLayout {
            Text { text: "Редактор палитры"; color: Theme.text; font.pixelSize: 18; font.bold: true; Layout.fillWidth: true }
            Hint { text: root.colors.length+" / 16" }
            AppButton {
                compact: true; text: "Отменить шаг"; enabled: root.past.length>0
                onClicked: {
                    let history=root.past.slice(), prev=history.pop()
                    root.past=history
                    root.change(prev.colors,prev.slot,false)
                }
            }
        }
        Hint { text: "Выберите цвет. Повторный щелчок открывает цветовой круг." }
        GridLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 84
            columns: 8
            columnSpacing: 6; rowSpacing: 6
            Repeater {
                model: root.colors
                delegate: Rectangle {
                    required property int index
                    required property string modelData
                    Layout.preferredWidth: 60
                    Layout.preferredHeight: 38
                    radius: 9
                    color: modelData
                    border.width: index===root.slot ? 3 : 1
                    border.color: index===root.slot ? Theme.accentLight : Theme.borderStrong
                    Rectangle {
                        visible: index===root.slot
                        anchors.centerIn: parent
                        width: 11; height: 11; radius: 6
                        color: "white"; border.color: "#66000000"
                    }
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            if (root.slot===index) { root.remember(); picker.openFor(modelData) }
                            else root.slot=index
                        }
                    }
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            AppButton { symbol: "arrow"; angle: 180; compact: true; Accessible.name: "Влево"; enabled: root.slot>0; onClicked: root.swap(-1) }
            AppButton { symbol: "arrow"; compact: true; Accessible.name: "Вправо"; enabled: root.slot+1<root.colors.length; onClicked: root.swap(1) }
            AppButton {
                text: "+ Цвет"; compact: true; enabled: root.colors.length<16
                onClicked: { let list=root.colors.slice(); list.splice(root.slot+1,0,"#ffffff"); root.change(list,root.slot+1) }
            }
            AppButton {
                text: "Удалить"; compact: true; enabled: root.colors.length>1
                onClicked: { let list=root.colors.slice(); list.splice(root.slot,1); root.change(list,root.slot) }
            }
            AppButton { text: "Развернуть"; compact: true; onClicked: root.change(root.colors.slice().reverse(),root.colors.length-1-root.slot) }
            AppButton {
                text: "Случайно"; compact: true
                onClicked: {
                    let list=root.colors.slice()
                    for (let i=list.length-1;i>0;i--) {
                        let j=Math.floor(Math.random()*(i+1)), tmp=list[i]
                        list[i]=list[j]; list[j]=tmp
                    }
                    root.change(list,0)
                }
            }
        }
        RowLayout {
            Input {
                id: hexField
                Layout.fillWidth: true
                text: root.colors[root.slot] || ""
                placeholderText: "#RRGGBB или список через пробел"
                onAccepted: root.parseHex()
            }
            AppButton { text: "Ввести HEX"; compact: true; onClicked: root.parseHex() }
            AppButton { text: "Копировать всё"; compact: true; onClicked: { transfer.text=root.colors.join(" "); transfer.selectAll(); transfer.copy(); root.feedback="Цвета скопированы" } }
            TextInput { id: transfer; visible: false }
        }
        Hint { text: "Один HEX меняет выделенный цвет, список заменяет палитру." }
        RowLayout {
            Hint { text: "Цветов"; Layout.fillWidth: true }
            SpinBox { id: amount; from: 2; to: 16; value: 8; editable: true }
            AppButton { text: "От первого к последнему"; compact: true; onClicked: root.generate(0) }
            AppButton { text: "Спектр"; compact: true; onClicked: root.generate(1) }
        }
        Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }
        Text { text: "Мои палитры"; color: Theme.text; font.pixelSize: 14; font.bold: true }
        RowLayout {
            CalmComboBox { id: saved; model: root.names; Layout.fillWidth: true; enabled: root.names.length>0 }
            AppButton {
                text: "Загрузить"; compact: true; enabled: saved.currentIndex>=0
                onClicked: {
                    titleField.text=saved.currentText
                    root.change(Array.from(backend.savedPalettes[saved.currentText]),0)
                }
            }
            AppButton {
                symbol: "delete"; Accessible.name: "Удалить гамму"; compact: true; danger: true; enabled: saved.currentIndex>=0
                onClicked: { confirm.deleteName=saved.currentText; confirm.open() }
            }
        }
        RowLayout {
            Input { id: titleField; maximumLength: 36; Layout.fillWidth: true; placeholderText: "Название палитры" }
            AppButton {
                text: "Сохранить гамму"; compact: true; enabled: titleField.text.trim().length>0
                onClicked: {
                    if (root.names.indexOf(titleField.text.trim())>=0) { confirm.deleteName=""; confirm.open() }
                    else root.storePalette()
                }
            }
        }
        RowLayout {
            Hint { Layout.fillWidth: true; wrapMode: Text.WordWrap; text: root.feedback || "Предпросмотр на клавиатуре" }
            AppButton { text: "Отмена"; onClicked: root.close() }
            AppButton { text: "Применить"; accent: true; onClicked: { root.accepted=true; root.close() } }
        }
    }
}
