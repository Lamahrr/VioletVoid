import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_gameCount: count.value
    property alias cfg_showTitles: showTitles.checked
    property alias cfg_showPlaytime: showPlaytime.checked
    property alias cfg_steamPath: steamPath.text

    Kirigami.FormLayout {
        QQC2.SpinBox { id: count; Kirigami.FormData.label: "Games shown:"; from: 1; to: 5 }
        QQC2.CheckBox { id: showTitles; Kirigami.FormData.label: "Cards:"; text: "Show game titles" }
        QQC2.CheckBox { id: showPlaytime; text: "Show playtime" }
        QQC2.TextField {
            id: steamPath
            Kirigami.FormData.label: "Steam folder:"
            placeholderText: "auto-detect (native + Flatpak)"
        }
    }
}
