import QtQuick
import QtQuick.Shapes

Item {
    id: icon
    required property string kind
    property color ink: Theme.text
    property bool active: false
    implicitWidth: 16
    implicitHeight: 16
    property real progress: active ? 1 : 0
    Behavior on progress {
        NumberAnimation { duration: icon.active ? 280 : 210; easing.type: Easing.OutCubic }
    }

    // All paths share a 24-unit grid. Hover only transforms the artwork.
    function pathFor(name) {
        switch (name) {
        case "overview": return "M4 17 A9 9 0 1 1 20 17 M5 20 H19 M6 12 H7 M12 6 V7 M17 12 H18"
        case "brush": return "M9 13 L17.6 3.8 Q20 1.4 21.4 3.5 Q22 4.7 20.5 6.6 L13 16.2 Z M9 13 C4 12 6 18 2 20 C8 22 12 20 13 16.2"
        case "layers": return "M2.5 13 L12 18 L21.5 13 M2.5 17 L12 22 L21.5 17"
        case "motion": return "M3 10 V14 M7.5 6 V18 M12 2.5 V21.5 M16.5 8 V16 M21 5 V19"
        case "profiles": return "M3 8 Q3 5 6 5 H18 Q21 5 21 8 V17 Q21 20 18 20 H6 Q3 20 3 17 Z M15 11 H18 M15 15 H17"
        case "settings": return "M19.11 9.05 L19.46 10.09 L21.90 10.59 L21.90 13.41 L19.46 13.91 L19.11 14.95 L18.63 15.92 L20.00 18.00 L18.00 20.00 L15.92 18.63 L14.95 19.11 L13.91 19.46 L13.41 21.90 L10.59 21.90 L10.09 19.46 L9.05 19.11 L8.08 18.63 L6.00 20.00 L4.00 18.00 L5.37 15.92 L4.89 14.95 L4.54 13.91 L2.10 13.41 L2.10 10.59 L4.54 10.09 L4.89 9.05 L5.37 8.08 L4.00 6.00 L6.00 4.00 L8.08 5.37 L9.05 4.89 L10.09 4.54 L10.59 2.10 L13.41 2.10 L13.91 4.54 L14.95 4.89 L15.92 5.37 L18.00 4.00 L20.00 6.00 L18.63 8.08 Z M15.4 12 A3.4 3.4 0 1 1 8.6 12 A3.4 3.4 0 1 1 15.4 12 Z"
        case "plus": return "M4 12 H20 M12 4 V20"
        case "arrow": return "M3 12 H21 M14 5 L21 12 L14 19"
        case "undo": return "M9 4 L3 10 L9 16 M4 10 H14 Q21 10 21 16 V19"
        case "delete": return "M3 6 H21 M9 6 V3 H15 V6 M5.5 7 L7 21 H17 L18.5 7 M10 10 V17 M14 10 V17"
        case "chevron": return "M5 9 L12 16 L19 9"
        case "play": return "M6 3 L21 12 L6 21 Z"
        case "pause": return "M7 4 H9 V20 H7 Z M15 4 H17 V20 H15 Z"
        case "record": return "M20 12 A8 8 0 1 1 4 12 A8 8 0 1 1 20 12 Z"
        case "stop": return "M5 5 H19 V19 H5 Z"
        case "minimize": return "M3 12 H21"
        case "maximize": return "M6 3 H18 Q21 3 21 6 V18 Q21 21 18 21 H6 Q3 21 3 18 V6 Q3 3 6 3 Z"
        case "restore": return "M8 5 V3 H21 V16 H19 M3 8 H16 V21 H3 Z"
        case "close": return "M4 4 L20 20 M20 4 L4 20"
        default: return ""
        }
    }

    component Stroke: Shape {
        property string dataPath
        property bool solid: false
        id: stroke
        width: 24
        height: 24
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: icon.ink
            strokeWidth: 1.85
            fillColor: stroke.solid ? icon.ink : "transparent"
            capStyle: ShapePath.RoundCap
            joinStyle: ShapePath.RoundJoin
            PathSvg { path: stroke.dataPath }
        }
    }
    Item {
        anchors.centerIn: parent
        width: 24
        height: 24
        scale: Math.min(icon.width,icon.height)/24
        Stroke {
            dataPath: icon.pathFor(icon.kind)
            solid: ["play","pause","record","stop"].indexOf(icon.kind)>=0
            rotation: icon.kind==="settings" ? 45*icon.progress : icon.kind==="brush" ? -13*icon.progress : 0
            y: icon.kind==="brush" ? -icon.progress : 0
            transform: Scale {
                origin.x: 12; origin.y: 12
                yScale: icon.kind==="motion" ? 1-0.32*Math.sin(icon.progress*Math.PI*2)*(1-icon.progress) : 1
            }
        }
        Stroke {
            visible: dataPath.length>0
            dataPath: icon.kind==="overview" ? "M12 15 L8 10 M13 15 A1 1 0 1 1 11 15 A1 1 0 1 1 13 15" :
                      icon.kind==="layers" ? "M2.5 8 L12 3 L21.5 8 L12 13 Z" :
                      icon.kind==="profiles" ? "M11 10.5 A2 2 0 1 1 7 10.5 A2 2 0 1 1 11 10.5 M5.8 17 Q9 11.5 12.2 17" : ""
            y: icon.kind==="layers" ? -2*icon.progress : icon.kind==="profiles" ? -icon.progress : 0
            transform: Rotation { origin.x: 12; origin.y: 15; angle: icon.kind==="overview" ? 85*icon.progress : 0 }
        }
    }
}
