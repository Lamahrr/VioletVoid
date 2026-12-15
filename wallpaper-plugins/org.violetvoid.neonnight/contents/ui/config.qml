import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: root
    twinFormLayouts: parentLayout
    property alias formLayout: root

    property alias cfg_Petals: petals.checked
    property alias cfg_PetalAmount: amount.value
    property alias cfg_Wind: wind.value
    property alias cfg_Flicker: flicker.checked
    property alias cfg_Windows: windows.checked
    property alias cfg_PauseWhenCovered: pause.checked

    QQC2.CheckBox { id: petals; Kirigami.FormData.label: "Sakura petals:"; text: "Falling petals" }
    QQC2.Slider { id: amount; Kirigami.FormData.label: "Amount:"; enabled: petals.checked; from: 10; to: 100; stepSize: 5 }
    QQC2.Slider { id: wind; Kirigami.FormData.label: "Wind:"; enabled: petals.checked; from: 0; to: 100; stepSize: 5 }
    QQC2.CheckBox { id: flicker; Kirigami.FormData.label: "City:"; text: "Neon signs flicker now and then" }
    QQC2.CheckBox { id: windows; text: "Windows switch on and off" }
    QQC2.CheckBox {
        id: pause
        Kirigami.FormData.label: "Performance:"
        text: "Pause while a maximized or fullscreen window covers the desktop"
    }
}
