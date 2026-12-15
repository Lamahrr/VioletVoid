import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property var cfg_showSecondsDefault
    property var cfg_use12hDefault
    property var cfg_showDateDefault
    property var cfg_showJapaneseDayDefault
    property var cfg_showDayXpDefault
    property var cfg_glowStrengthDefault
    property alias cfg_showSeconds: showSeconds.checked
    property alias cfg_use12h: use12h.checked
    property alias cfg_showDate: showDate.checked
    property alias cfg_showJapaneseDay: showJapaneseDay.checked
    property alias cfg_showDayXp: showDayXp.checked
    property alias cfg_glowStrength: glow.value

    Kirigami.FormLayout {
        QQC2.CheckBox { id: showSeconds; Kirigami.FormData.label: "Time:"; text: "Show seconds (or click the clock)" }
        QQC2.CheckBox { id: use12h; text: "12-hour format" }
        QQC2.CheckBox { id: showDate; Kirigami.FormData.label: "Date:"; text: "Show date line" }
        QQC2.CheckBox { id: showJapaneseDay; enabled: showDate.checked; text: "Show Japanese weekday (火曜日)" }
        QQC2.CheckBox { id: showDayXp; Kirigami.FormData.label: "Extras:"; text: "Show DAY XP bar (progress of the day)" }
        QQC2.Slider {
            id: glow
            Kirigami.FormData.label: "Neon glow:"
            from: 0; to: 100; stepSize: 5
            implicitWidth: Kirigami.Units.gridUnit * 14
        }
    }
}
