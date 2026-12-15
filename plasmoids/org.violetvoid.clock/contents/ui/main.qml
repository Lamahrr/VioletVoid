import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    property date now: new Date()
    property bool showSeconds: Plasmoid.configuration.showSeconds
    readonly property var cfg: Plasmoid.configuration
    readonly property var jpDays: ["日曜日", "月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日"]
    readonly property real dayProgress: (now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds()) / 86400

    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: root.now = new Date()
    }

    fullRepresentation: Item {
        id: face
        implicitWidth: 720
        implicitHeight: 280
        Layout.minimumWidth: 400
        Layout.minimumHeight: 180

        readonly property real s: Math.min(width / 720, height / 280)
        property bool hovered: mouse.containsMouse

        MouseArea {
            id: mouse
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: Plasmoid.configuration.showSeconds = !Plasmoid.configuration.showSeconds
        }

        Item {
            id: content
            anchors.fill: parent
            visible: false

            // time
            Row {
                id: timeRow
                anchors.horizontalCenter: parent.horizontalCenter
                y: 6 * face.s
                spacing: 0
                Text {
                    text: root.cfg.use12h ? Qt.formatTime(root.now, "hh AP").split(" ")[0] : Qt.formatTime(root.now, "HH")
                    color: "#f3eefa"
                    font.family: "Noto Sans"; font.weight: Font.Light
                    font.pixelSize: 150 * face.s
                }
                Text {
                    text: ":"
                    color: "#c084fc"
                    font.family: "Noto Sans"; font.weight: Font.Light
                    font.pixelSize: 150 * face.s
                    opacity: root.now.getSeconds() % 2 === 0 ? 1 : 0.35
                    Behavior on opacity { NumberAnimation { duration: 250 } }
                }
                Text {
                    text: Qt.formatTime(root.now, "mm")
                    color: "#f3eefa"
                    font.family: "Noto Sans"; font.weight: Font.Light
                    font.pixelSize: 150 * face.s
                }
                Text {
                    visible: root.showSeconds
                    anchors.bottom: parent.bottom
                    bottomPadding: 34 * face.s
                    leftPadding: 10 * face.s
                    text: Qt.formatTime(root.now, "ss")
                    color: "#c084fc"
                    font.family: "Fira Code"; font.weight: Font.Medium
                    font.pixelSize: 44 * face.s
                }
            }

            // date line
            Text {
                id: dateLine
                visible: root.cfg.showDate
                height: root.cfg.showDate ? implicitHeight : 0
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.top: timeRow.bottom
                anchors.topMargin: -14 * face.s
                text: Qt.formatDate(root.now, "ddd dd.MM.yyyy").toUpperCase() + (root.cfg.showJapaneseDay ? "   ·   " + root.jpDays[root.now.getDay()] : "")
                color: "#d8c8f0"
                font.family: "Noto Sans CJK JP"
                font.pixelSize: 24 * face.s
                font.letterSpacing: 4 * face.s
            }

            // day XP bar
            Item {
                id: xp
                visible: root.cfg.showDayXp
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.top: dateLine.bottom
                anchors.topMargin: 18 * face.s
                width: 460 * face.s
                height: 30 * face.s

                Text {
                    id: xpLabel
                    text: "DAY XP"
                    color: "#a78bce"
                    font.family: "Fira Code"; font.weight: Font.Bold
                    font.pixelSize: 15 * face.s
                    anchors.verticalCenter: track.verticalCenter
                }
                Rectangle {
                    id: track
                    anchors.left: xpLabel.right; anchors.leftMargin: 12 * face.s
                    anchors.right: pct.left; anchors.rightMargin: 12 * face.s
                    y: 6 * face.s
                    height: 10 * face.s
                    radius: height / 2
                    color: "#1a1226"
                    border.color: "#3a2650"
                    border.width: 1
                    Rectangle {
                        height: parent.height
                        radius: parent.radius
                        width: Math.max(height, parent.width * root.dayProgress)
                        gradient: Gradient {
                            orientation: Gradient.Horizontal
                            GradientStop { position: 0; color: "#7c3aed" }
                            GradientStop { position: 1; color: "#e879f9" }
                        }
                        Behavior on width { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } }
                    }
                }
                Text {
                    id: pct
                    anchors.right: parent.right
                    anchors.verticalCenter: track.verticalCenter
                    text: Math.floor(root.dayProgress * 100) + "%"
                    color: "#c084fc"
                    font.family: "Fira Code"; font.weight: Font.Bold
                    font.pixelSize: 15 * face.s
                }
            }
        }

        // neon glow
        MultiEffect {
            source: content
            anchors.fill: content
            shadowEnabled: true
            shadowColor: "#a855f7"
            shadowBlur: 1.0
            shadowHorizontalOffset: 0
            shadowVerticalOffset: 0
            shadowOpacity: face.hovered ? Math.min(1, root.cfg.glowStrength / 100 + 0.35) : root.cfg.glowStrength / 100
            blurMax: 48
            Behavior on shadowOpacity { NumberAnimation { duration: 250 } }
        }

        scale: face.hovered ? 1.03 : 1.0
        Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
    }
}
