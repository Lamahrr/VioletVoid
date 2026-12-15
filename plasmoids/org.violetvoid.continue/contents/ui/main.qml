import QtQuick
import QtQuick.Effects
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    property var games: []
    property string error: ""
    readonly property var cfg: Plasmoid.configuration
    readonly property int count: Math.max(1, Math.min(5, cfg.gameCount))
    onCountChanged: refresh()
    Connections {
        target: Plasmoid.configuration
        function onSteamPathChanged() { root.refresh() }
        function onLutrisPathChanged() { root.refresh() }
        function onUseSteamChanged() { root.refresh() }
        function onUseLutrisChanged() { root.refresh() }
        function onUseShortcutsChanged() { root.refresh() }
        function onUseHeroicChanged() { root.refresh() }
        function onHeroicPathChanged() { root.refresh() }
    }
    readonly property string script: Qt.resolvedUrl("../code/recent_games.py").toString().replace("file://", "")

    P5Support.DataSource {
        id: exec
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => {
            try { var r = JSON.parse(data["stdout"]); root.games = r.games; root.error = r.error } catch (e) { root.error = "script" }
            disconnectSource(source)
        }
    }
    function q(v) { return "'" + String(v || "").replace(/'/g, "") + "'" }
    function refresh() {
        var src = [];
        if (cfg.useSteam) src.push("steam");
        if (cfg.useSteam && cfg.useShortcuts) src.push("shortcuts");
        if (cfg.useLutris) src.push("lutris");
        if (cfg.useHeroic) src.push("heroic");
        exec.connectSource("python3 " + q(root.script) + " --count " + count
                           + " --sources " + q(src.join(",")) + " --steam-path " + q(cfg.steamPath)
                           + " --lutris-path " + q(cfg.lutrisPath) + " --heroic-path " + q(cfg.heroicPath)
                           + " # " + Date.now())
    }
    Timer { interval: 60000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.refresh() }

    function hours(min) {
        return min >= 60 ? Math.round(min / 60) + " h" : (min < 1 ? "< 1 min" : min + " min")
    }

    fullRepresentation: Item {
        id: face
        readonly property real baseW: 44 + root.count * 130 + (root.count - 1) * 16
        implicitWidth: baseW
        implicitHeight: 330
        Layout.minimumWidth: 300
        Layout.minimumHeight: 220
        readonly property real s: Math.max(0.3, Math.min(width / baseW, height / 330))

        // glass panel
        Rectangle {
            anchors.fill: parent
            radius: 16 * face.s
            color: "#a60a0710"
            border.color: "#3a2650"
            border.width: 1
            Rectangle {   // top accent line
                anchors.top: parent.top; anchors.topMargin: -1
                anchors.horizontalCenter: parent.horizontalCenter
                width: parent.width * 0.4; height: 2
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: "transparent" }
                    GradientStop { position: 0.5; color: "#c084fc" }
                    GradientStop { position: 1; color: "transparent" }
                }
            }
        }

        // header
        Item {
            id: header
            x: 22 * face.s; y: 16 * face.s
            width: parent.width - 44 * face.s; height: 28 * face.s
            Row {
                spacing: 10 * face.s
                anchors.verticalCenter: parent.verticalCenter
                Text {
                    text: "▶"
                    color: "#c084fc"
                    font.pixelSize: 13 * face.s
                    anchors.verticalCenter: parent.verticalCenter
                    SequentialAnimation on opacity {
                        loops: Animation.Infinite
                        NumberAnimation { from: 1; to: 0.3; duration: 900 }
                        NumberAnimation { from: 0.3; to: 1; duration: 900 }
                    }
                }
                Text {
                    text: "CONTINUE"
                    color: "#e8def5"
                    font.family: "Fira Code"; font.weight: Font.Bold
                    font.pixelSize: 16 * face.s
                    font.letterSpacing: 4 * face.s
                }
            }
            Text {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                text: "つづける"
                color: "#7a5fa0"
                font.family: "Noto Sans CJK JP"
                font.pixelSize: 14 * face.s
            }
        }

        Row {
            id: shelf
            anchors.top: header.bottom
            anchors.topMargin: 16 * face.s
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 16 * face.s

            Repeater {
                model: root.games
                delegate: Item {
                    id: card
                    required property var modelData
                    width: 130 * face.s
                    height: 250 * face.s
                    property bool hovered: ma.containsMouse

                    Item {
                        id: coverBox
                        width: parent.width
                        height: 195 * face.s
                        scale: card.hovered ? 1.06 : 1.0
                        transformOrigin: Item.Bottom
                        Behavior on scale { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }

                        // glow behind
                        Rectangle {
                            anchors.fill: parent
                            anchors.margins: -2
                            radius: 10 * face.s
                            color: "transparent"
                            border.color: "#c084fc"
                            border.width: 2
                            opacity: card.hovered ? 1 : 0
                            Behavior on opacity { NumberAnimation { duration: 180 } }
                            layer.enabled: true
                            layer.effect: MultiEffect { blurEnabled: true; blur: 0.6; brightness: 0.3 }
                        }

                        Image {
                            id: img
                            anchors.fill: parent
                            source: card.modelData.cover
                            fillMode: Image.PreserveAspectCrop
                            asynchronous: true
                            visible: false
                            layer.enabled: true
                        }
                        // placeholder when no cover
                        Rectangle {
                            id: ph
                            anchors.fill: parent
                            visible: false
                            layer.enabled: true
                            gradient: Gradient {
                                GradientStop { position: 0; color: "#2a1745" }
                                GradientStop { position: 1; color: "#7c3aed" }
                            }
                            Text {
                                anchors.fill: parent; anchors.margins: 10
                                text: card.modelData.name
                                color: "#f3eefa"
                                wrapMode: Text.Wrap
                                horizontalAlignment: Text.AlignHCenter
                                verticalAlignment: Text.AlignVCenter
                                font.family: "Fira Code"; font.weight: Font.Bold
                                font.pixelSize: 15 * face.s
                            }
                        }
                        Rectangle {
                            id: mask
                            anchors.fill: parent
                            radius: 8 * face.s
                            visible: false
                            layer.enabled: true
                        }
                        MultiEffect {
                            anchors.fill: parent
                            source: card.modelData.cover && img.status === Image.Ready ? img : ph
                            maskEnabled: true
                            maskSource: mask
                            maskThresholdMin: 0.5
                            maskSpreadAtMin: 1.0
                            brightness: card.hovered ? 0.05 : -0.08
                            Behavior on brightness { NumberAnimation { duration: 180 } }
                        }
                        // launcher badge
                        Rectangle {
                            visible: root.cfg.showSourceBadge && !!card.modelData.source
                            x: 6 * face.s; y: 6 * face.s
                            width: badgeText.implicitWidth + 10 * face.s
                            height: badgeText.implicitHeight + 4 * face.s
                            radius: height / 2
                            color: "#cc0a0710"
                            border.color: ({ lutris: "#f59e0b", heroic: "#22d3ee" })[card.modelData.source] || "#a855f7"
                            border.width: 1
                            opacity: card.hovered ? 1 : 0.7
                            Behavior on opacity { NumberAnimation { duration: 160 } }
                            Text {
                                id: badgeText
                                anchors.centerIn: parent
                                text: (card.modelData.source || "").toUpperCase()
                                color: "#e8def5"
                                font.family: "Fira Code"; font.weight: Font.Bold
                                font.pixelSize: 9 * face.s
                                font.letterSpacing: 1
                            }
                        }
                        // play badge on hover
                        Rectangle {
                            anchors.centerIn: parent
                            width: 44 * face.s; height: width; radius: width / 2
                            color: "#cc7c3aed"
                            border.color: "#e9d5ff"; border.width: 1
                            opacity: card.hovered ? 1 : 0
                            scale: card.hovered ? 1 : 0.7
                            Behavior on opacity { NumberAnimation { duration: 160 } }
                            Behavior on scale { NumberAnimation { duration: 160; easing.type: Easing.OutBack } }
                            Text {
                                anchors.centerIn: parent
                                anchors.horizontalCenterOffset: 2 * face.s
                                text: "▶"; color: "white"
                                font.pixelSize: 18 * face.s
                            }
                        }
                    }

                    Text {
                        id: title
                        visible: root.cfg.showTitles
                        anchors.top: coverBox.bottom
                        anchors.topMargin: 10 * face.s
                        width: parent.width
                        text: card.modelData.name
                        elide: Text.ElideRight
                        color: card.hovered ? "#ffffff" : "#d8c8f0"
                        font.family: "Noto Sans"; font.weight: Font.DemiBold
                        font.pixelSize: 13 * face.s
                    }
                    Text {
                        visible: root.cfg.showPlaytime
                        anchors.top: root.cfg.showTitles ? title.bottom : coverBox.bottom
                        anchors.topMargin: (root.cfg.showTitles ? 2 : 10) * face.s
                        text: root.hours(card.modelData.playtimeMin)
                        color: "#a78bce"
                        font.family: "Fira Code"
                        font.pixelSize: 11 * face.s
                    }

                    MouseArea {
                        id: ma
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: Qt.openUrlExternally(card.modelData.launch)
                    }
                }
            }
        }

        Text {
            visible: root.games.length === 0
            anchors.centerIn: parent
            horizontalAlignment: Text.AlignHCenter
            text: root.error === "nolauncher" ? "NO LAUNCHER FOUND\ncheck the launchers in settings" : "NO SAVE DATA"
            color: "#7a5fa0"
            font.family: "Fira Code"; font.pixelSize: 16 * face.s
            font.letterSpacing: 4
        }
    }
}
