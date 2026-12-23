---
type: Feature Overview
title: Features-Überblick — Step & GPS Tracker
description: Zeigt für jedes Feature, ob es umgesetzt ist oder noch offen, mit Priorität, User Story und Verweis auf die zugehörige Aufgabe.
tags: [features, steuerung, stepcounter]
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Statuswerte

`offen` · `in Umsetzung` · `umgesetzt` · `pausiert`

# Regeln

* Jeder Eintrag verlinkt auf seine Feature-Datei unter `/features/` und auf die zugehörigen Aufgaben unter `/aufgaben/`.
* Jeder Feature-Eintrag trägt eine Priorität (`hoch`/`mittel`/`niedrig`); die Planung leitet daraus Reihenfolge und Meilensteine ab.
* Zu jedem Punkt müssen die Aufgaben so dokumentiert sein, dass ein `coder` sie eigenständig abarbeiten kann (siehe [Phasenmodell](/projekt/phasen.md)).
* Jede Umsetzung wird hier eingetragen und ins [Projekt-Log](/log.md) protokolliert.
* Grundlage des Ist-Stands: [Projektkonzept](/projekt/konzept.md), [Technische Spec](/projekt/technische-spec.md), [User Stories](/projekt/user-stories/index.md), `README.md` und `tests/test_tracker.py` (31 Tests grün).

# Offene Features

*Aus den Quellen dokumentierte Folgeoptionen — noch nicht umgesetzt, bewusst für die spätere systematische Erweiterung vorgemerkt:*

| Feature | Priorität | User Story | Aufgabe |
|---|---|---|---|
| [Hardware-Schrittzähler (TYPE_STEP_COUNTER)](/features/os-schrittzaehler.md) | mittel | [US-2](/projekt/user-stories/us-2.md) | [A14](/aufgaben/a14-os-schrittzaehler.md) |
| [Offline-Kartenansicht](/features/offline-kartenansicht.md) | niedrig | [US-12](/projekt/user-stories/us-12.md) | [A15](/aufgaben/a15-offline-kartenansicht.md) |
| [CSV-Export in Downloads / Teilen-Dialog](/features/csv-downloads-und-teilen.md) | niedrig | [US-7](/projekt/user-stories/us-7.md) | [A16](/aufgaben/a16-csv-downloads-und-teilen.md) |

# Umgesetzte Features

| Feature | Priorität | Status | User Stories | Aufgaben |
|---|---|---|---|---|
| [Projektgerüst, Abhängigkeiten & Android-Permissions](/features/projektgeruest-und-android-permissions.md) | hoch | umgesetzt | — | [A1](/aufgaben/a1-projektgeruest-und-permissions.md) |
| [Datenmodell & lokale JSON-Persistenz](/features/lokale-persistenz.md) | hoch | umgesetzt | [US-6](/projekt/user-stories/us-6.md) | [A2](/aufgaben/a2-datenmodell-und-speicherung.md) |
| [Tracking-Lifecycle (Start/Pause/Resume/Stop)](/features/tracking-lifecycle.md) | hoch | umgesetzt | [US-1](/projekt/user-stories/us-1.md) | [A3](/aufgaben/a3-tracking-lifecycle.md) |
| [Schritterkennung & Kalibrierung](/features/schrittzaehlung.md) | hoch | umgesetzt | [US-2](/projekt/user-stories/us-2.md) | [A4](/aufgaben/a4-schritterkennung.md) |
| [GPS-Telemetrie & Haversine-Distanz](/features/gps-telemetrie-und-distanz.md) | hoch | umgesetzt | [US-3](/projekt/user-stories/us-3.md), [US-4](/projekt/user-stories/us-4.md) | [A5](/aufgaben/a5-gps-sampling-und-distanz.md) |
| [Live-Dashboard & Snapshot-Log](/features/live-dashboard.md) | hoch | umgesetzt | [US-5](/projekt/user-stories/us-5.md) | [A6](/aufgaben/a6-live-dashboard.md) |
| [History, JSON-Inspektor & Clear All](/features/history-und-clear-all.md) | mittel | umgesetzt | [US-8](/projekt/user-stories/us-8.md) | [A7](/aufgaben/a7-history-und-clear-all.md) |
| [Lokaler CSV-Export](/features/csv-export.md) | hoch | umgesetzt | [US-7](/projekt/user-stories/us-7.md) | [A8](/aufgaben/a8-csv-export.md) |
| [Statistiken & Diagramme](/features/statistiken.md) | mittel | umgesetzt | [US-9](/projekt/user-stories/us-9.md) | [A9](/aufgaben/a9-statistiken.md) |
| [Settings & Persistenz](/features/settings.md) | mittel | umgesetzt | [US-10](/projekt/user-stories/us-10.md) | [A10](/aufgaben/a10-settings-und-persistenz.md) |
| [Tests & APK-Build](/features/tests-und-build.md) | hoch | umgesetzt | [US-1](/projekt/user-stories/us-1.md)–[US-10](/projekt/user-stories/us-10.md) | [A11](/aufgaben/a11-tests-und-build.md) |
| [Dokumentation & Colab-Build](/features/dokumentation-und-colab.md) | mittel | umgesetzt | — | [A12](/aufgaben/a12-dokumentation-und-colab.md) |
| [Native Hintergrundzuverlässigkeit (Foreground Service)](/features/native-foreground-service.md) | mittel | umgesetzt (Gerätetest T2 ausstehend) | [US-11](/projekt/user-stories/us-11.md) | [A13](/aufgaben/a13-native-foreground-service.md) |
