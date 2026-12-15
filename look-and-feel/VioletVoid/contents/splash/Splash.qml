import QtQuick

Rectangle {
    id: root
    color: "#0a0710"
    property int stage

    onStageChanged: {
        if (stage == 2) introAnimation.running = true
    }

    Image {
        anchors.fill: parent
        source: "images/background.jpg"
        fillMode: Image.PreserveAspectCrop
        opacity: 0.55
    }

    Item {
        id: content
        anchors.centerIn: parent
        width: 600; height: 300
        opacity: 0

        Text {
            id: title
            anchors.horizontalCenter: parent.horizontalCenter
            y: 40
            text: "V I O L E T V O I D"
            color: "#e8def5"
            font.pixelSize: 54
            font.weight: Font.Bold
            style: Text.Outline
            styleColor: "#7c3aed"
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: title.bottom
            anchors.topMargin: 10
            text: "PRESS START"
            color: "#c084fc"
            font.pixelSize: 18
            font.letterSpacing: 8
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                NumberAnimation { from: 1; to: 0.2; duration: 700 }
                NumberAnimation { from: 0.2; to: 1; duration: 700 }
            }
        }

        // loading bar
        Rectangle {
            id: track
            anchors.horizontalCenter: parent.horizontalCenter
            y: 220
            width: 420; height: 8; radius: 4
            color: "#1a1226"
            border.color: "#3a2650"
            Rectangle {
                height: parent.height; radius: 4
                width: Math.max(8, parent.width * Math.min(1, root.stage / 6))
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: "#7c3aed" }
                    GradientStop { position: 1; color: "#e879f9" }
                }
                Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
            }
        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0; to: 1
        duration: 800
        easing.type: Easing.InOutQuad
    }
}
