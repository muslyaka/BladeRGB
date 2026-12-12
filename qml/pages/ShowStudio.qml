import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: root
    property var library: JSON.parse(shows.read())
    property var playing: shows.active()
    property int row: library.length ? 0 : -1
    property int pos: 0
    property var doc: fresh()
    Component.onCompleted: loadRow(row)
    property var currentStep: doc.steps[pos] || doc.steps[0]
    property bool dirty: false
    property bool recording: false
    property bool legacy: false
    property var preview: null
    property real epoch: 0
    property int cursor: 0
    property int total: 0
    property var history: []
    property var future: []
    property int bpm: 120
    property bool snap: false
    property var effects: ["Свечение", "Пульс", "Мигание", "Вспышка"]
    property var directions: ["Одновременно", "По порядку", "В обратном порядке", "Туда и обратно"]
    property var shortcuts: ["Без сочетания"].concat(Array.from({length:12}, (_,i) => "Ctrl+Shift+F" + (i+1)))
    function copy(x) { return JSON.parse(JSON.stringify(x)) }
    function blank(at) {
        return {keys:[], at:at, length:600, gap:100, attack:60, fade:180,
                effect:0, order:1, color:"#32DFC5", level:100}
    }
    function fresh() {
        return {name:"Новая анимация", start:false, hot:0, dark:false, loop:false, tail:300, steps:[blank(0)]}
    }
    function endOf(c) {
        let count = c.order === 3 ? 2*c.keys.length-1 : c.keys.length
        return c.at + c.length + (c.order ? Math.max(0,count-1)*c.gap : 0)
    }
    function duration(d) { return d.steps.reduce((m,c) => Math.max(m,endOf(c)),0) + d.tail }
    function seconds(t) { return (t/1000).toFixed(2).replace(".",",") + " с" }
    function stop() { clock.stop(); preview=null; cursor=0 }
    function edit(d, index) {
        stop()
        history = history.slice(-39).concat([{data:doc, i:pos}])
        future = []
        doc=d
        pos=index
        dirty=true
    }
    function undo(reverse) {
        let src = (reverse ? future : history).slice()
        if (!src.length) return
        let old = src.pop(), now = {data:doc,i:pos}
        if (reverse) { future=src; history=history.concat([now]) }
        else { history=src; future=future.concat([now]) }
        stop()
        doc=old.data; pos=old.i; dirty=true
    }
    function field(k,v,globalField) {
        if ((globalField ? doc : currentStep)[k] === v) return
        let d=copy(doc)
        if (globalField) d[k]=v
        else d.steps[pos][k]=v
        edit(d,pos)
    }
    function pick(k,removeLast) {
        let keys=currentStep.keys.slice()
        let i=keys.lastIndexOf(k)
        if (removeLast || (!currentStep.order && i>=0)) {
            if (i<0) return
            keys.splice(i,1)
        } else keys.push(k)
        field("keys",keys,false)
    }
    function removeOccurrence(i) {
        let keys=currentStep.keys.slice()
        keys.splice(i,1)
        field("keys",keys,false)
    }
    function moveStep(from,to) {
        if (from===to || to<0 || to>=doc.steps.length || recording) return
        let d=copy(doc), lo=Math.min(from,to), hi=Math.max(from,to)
        let slots=d.steps.map(c=>c.at)
        let gaps=[], sequential=true
        for (let i=lo;i<hi;i++) {
            gaps[i]=slots[i+1]-endOf(d.steps[i])
            if (gaps[i]<0) sequential=false
        }
        d.steps.splice(to,0,d.steps.splice(from,1)[0])
        // Preserve pauses in a chain. Overlapping clips keep the original time slots.
        for (let i=lo;i<=hi;i++)
            d.steps[i].at=sequential && i>lo ? endOf(d.steps[i-1])+gaps[i-1] : slots[i]
        edit(d,to)
        strip.positionViewAtIndex(to,ListView.Contain)
    }
    function add(duplicate) {
        let d=copy(doc), at=duration(d)-d.tail
        let c=duplicate ? copy(currentStep) : blank(at)
        c.at=at
        d.steps.push(c)
        edit(d,d.steps.length-1)
        strip.positionViewAtEnd()
    }
    function open(i) {
        if (recording) return
        if (dirty) { discard.nextRow=i; discard.open(); return }
        loadRow(i)
    }
    function loadRow(i) {
        stop()
        row=i
        pos=0
        doc=i>=0 ? copy(library[i]) : fresh()
        if (i===-2) {
            let d=JSON.parse(shows.templates())[0]
            d.start=false
            d.name="Заставка"
            doc=d
        }
        history=[]; future=[]; dirty=false
    }
    function save(asCopy) {
        let list=copy(library), d=copy(doc)
        if (asCopy) {
            let original=d.name, n=1
            do { d.name=original+" (копия "+(n++)+")" }
            while (list.some(a=>a.name===d.name))
            d.hot=0; d.start=false
        }
        if (d.start) list.forEach(a=>a.start=false)
        let index=asCopy || row<0 ? list.length : row
        list[index]=d
        if (shows.write(JSON.stringify(list))) {
            library=JSON.parse(shows.read())
            loadRow(index)
        }
    }
    function play() {
        if (clock.running) { clock.stop(); return }
        total=shows.prepare(JSON.stringify(doc))
        if (!total) return
        epoch=Date.now()-cursor
        clock.start()
    }
    function finishRecording() { if (recording) shows.record(false,"",0) }
    onVisibleChanged: if (!visible) { finishRecording(); stop() }
    Connections {
        target: shows
        function onChanged() { root.playing=shows.active() }
        function onRecorded(raw) {
            root.recording=false
            let notes=JSON.parse(raw)
            if (!notes.length) return
            let d=root.copy(root.doc)
            if (d.steps.length===1 && !d.steps[0].keys.length) d.steps=[]
            let offset=d.steps.length ? root.duration(d)-d.tail : 0
            notes.forEach(c=>c.at+=offset)
            let first=d.steps.length
            d.steps=d.steps.concat(notes)
            root.edit(d,first)
        }
    }
    Timer {
        id: clock
        interval: 33
        repeat: true
        onTriggered: {
            let t=Date.now()-root.epoch
            if (t>=root.total && !root.doc.loop) { root.stop(); return }
            root.cursor=t%root.total
            root.preview=shows.sample(root.cursor)
        }
    }
    component Caption: Text {
        color: Theme.textMuted
        font.pixelSize: 11
        verticalAlignment: Text.AlignVCenter
    }
    component Heading: Text {
        color: Theme.text
        font.pixelSize: 14
        font.weight: Font.DemiBold
    }
    component Entry: TextField {
        color: Theme.text
        selectionColor: Theme.accent
        font.pixelSize: 12
        leftPadding: 10
        implicitHeight: 34
        background: Rectangle {
            radius: 9
            color: Theme.input
            border.color: parent.activeFocus ? Theme.accent : Theme.borderStrong
        }
    }
    component Confirm: Dialog {
        parent: Overlay.overlay
        anchors.centerIn: parent
        modal: true
        standardButtons: Dialog.Yes | Dialog.No
    }
    Confirm {
        id: discard
        property int nextRow
        title: "Отменить несохранённые изменения?"
        onAccepted: root.loadRow(nextRow)
    }
    Confirm {
        id: remove
        title: "Удалить анимацию из библиотеки?"
        onAccepted: {
            let list=root.copy(root.library)
            list.splice(root.row,1)
            if (shows.write(JSON.stringify(list))) {
                root.library=list
                root.loadRow(list.length ? 0 : -1)
            }
        }
    }
    RGBWPicker { id: picker; onColorEdited: function(hex) { root.field("color",hex,false) } }
    ColumnLayout {
        anchors.fill: parent
        spacing: 12
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            Heading { text: "Анимация"; font.pixelSize: 21 }
            AppButton { text: "Конструктор"; accent: !root.legacy; compact: true; onClicked: root.legacy=false }
            AppButton { text: "Кадры эффектов"; accent: root.legacy; compact: true; enabled: !root.recording; onClicked: { root.stop(); root.legacy=true } }
            Item { Layout.fillWidth: true }
            Caption { visible: !root.legacy; text: root.dirty || root.row<0 ? "Есть изменения" : "Сохранено"; color: root.dirty ? Theme.accentLight : Theme.textMuted }
            AppButton { visible: !root.legacy; text: "Копия"; enabled: !root.recording; onClicked: root.save(true) }
            AppButton { visible: !root.legacy; text: "Сохранить"; accent: true; enabled: !root.recording; onClicked: root.save(false) }
        }
        Loader {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: root.legacy
            active: visible
            source: "Animator.qml"
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: !root.legacy
            spacing: 12
            Panel {
                Layout.preferredWidth: root.width>1200 ? 228 : 188
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 10
                    RowLayout {
                        Heading { text: "Библиотека"; Layout.fillWidth: true }
                        AppButton { symbol: "plus"; Accessible.name: "Новая анимация";  compact: true; onClicked: root.open(-1) }
                    }
                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 9
                        model: root.library
                        delegate: Rectangle {
                            required property int index
                            required property var modelData
                            id: card
                            width: ListView.view.width
                            height: 105
                            radius: 13
                            property color tint: modelData.steps[0].color
                            gradient: Gradient {
                                orientation: Gradient.Horizontal
                                GradientStop { position: 0; color: Qt.rgba(tint.r,tint.g,tint.b,root.row===index ? 0.26 : 0.12) }
                                GradientStop { position: 1; color: Theme.input }
                            }
                            border.color: root.row===index ? tint : Theme.borderStrong
                            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: root.open(index) }
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                Text { text: modelData.name; font.pixelSize: 12; font.bold: true; color: Theme.text; elide: Text.ElideRight; Layout.fillWidth: true }
                                Row {
                                    spacing: 3
                                    Repeater {
                                        model: Math.min(12, modelData.steps.length)
                                        delegate: Rectangle {
                                            required property int index
                                            height: 4
                                            radius: 2
                                            width: Math.min(50, 112 / Math.min(12, card.modelData.steps.length))
                                            color: card.modelData.steps[index].color
                                        }
                                    }
                                }
                                Caption { text: root.seconds(root.duration(modelData)) + (modelData.start ? "    •    Автостарт" : modelData.loop ? "    •    Цикл" : "") }
                                RowLayout {
                                    Caption { Layout.fillWidth: true; text: modelData.hot ? root.shortcuts[modelData.hot] : "Воспроизвести"; color: Theme.textSecondary }
                                    CalmSwitch { checked: root.playing.indexOf(modelData.name)>=0; onToggled: shows.toggle(modelData.name) }
                                }
                            }
                        }
                    }
                    AppButton { text: "+ Шаблон запуска"; compact: true; Layout.fillWidth: true; onClicked: root.open(-2) }
                    Caption { text: "Переключатель запускает сохранённую версию на клавиатуре."; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                    AppButton { text: "Удалить"; danger: true; compact: true; Layout.fillWidth: true; enabled: root.row>=0 && !root.recording; onClicked: remove.open() }
                }
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.minimumWidth: 480
                Layout.fillHeight: true
                spacing: 10
                RowLayout {
                    Entry { text: root.doc.name; Layout.fillWidth: true; onTextEdited: root.field("name",text,true) }
                    Caption { text: root.seconds(root.duration(root.doc)); color: Theme.accentLight }
                    Caption { text: "При старте BladeRGB" }
                    CalmSwitch { checked: root.doc.start; onToggled: root.field("start",checked,true) }
                }
                KeyboardView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.minimumHeight: 135
                    interactive: !root.recording
                    tool: "Sequence"
                    displayFrame: root.preview || controller.frameColors
                    sequenceKeys: root.preview ? [] : root.currentStep.keys
                    selectedKeys: {
                        let keys={}
                        sequenceKeys.forEach(k=>keys[k]=true)
                        return keys
                    }
                    onPicked: function(name,removeLast) { root.pick(name,removeLast) }
                }
                RowLayout {
                    Layout.fillWidth: true
                    AppButton { symbol: clock.running ? "pause" : "play"; text: clock.running ? "Пауза" : "Просмотр"; accent: true; enabled: !root.recording; compact: true; onClicked: root.play() }
                    AppButton { symbol: "stop"; Accessible.name: "Остановить";  compact: true; onClicked: root.stop() }
                    Slider {
                        Layout.fillWidth: true
                        from: 0
                        to: Math.max(1,root.duration(root.doc)-1)
                        value: root.cursor
                        onPressedChanged: if (pressed) { clock.stop(); root.total=shows.prepare(JSON.stringify(root.doc)) }
                        onMoved: if (root.total) { root.cursor=Math.round(value); root.preview=shows.sample(root.cursor) }
                    }
                    Caption { text: root.seconds(root.cursor) }
                    AppButton { symbol: "undo"; Accessible.name: "Отменить";  compact: true; enabled: root.history.length>0; onClicked: root.undo(false) }
                    AppButton { symbol: "undo"; Accessible.name: "Повторить"; flipped: true; compact: true; enabled: root.future.length>0; onClicked: root.undo(true) }
                }
                Panel {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 62
                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 10
                        AppButton {
                            symbol: root.recording ? "stop" : "record"
                            text: root.recording ? "Стоп · Esc" : "Запись"
                            danger: true
                            onClicked: {
                                if (root.recording) root.finishRecording()
                                else {
                                    root.stop()
                                    root.recording=true
                                    shows.record(true,root.currentStep.color,root.snap ? Math.round(15000/root.bpm) : 0)
                                }
                            }
                        }
                        Caption { text: root.recording ? "Идёт запись" : "Сетка 1/16"; Layout.fillWidth: true }
                        CalmSwitch { checked: root.snap; enabled: !root.recording; onToggled: root.snap=checked }
                        Entry {
                            Layout.preferredWidth: 52
                            text: root.bpm
                            enabled: !root.recording
                            validator: IntValidator { bottom: 30; top: 300 }
                            onEditingFinished: root.bpm=Math.max(30,Math.min(300,Number(text)))
                        }
                        Caption { text: "BPM" }
                    }
                }
                RowLayout {
                    Heading { text: "Шаги · " + root.doc.steps.length; Layout.fillWidth: true }
                    AppButton { symbol: "arrow"; Accessible.name: "Шаг влево"; angle: 180; compact: true; enabled: root.pos>0 && !root.recording; onClicked: root.moveStep(root.pos,root.pos-1) }
                    AppButton { symbol: "arrow"; Accessible.name: "Шаг вправо";  compact: true; enabled: root.pos+1<root.doc.steps.length && !root.recording; onClicked: root.moveStep(root.pos,root.pos+1) }
                    AppButton { text: "Дублировать"; compact: true; onClicked: root.add(true) }
                    AppButton { text: "+ Шаг"; compact: true; onClicked: root.add(false) }
                }
                ListView {
                    id: strip
                    property int destination: -1
                    interactive: false
                    WheelHandler {
                        onWheel: function(event) {
                            let delta=event.angleDelta.y || event.angleDelta.x
                            strip.contentX=Math.max(0,Math.min(strip.contentWidth-strip.width,strip.contentX-delta))
                            event.accepted=true
                        }
                    }
                    Layout.fillWidth: true
                    Layout.preferredHeight: 108
                    orientation: ListView.Horizontal
                    clip: true
                    spacing: 8
                    model: root.doc.steps.length
                    currentIndex: root.pos
                    ScrollBar.horizontal: ScrollBar {}
                    delegate: Rectangle {
                        required property int index
                        property var c: root.doc.steps[index] || root.currentStep
                        width: 152
                        height: 94
                        radius: 13
                        color: root.pos===index ? Theme.accentSoft : Theme.panelAlt
                        border.color: strip.destination===index ? Theme.accentLight : root.pos===index ? c.color : Theme.borderStrong
                        border.width: strip.destination===index ? 3 : 1
                        opacity: grip.dragging ? 0.65 : 1
                        Column {
                            anchors.fill: parent
                            anchors.margins: 11
                            spacing: 6
                            Text { text: (index+1)+"   "+root.effects[c.effect]; color: Theme.text; font.pixelSize: 12; font.bold: true }
                            Caption { width: parent.width; elide: Text.ElideRight; text: c.keys.length ? c.keys.join("  ·  ") : "Выберите клавиши" }
                            Row {
                                spacing: 6
                                Rectangle { width: 11; height: 11; radius: 6; color: c.color }
                                Caption { text: root.seconds(c.at)+" → "+root.seconds(root.endOf(c)) }
                            }
                        }
                        MouseArea {
                            id: grip
                            anchors.fill: parent
                            enabled: !root.recording
                            cursorShape: dragging ? Qt.ClosedHandCursor : Qt.OpenHandCursor
                            property real origin: 0
                            property bool dragging: false
                            function locate() {
                                let x=mapToItem(strip.contentItem,mouseX,0).x
                                strip.destination=Math.max(0,Math.min(strip.count-1,Math.floor(x/160)))
                            }
                            onPressed: { origin=mouseX; root.stop(); root.pos=index }
                            onPositionChanged: if (pressed && (dragging || Math.abs(mouseX-origin)>6)) {
                                dragging=true
                                locate()
                            }
                            Timer {
                                interval: 30
                                repeat: true
                                running: grip.dragging
                                onTriggered: {
                                    let x=grip.mapToItem(strip,grip.mouseX,0).x
                                    let delta=x<24 ? -12 : x>strip.width-24 ? 12 : 0
                                    if (delta) {
                                        strip.contentX=Math.max(0,Math.min(strip.contentWidth-strip.width,strip.contentX+delta))
                                        grip.locate()
                                    }
                                }
                            }
                            onCanceled: { dragging=false; strip.destination=-1 }
                            onReleased: {
                                let dst=strip.destination
                                dragging=false
                                strip.destination=-1
                                if (dst>=0) root.moveStep(index,dst)
                            }
                        }
                    }
                }
            }
            Panel {
                Layout.preferredWidth: root.width>1200 ? 276 : 244
                Layout.fillHeight: true
                Flickable {
                    anchors.fill: parent
                    anchors.margins: 12
                    clip: true
                    contentWidth: width
                    contentHeight: params.implicitHeight + 12
                    boundsBehavior: Flickable.StopAtBounds
                    ScrollBar.vertical: ScrollBar {}
                    ColumnLayout {
                        id: params
                        width: parent.width-8
                        spacing: 9
                        Heading { text: "Параметры шага " + (root.pos+1) }
                        RowLayout {
                            Caption { text: "Клавиш: "+root.currentStep.keys.length; Layout.fillWidth: true }
                            AppButton { text: "Все"; compact: true; onClicked: root.field("keys",controller.keyboardLayout.map(k=>k.name),false) }
                            AppButton { text: "Сброс"; compact: true; onClicked: root.field("keys",[],false) }
                        }
                        Caption {
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            text: root.currentStep.order ? "ЛКМ добавляет повтор, ПКМ убирает последний. Нажмите на номер, чтобы убрать конкретный шаг клавиши." : "Нажмите на клавишу для выбора или отмены."
                        }
                        ListView {
                            id: occurrences
                            Layout.fillWidth: true
                            Layout.preferredHeight: 42
                            visible: root.currentStep.order!==0 && count>0
                            orientation: ListView.Horizontal
                            spacing: 4
                            clip: true
                            model: root.currentStep.keys
                            ScrollBar.horizontal: ScrollBar {}
                            onCountChanged: Qt.callLater(function() { occurrences.positionViewAtEnd() })
                            delegate: AppButton {
                                required property string modelData
                                required property int index
                                compact: true
                                text: (index+1)+" · "+modelData+" ×"
                                onClicked: root.removeOccurrence(index)
                            }
                        }
                        CalmComboBox { Layout.fillWidth: true; model: root.effects; currentIndex: root.currentStep.effect; onActivated: root.field("effect",currentIndex,false) }
                        CalmComboBox { Layout.fillWidth: true; model: root.directions; currentIndex: root.currentStep.order; onActivated: root.field("order",currentIndex,false) }
                        RowLayout {
                            Layout.fillWidth: true
                            Repeater {
                                model: ["#36EAC0","#33BCFF","#A07CFF","#FF628F","#FFA446","#FFFFFF"]
                                Rectangle {
                                    required property string modelData
                                    width: 21; height: 21; radius: 11
                                    color: modelData
                                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: root.field("color",parent.modelData,false) }
                                }
                            }
                            Item { Layout.fillWidth: true }
                            Rectangle {
                                width: 38; height: 30; radius: 9; color: root.currentStep.color
                                LineIcon { anchors.centerIn: parent; kind: "plus"; ink: "#171923" }
                                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: picker.openFor(root.currentStep.color) }
                            }
                        }
                        MetricSlider { Layout.fillWidth: true; label: "Яркость"; suffix: "%"; decimals: 0; from: 0; to: 100; stepSize: 1; value: root.currentStep.level; onChanged: function(value) { root.field("level",value,false) } }
                        Caption { text: "Время в миллисекундах" }
                        Repeater {
                            model: [["Начало","at"],["Длительность","length"],["Между клавишами","gap"],["Появление","attack"],["Затухание","fade"]]
                            RowLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                visible: modelData[1]!=="gap" || root.currentStep.order!==0
                                Caption { text: modelData[0]; Layout.fillWidth: true }
                                Entry {
                                    Layout.preferredWidth: 85
                                    text: root.currentStep[modelData[1]]
                                    validator: IntValidator { bottom: modelData[1]==="length" ? 1 : 0; top: modelData[1]==="gap" ? 10000 : 600000 }
                                    onEditingFinished: root.field(modelData[1],Number(text),false)
                                }
                            }
                        }
                        AppButton {
                            text: "Удалить шаг"; compact: true; danger: true; Layout.fillWidth: true
                            enabled: root.doc.steps.length>1
                            onClicked: {
                                let d=root.copy(root.doc)
                                d.steps.splice(root.pos,1)
                                root.edit(d,Math.min(root.pos,d.steps.length-1))
                            }
                        }
                        Rectangle { Layout.fillWidth: true; height: 1; color: Theme.borderStrong }
                        Heading { text: "Воспроизведение" }
                        Caption { text: "Горячая клавиша" }
                        CalmComboBox { Layout.fillWidth: true; model: root.shortcuts; currentIndex: root.doc.hot; onActivated: root.field("hot",currentIndex,true) }
                        RowLayout {
                            Caption { Layout.fillWidth: true; text: "Повторять" }
                            CalmSwitch { checked: root.doc.loop; onToggled: root.field("loop",checked,true) }
                        }
                        RowLayout {
                            Caption { Layout.fillWidth: true; text: "Гасить фон" }
                            CalmSwitch { checked: root.doc.dark; onToggled: root.field("dark",checked,true) }
                        }
                        RowLayout {
                            Caption { Layout.fillWidth: true; text: "Возврат, мс" }
                            Entry {
                                Layout.preferredWidth: 85
                                text: root.doc.tail
                                validator: IntValidator { bottom: 0; top: 10000 }
                                onEditingFinished: root.field("tail",Number(text),true)
                            }
                        }
                    }
                }
            }
        }
    }
}
