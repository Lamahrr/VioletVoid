import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property var cfg_showCpuDefault
    property var cfg_showGpuDefault
    property var cfg_showVramDefault
    property var cfg_showRamDefault
    property var cfg_showTempsDefault
    property var cfg_showHeaderDefault
    property var cfg_idleOpacityDefault
    property var cfg_gpuIdDefault
    property alias cfg_showCpu: showCpu.checked
    property alias cfg_showGpu: showGpu.checked
    property alias cfg_showVram: showVram.checked
    property alias cfg_showRam: showRam.checked
    property alias cfg_showTemps: showTemps.checked
    property alias cfg_showHeader: showHeader.checked
    property alias cfg_idleOpacity: idle.value
    property alias cfg_gpuId: gpuId.text

    Kirigami.FormLayout {
        QQC2.CheckBox { id: showCpu; Kirigami.FormData.label: "Rows:"; text: "CPU" }
        QQC2.CheckBox { id: showGpu; text: "GPU" }
        QQC2.CheckBox { id: showVram; text: "VRAM" }
        QQC2.CheckBox { id: showRam; text: "RAM" }
        QQC2.CheckBox { id: showTemps; Kirigami.FormData.label: "Extras:"; text: "Show temperatures" }
        QQC2.CheckBox { id: showHeader; text: "Show header (SYS · ステータス)" }
        QQC2.Slider {
            id: idle
            Kirigami.FormData.label: "Opacity when idle:"
            from: 10; to: 100; stepSize: 5
            implicitWidth: Kirigami.Units.gridUnit * 14
        }
        QQC2.TextField {
            id: gpuId
            Kirigami.FormData.label: "GPU sensor:"
            placeholderText: "gpu0"
        }
        QQC2.Label {
            text: "Use gpu0, gpu1, … (run `kstatsviewer --list | grep ^gpu/` to see yours)"
            font: Kirigami.Theme.smallFont
            opacity: 0.7
        }
    }
}
