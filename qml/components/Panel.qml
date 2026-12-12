import QtQuick
Rectangle {
    radius: 17
    gradient: Gradient {
        GradientStop { position: 0; color: Theme.light ? "#F5FFFFFF" : "#DF222631" }
        GradientStop { position: 1; color: Theme.light ? "#DFF8FAFF" : "#DF14171F" }
    }
    border.width: 1
    border.color: Theme.light ? "#190F2340" : "#1CFFFFFF"
}
