/*
    VioletVoid – Neon Night (animated)
    SPDX-License-Identifier: GPL-2.0-or-later

    The picture is the static Neon Night wallpaper split into layers by wallpapers/build_animated.py:
    base.jpg (signs dimmed) + one cut-out per neon sign on top. Petals are GPU particles, windows
    are small rectangles in the wall colour that cover a lit window when it "switches off".
*/
import QtQuick
import QtQuick.Particles
import org.kde.plasma.plasmoid
import org.kde.taskmanager as TaskManager
import "layers.js" as Layers

WallpaperItem {
    id: root
    accentColor: "#a855f7"

    readonly property var cfg: root.configuration
    readonly property var layers: Layers.data
    readonly property bool running: !(cfg.PauseWhenCovered && covered) && Qt.application.state !== Qt.ApplicationSuspended

    // ------------------------------------------------------------ pause when the desktop is hidden
    TaskManager.VirtualDesktopInfo { id: vdInfo }
    TaskManager.ActivityInfo { id: actInfo }
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: true
        filterByActivity: true
        filterMinimized: true
        virtualDesktop: vdInfo.currentDesktop
        activity: actInfo.currentActivity
        filterByScreen: root.screenGeometry !== undefined
        screenGeometry: root.screenGeometry !== undefined ? root.screenGeometry : Qt.rect(0, 0, 0, 0)
    }
    property var screenGeometry: Plasmoid.containment ? Plasmoid.containment.screenGeometry : undefined
    // count covering windows fresh every time something changes – an incremental counter can drift
    // (a window counted twice at start-up) and would then keep the animation paused forever
    property bool covered: false
    function recount() {
        let c = false
        for (let i = 0; i < coverWatch.count; i++) {
            const o = coverWatch.objectAt(i)
            if (o && o.covering) { c = true; break }
        }
        covered = c
    }
    Instantiator {
        id: coverWatch
        model: tasks
        delegate: QtObject {
            readonly property bool covering: model.IsMaximized === true || model.IsFullScreen === true
            onCoveringChanged: Qt.callLater(root.recount)
        }
        onObjectAdded: Qt.callLater(root.recount)
        onObjectRemoved: Qt.callLater(root.recount)
    }

    // ------------------------------------------------------------ scene, scaled like "crop" fill
    Rectangle { anchors.fill: parent; color: "#06030c" }

    Item {
        id: scene
        width: root.layers.width
        height: root.layers.height
        readonly property real k: Math.max(root.width / width, root.height / height)
        transformOrigin: Item.TopLeft
        scale: k
        x: (root.width - width * k) / 2
        y: (root.height - height * k) / 2

        Image {
            anchors.fill: parent
            source: "../images/base.jpg"
            asynchronous: true
            cache: false
            smooth: true
            sourceSize: Qt.size(scene.width, scene.height)
        }

        // ---------------- windows: a cover in the wall colour fades in = window goes dark
        Repeater {
            id: winRep
            model: root.cfg.Windows ? root.layers.windows : []
            delegate: Rectangle {
                required property var modelData
                x: modelData.x; y: modelData.y; width: modelData.w; height: modelData.h
                color: modelData.c
                opacity: 0
                property bool dark: false
                Behavior on opacity { NumberAnimation { duration: 450; easing.type: Easing.OutQuad } }
                onDarkChanged: opacity = dark ? 1 : 0
            }
        }
        Timer {
            interval: 700
            repeat: true
            running: root.running && root.cfg.Windows && winRep.count > 0
            onTriggered: {
                // keep roughly a fifth of the animated windows dark, swap one at a time
                const n = winRep.count
                const it = winRep.itemAt(Math.floor(Math.random() * n))
                if (!it) return
                let dark = 0
                for (let i = 0; i < n; i++) if (winRep.itemAt(i) && winRep.itemAt(i).dark) dark++
                if (it.dark || dark < n * 0.2) it.dark = !it.dark
                interval = 400 + Math.random() * 1400
            }
        }

        // ---------------- neon signs
        Repeater {
            model: root.layers.signs
            delegate: Image {
                id: sign
                required property var modelData
                required property int index
                x: modelData.x; y: modelData.y; width: modelData.w; height: modelData.h
                source: "../images/" + modelData.src
                asynchronous: true
                smooth: true
                opacity: 1

                property var steps: []
                function stutter() {
                    // a short broken-tube stutter, sometimes followed by a longer blackout
                    const s = []
                    const flashes = 2 + Math.floor(Math.random() * 4)
                    for (let i = 0; i < flashes; i++) {
                        s.push([0.05 + Math.random() * 0.25, 30 + Math.random() * 70])
                        s.push([0.7 + Math.random() * 0.3, 40 + Math.random() * 120])
                    }
                    if (Math.random() < 0.25) {
                        s.push([0.04, 600 + Math.random() * 1800])
                        s.push([0.6, 60]); s.push([0.1, 50])
                    }
                    s.push([1, 0])
                    steps = s
                    stepTimer.restart()
                }
                Timer {
                    id: stepTimer
                    interval: 1
                    onTriggered: {
                        if (sign.steps.length === 0) return
                        const st = sign.steps.shift()
                        sign.opacity = st[0]
                        if (sign.steps.length) { interval = st[1]; start() } else interval = 1
                    }
                }
                Timer {
                    interval: 3000 + Math.random() * 12000
                    repeat: true
                    running: root.running && root.cfg.Flicker
                    onTriggered: {
                        // each sign flickers on its own schedule, some more than others
                        if (Math.random() < (sign.index % 2 ? 0.35 : 0.55)) sign.stutter()
                        interval = 4000 + Math.random() * 16000
                    }
                    onRunningChanged: if (!running) { stepTimer.stop(); sign.steps = []; sign.opacity = 1 }
                }
            }
        }

        // ---------------- sakura petals
        ParticleSystem {
            id: petals
            anchors.fill: parent
            running: root.cfg.Petals
            paused: !root.running
        }
        readonly property real wind: root.cfg.Wind / 100
        readonly property real amount: root.cfg.PetalAmount / 100

        // far, small and soft
        ImageParticle {
            system: petals; groups: ["far"]
            source: "../images/petal_blur.png"
            color: "#d79be8"; colorVariation: 0.08
            alpha: 0.55
            rotationVariation: 180; rotationVelocityVariation: 70
            entryEffect: ImageParticle.Fade
        }
        // near, crisp
        ImageParticle {
            system: petals; groups: ["near"]
            source: "../images/petal.png"
            color: "#ffc4e6"; colorVariation: 0.1
            alpha: 0.9
            rotationVariation: 180; rotationVelocityVariation: 110
            entryEffect: ImageParticle.Fade
        }
        // very close and out of focus, rare
        ImageParticle {
            system: petals; groups: ["close"]
            source: "../images/petal_blur.png"
            color: "#f0b0dc"
            alpha: 0.45
            rotationVariation: 180; rotationVelocityVariation: 60
            entryEffect: ImageParticle.Fade
        }

        Emitter {
            system: petals; group: "far"
            x: 0; y: -60; width: scene.width * (1 + scene.wind * 0.6); height: 1
            emitRate: 3.2 * scene.amount * 3
            lifeSpan: 20000
            size: 22; sizeVariation: 8
            velocity: AngleDirection { angle: 100 + scene.wind * 35; angleVariation: 12; magnitude: 90 + scene.wind * 60; magnitudeVariation: 25 }
        }
        Emitter {
            system: petals; group: "near"
            x: 0; y: -80; width: scene.width * (1 + scene.wind * 0.6); height: 1
            emitRate: 2.0 * scene.amount * 3
            lifeSpan: 16000
            size: 46; sizeVariation: 16
            velocity: AngleDirection { angle: 100 + scene.wind * 35; angleVariation: 15; magnitude: 150 + scene.wind * 110; magnitudeVariation: 40 }
            acceleration: AngleDirection { angle: 90; magnitude: 4 }
        }
        Emitter {
            system: petals; group: "close"
            x: 0; y: -200; width: scene.width * (1 + scene.wind * 0.6); height: 1
            emitRate: 0.12 * scene.amount * 3
            lifeSpan: 9000
            size: 150; sizeVariation: 40
            velocity: AngleDirection { angle: 105 + scene.wind * 35; angleVariation: 10; magnitude: 320 + scene.wind * 160 }
        }
        // the sway of a falling petal
        Wander {
            system: petals
            xVariance: 140 + scene.wind * 120
            pace: 160
            affectedParameter: Wander.Velocity
        }
        // drop petals that left the picture
        Age {
            system: petals
            x: -400; y: scene.height + 120; width: scene.width + 800; height: 200
            lifeLeft: 0
        }
    }
}
