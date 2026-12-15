import QtQuick
import QtQuick.Effects
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property var cfg: Plasmoid.configuration
    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property bool hasTrack: !!player && (player.track || "") !== ""
    readonly property bool playing: hasTrack && player.playbackStatus === Mpris.PlaybackStatus.Playing
    readonly property real lengthUs: hasTrack ? player.length : 0
    property real positionUs: hasTrack ? player.position : 0

    toolTipMainText: hasTrack ? player.track : "Now Playing"
    toolTipSubText: hasTrack ? (player.artist || player.identity || "") : "Nothing is playing"

    Timer {   // MPRIS only reports position on seeks – ask while playing
        interval: 1000; repeat: true; running: root.playing && root.cfg.showProgress
        onTriggered: { root.player.updatePosition(); root.positionUs = root.player.position }
    }
    Connections {
        target: root.player
        ignoreUnknownSignals: true
        function onPositionChanged() { root.positionUs = root.player.position }
    }

    function fmt(us) {
        const t = Math.max(0, Math.floor(us / 1e6))
        const m = Math.floor(t / 60), s = t % 60
        return m + ":" + (s < 10 ? "0" : "") + s
    }

    fullRepresentation: Item {
        id: face
        readonly property real baseW: 440
        readonly property real baseH: 132
        implicitWidth: baseW
        implicitHeight: baseH
        readonly property real s: Math.max(0.3, Math.min(width / baseW, height / baseH))
        opacity: root.hasTrack ? 1 : (root.cfg.hideWhenIdle ? 0 : root.cfg.idleOpacity / 100)
        Behavior on opacity { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } }

        // glass panel (same look as Continue)
        Rectangle {
            anchors.fill: parent
            radius: 16 * face.s
            color: "#a60a0710"
            border.color: root.playing ? "#5b3a80" : "#3a2650"
            border.width: 1
            Behavior on border.color { ColorAnimation { duration: 400 } }
            Rectangle {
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

        // ---------------- cover
        Item {
            id: coverBox
            visible: root.cfg.showCover
            x: 16 * face.s; y: 16 * face.s
            width: visible ? 100 * face.s : 0; height: 100 * face.s

            Rectangle {   // fallback when the player has no artwork
                anchors.fill: parent
                radius: 10 * face.s
                gradient: Gradient {
                    GradientStop { position: 0; color: "#3b1d5e" }
                    GradientStop { position: 1; color: "#7c3aed" }
                }
                Text {
                    anchors.centerIn: parent
                    text: "♪"
                    color: "#f3e8ff"
                    font.pixelSize: 44 * face.s
                }
            }
            Image {
                id: art
                anchors.fill: parent
                source: root.hasTrack ? (root.player.artUrl || "") : ""
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
                sourceSize: Qt.size(256, 256)
                visible: false
            }
            Rectangle {
                id: artMask
                anchors.fill: parent
                radius: 10 * face.s
                visible: false
                layer.enabled: true
            }
            MultiEffect {
                anchors.fill: parent
                source: art
                visible: art.status === Image.Ready
                maskEnabled: true
                maskSource: artMask
            }
            Rectangle {   // neon rim while playing
                anchors.fill: parent
                radius: 10 * face.s
                color: "transparent"
                border.width: 1
                border.color: root.playing ? "#a855f7" : "#3a2650"
            }
            MouseArea {
                anchors.fill: parent
                cursorShape: root.hasTrack && root.player.canRaise ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: if (root.hasTrack && root.player.canRaise) root.player.Raise()
            }
        }

        // ---------------- text + controls
        Item {
            id: info
            anchors.left: coverBox.right; anchors.leftMargin: 16 * face.s
            anchors.right: parent.right; anchors.rightMargin: 18 * face.s
            y: 14 * face.s
            height: parent.height - 28 * face.s

            Row {
                id: head
                spacing: 8 * face.s
                Text {
                    text: root.hasTrack ? "NOW PLAYING" : "NO SIGNAL"
                    color: "#9a88b5"
                    font.family: "Fira Code"; font.weight: Font.Bold
                    font.pixelSize: 10 * face.s
                    font.letterSpacing: 3 * face.s
                }
                Text {
                    text: root.hasTrack ? "再生中" : "静寂"
                    color: "#7a5fa0"
                    font.family: "Noto Sans CJK JP"
                    font.pixelSize: 10 * face.s
                }
            }
            // bouncing bars
            Row {
                anchors.right: parent.right
                anchors.bottom: head.bottom
                spacing: 2 * face.s
                visible: root.cfg.showVisualizer && root.hasTrack
                Repeater {
                    model: 5
                    delegate: Rectangle {
                        required property int index
                        width: 3 * face.s
                        anchors.bottom: parent.bottom
                        radius: 1
                        color: index % 2 ? "#e879f9" : "#a855f7"
                        property real level: 0.25
                        height: Math.max(2, 13 * face.s * level)
                        Behavior on level { NumberAnimation { duration: 140; easing.type: Easing.OutQuad } }
                        Timer {
                            interval: 150 + parent.index * 23
                            repeat: true
                            running: root.playing && root.cfg.showVisualizer
                            onTriggered: parent.level = 0.2 + Math.random() * 0.8
                            onRunningChanged: if (!running) parent.level = 0.25
                        }
                    }
                }
            }

            Text {
                id: title
                anchors.top: head.bottom; anchors.topMargin: 6 * face.s
                width: parent.width
                text: root.hasTrack ? root.player.track : "Play something ♪"
                color: "#f3e8ff"
                font.weight: Font.Bold
                font.pixelSize: 17 * face.s
                elide: Text.ElideRight
            }
            Text {
                id: artist
                anchors.top: title.bottom; anchors.topMargin: 2 * face.s
                width: parent.width
                text: root.hasTrack ? (root.player.artist || root.player.identity || "") : "Spotify · browser · any MPRIS player"
                color: "#c084fc"
                font.pixelSize: 13 * face.s
                elide: Text.ElideRight
            }

            // progress
            Item {
                id: progress
                visible: root.cfg.showProgress && root.hasTrack && root.lengthUs > 0
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 18 * face.s
                width: parent.width; height: 4 * face.s
                Rectangle { anchors.fill: parent; radius: height / 2; color: "#2a1d3d" }
                Rectangle {
                    height: parent.height; radius: height / 2
                    width: parent.width * Math.max(0, Math.min(1, root.positionUs / Math.max(1, root.lengthUs)))
                    Behavior on width { NumberAnimation { duration: 900 } }
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: "#7c3aed" }
                        GradientStop { position: 1; color: "#e879f9" }
                    }
                }
                MouseArea {   // click to seek
                    anchors.fill: parent; anchors.margins: -6 * face.s
                    enabled: root.player && root.player.canSeek
                    cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: mouse => {
                        root.player.position = Math.round(root.lengthUs * Math.max(0, Math.min(1, mouse.x / width)))
                        root.positionUs = root.player.position
                    }
                }
            }
            Text {
                visible: progress.visible
                anchors.left: parent.left; anchors.top: progress.bottom; anchors.topMargin: 4 * face.s
                text: root.fmt(root.positionUs)
                color: "#7a5fa0"; font.family: "Fira Code"; font.pixelSize: 10 * face.s
            }
            Text {
                visible: progress.visible
                anchors.right: parent.right; anchors.top: progress.bottom; anchors.topMargin: 4 * face.s
                text: root.fmt(root.lengthUs)
                color: "#7a5fa0"; font.family: "Fira Code"; font.pixelSize: 10 * face.s
            }
            Row {
                id: controls
                visible: root.cfg.showControls && root.hasTrack
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.verticalCenter: progress.visible ? progress.bottom : undefined
                anchors.verticalCenterOffset: progress.visible ? 11 * face.s : 0
                anchors.bottom: progress.visible ? undefined : parent.bottom
                spacing: 14 * face.s
                Repeater {
                    model: [
                        { icon: "media-skip-backward", act: "prev" },
                        { icon: root.playing ? "media-playback-pause" : "media-playback-start", act: "play" },
                        { icon: "media-skip-forward", act: "next" }
                    ]
                    delegate: Item {
                        required property var modelData
                        width: (modelData.act === "play" ? 22 : 16) * face.s
                        height: width
                        anchors.verticalCenter: parent.verticalCenter
                        readonly property bool usable: !root.player ? false
                            : modelData.act === "prev" ? root.player.canGoPrevious
                            : modelData.act === "next" ? root.player.canGoNext
                            : (root.player.canPause || root.player.canPlay)
                        opacity: usable ? 1 : 0.3
                        Kirigami.Icon {
                            anchors.fill: parent
                            source: parent.modelData.icon + "-symbolic"
                            isMask: true
                            color: btn.containsMouse ? "#f0abfc" : (parent.modelData.act === "play" ? "#e8def5" : "#9a88b5")
                        }
                        MouseArea {
                            id: btn
                            anchors.fill: parent; anchors.margins: -5 * face.s
                            hoverEnabled: true
                            enabled: parent.usable
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                const a = parent.modelData.act
                                if (a === "prev") root.player.Previous()
                                else if (a === "next") root.player.Next()
                                else root.player.PlayPause()
                            }
                        }
                    }
                }
            }
        }
    }
}
