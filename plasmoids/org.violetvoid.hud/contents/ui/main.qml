import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    Sensors.Sensor { id: cpu;   sensorId: "cpu/all/usage";               updateRateLimit: 2000 }
    Sensors.Sensor { id: cpuT;  sensorId: "cpu/all/maximumTemperature";  updateRateLimit: 2000 }
    readonly property var cfg: Plasmoid.configuration
    readonly property string gpuBase: "gpu/" + (cfg.gpuId || "gpu0") + "/"
    Sensors.Sensor { id: gpu;   sensorId: root.gpuBase + "usage";        updateRateLimit: 2000 }
    Sensors.Sensor { id: gpuT;  sensorId: root.gpuBase + "temperature";  updateRateLimit: 2000 }
    Sensors.Sensor { id: vram;  sensorId: root.gpuBase + "usedPercent";  updateRateLimit: 2000 }
    Sensors.Sensor { id: ram;   sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }

    function num(v) { var n = Number(v); return isNaN(n) ? 0 : n }

    fullRepresentation: Item {
        id: face
        implicitWidth: 270
        implicitHeight: 150
        Layout.minimumWidth: 200
        Layout.minimumHeight: 110
        readonly property real s: Math.min(width / 270, height / 150)
        property bool hovered: ma.containsMouse

        opacity: hovered ? 1.0 : root.cfg.idleOpacity / 100
        Behavior on opacity { NumberAnimation { duration: 300 } }

        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true }

        Column {
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            width: parent.width
            spacing: 8 * face.s

            // header
            Item {
                visible: root.cfg.showHeader
                width: parent.width; height: 16 * face.s
                Text {
                    id: hdr
                    anchors.right: parent.right
                    text: "SYS · ステータス"
                    color: "#a78bce"
                    font.family: "Noto Sans CJK JP"; font.pixelSize: 11 * face.s
                    font.letterSpacing: 2 * face.s
                }
                Rectangle {
                    anchors.right: hdr.left; anchors.rightMargin: 10 * face.s
                    anchors.verticalCenter: hdr.verticalCenter
                    width: parent.width - hdr.width - 10 * face.s; height: 1
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: "transparent" }
                        GradientStop { position: 1; color: "#5b3a85" }
                    }
                }
            }

            Repeater {
                model: {
                    var t = root.cfg.showTemps, rows = [];
                    if (root.cfg.showCpu)  rows.push({ label: "CPU",  value: root.num(cpu.value),  temp: t ? root.num(cpuT.value) : -1 });
                    if (root.cfg.showGpu)  rows.push({ label: "GPU",  value: root.num(gpu.value),  temp: t ? root.num(gpuT.value) : -1 });
                    if (root.cfg.showVram) rows.push({ label: "VRAM", value: root.num(vram.value), temp: -1 });
                    if (root.cfg.showRam)  rows.push({ label: "RAM",  value: root.num(ram.value),  temp: -1 });
                    return rows;
                }
                delegate: Item {
                    required property var modelData
                    width: parent.width
                    height: 16 * face.s

                    Text {
                        id: lbl
                        width: 46 * face.s
                        text: modelData.label
                        color: "#a78bce"
                        font.family: "Fira Code"; font.weight: Font.Medium
                        font.pixelSize: 12 * face.s
                        anchors.verticalCenter: parent.verticalCenter
                    }
                    Rectangle {
                        id: track
                        anchors.left: lbl.right
                        anchors.right: vals.left; anchors.rightMargin: 12 * face.s
                        anchors.verticalCenter: parent.verticalCenter
                        height: 3 * face.s
                        radius: height / 2
                        color: "#2a1d3d"
                        Rectangle {
                            height: parent.height; radius: parent.radius
                            width: parent.width * Math.min(1, modelData.value / 100)
                            color: modelData.value > 85 ? "#f472b6" : "#a855f7"
                            Behavior on width { NumberAnimation { duration: 700; easing.type: Easing.OutCubic } }
                        }
                    }
                    Row {
                        id: vals
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 8 * face.s
                        Text {
                            width: 36 * face.s
                            horizontalAlignment: Text.AlignRight
                            text: Math.round(modelData.value) + "%"
                            color: "#e8def5"
                            font.family: "Fira Code"; font.pixelSize: 12 * face.s
                        }
                        Text {
                            width: 34 * face.s
                            horizontalAlignment: Text.AlignRight
                            text: modelData.temp > 0 ? Math.round(modelData.temp) + "°" : ""
                            color: modelData.temp > 80 ? "#f43f5e" : "#c084fc"
                            font.family: "Fira Code"; font.pixelSize: 12 * face.s
                        }
                    }
                }
            }
        }
    }
}
