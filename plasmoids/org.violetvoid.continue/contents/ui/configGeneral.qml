import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property var cfg_gameCountDefault
    property var cfg_showTitlesDefault
    property var cfg_showPlaytimeDefault
    property var cfg_steamPathDefault
    property var cfg_useSteamDefault
    property var cfg_useLutrisDefault
    property var cfg_lutrisPathDefault
    property var cfg_showSourceBadgeDefault
    property var cfg_useShortcutsDefault
    property var cfg_useHeroicDefault
    property var cfg_heroicPathDefault
    property alias cfg_gameCount: count.value
    property alias cfg_showTitles: showTitles.checked
    property alias cfg_showPlaytime: showPlaytime.checked
    property alias cfg_steamPath: steamPath.text
    property alias cfg_useSteam: useSteam.checked
    property alias cfg_useLutris: useLutris.checked
    property alias cfg_lutrisPath: lutrisPath.text
    property alias cfg_showSourceBadge: showBadge.checked
    property alias cfg_useShortcuts: useShortcuts.checked
    property alias cfg_useHeroic: useHeroic.checked
    property alias cfg_heroicPath: heroicPath.text

    Kirigami.FormLayout {
        QQC2.CheckBox { id: useSteam; Kirigami.FormData.label: "Launchers:"; text: "Steam" }
        QQC2.CheckBox { id: useShortcuts; enabled: useSteam.checked; leftPadding: Kirigami.Units.gridUnit; text: "incl. non-Steam games (EmuDeck, ROM Manager, …)" }
        QQC2.CheckBox { id: useLutris; text: "Lutris" }
        QQC2.CheckBox { id: useHeroic; text: "Heroic (Epic, GOG, Amazon)" }
        QQC2.SpinBox { id: count; Kirigami.FormData.label: "Games shown:"; from: 1; to: 5 }
        QQC2.CheckBox { id: showTitles; Kirigami.FormData.label: "Cards:"; text: "Show game titles" }
        QQC2.CheckBox { id: showPlaytime; text: "Show playtime" }
        QQC2.CheckBox { id: showBadge; text: "Show launcher badge (STEAM / LUTRIS / HEROIC)" }
        QQC2.TextField {
            id: steamPath
            Kirigami.FormData.label: "Steam folder:"
            enabled: useSteam.checked
            placeholderText: "auto-detect (native + Flatpak)"
        }
        QQC2.TextField {
            id: lutrisPath
            Kirigami.FormData.label: "Lutris folder:"
            enabled: useLutris.checked
            placeholderText: "auto-detect (native + Flatpak)"
        }
        QQC2.TextField {
            id: heroicPath
            Kirigami.FormData.label: "Heroic folder:"
            enabled: useHeroic.checked
            placeholderText: "auto-detect (native + Flatpak)"
        }
    }
}
