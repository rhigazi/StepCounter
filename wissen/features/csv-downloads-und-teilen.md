---
type: Feature
title: CSV-Export in Downloads / Teilen-Dialog
description: Dokumentierte Folgeoption: Exportierte CSV nicht nur im App-Privatverzeichnis ablegen, sondern direkt in Downloads oder den Android-Teilen-Dialog geben.
tags: [features, csv, export, android, offen]
status: offen
priority: niedrig
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pdf
    title: Flet Sensor Overview (Getting the CSV Off Your Phone / optional share sheet)
    path: "../../Flet Sensor Overview.pdf"
  - id: readme
    title: README.md (CSV-Transfer)
    path: "../../README.md"
---

# Ziel

Den CSV-Export ohne USB oder `adb` direkt vom Telefon weitergeben zu können.

# Umsetzung

*Noch nicht umgesetzt.* Aktuell landet die CSV ausschließlich in `<App-Dokumente>/tracker_sessions/`; README beschreibt USB/MTP und `adb run-as` als Transferwege. Das PDF nennt als mögliche Verbesserung einen lokalen Datei-Picker/Share-Sheet bzw. Downloads-Ordner.

# Akzeptanzkriterien (Vorschlag für die Planung)

- CSV weiterhin lokal erzeugt (UTF-8 BOM, `;`), kein Cloud-/Netzwerkweg.
- Nutzer kann die Datei über Android-Teilen oder „Downloads" erreichen; Berechtigungen und Android-Versionen sind dokumentiert.

# Zugehörige User Stories & Aufgaben

- [US-7: Sessions als CSV lokal exportieren](/projekt/user-stories/us-7.md)
- [A16: CSV in Downloads / Teilen](/aufgaben/a16-csv-downloads-und-teilen.md)
