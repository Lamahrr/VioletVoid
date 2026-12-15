import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property var cfg_showCoverDefault
    property var cfg_showControlsDefault
    property var cfg_showProgressDefault
    property var cfg_showVisualizerDefault
    property var cfg_hideWhenIdleDefault
    property var cfg_idleOpacityDefault
    property alias cfg_showCover: showCover.checked
    property alias cfg_showControls: showControls.checked
    property alias cfg_showProgress: showProgress.checked
    property alias cfg_showVisualizer: showVisualizer.checked
    property alias cfg_hideWhenIdle: hideWhenIdle.checked
    property alias cfg_idleOpacity: idle.value

    Kirigami.FormLayout {
        QQC2.CheckBox { id: showCover; Kirigami.FormData.label: "Show:"; text: "Album cover" }
        QQC2.CheckBox { id: showControls; text: "Buttons (previous / play / next)" }
        QQC2.CheckBox { id: showProgress; text: "Progress bar" }
        QQC2.CheckBox { id: showVisualizer; text: "Bouncing bars while music plays" }
        QQC2.CheckBox { id: hideWhenIdle; Kirigami.FormData.label: "When nothing plays:"; text: "Hide the widget completely" }
        QQC2.Slider {
            id: idle
            Kirigami.FormData.label: "Idle opacity:"
            enabled: !hideWhenIdle.checked
            from: 10; to: 100; stepSize: 5
        }
    }
}
