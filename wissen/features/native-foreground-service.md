---
type: Feature
title: Native Hintergrundzuverlässigkeit (Foreground Service)
description: Dokumentierte Folgeoption: Android-Foreground-Service für zuverlässige GPS-/Sensor-Aufzeichnung bei ausgeschaltetem Display.
tags: [features, android, hintergrund, offen]
status: offen
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pdf
    title: Flet Sensor Overview (Background execution / Doze-Hinweise)
    path: "../../Flet Sensor Overview.pdf"
  - id: readme
    title: README.md (Bekannte Grenzen)
    path: "../../README.md"
---

# Ziel

Aufzeichnung auch bei längerem Lauf mit gesperrtem Bildschirm ohne GPS-/Sensor-Lücken fortsetzen, statt auf `Wakelock` und „Uneingeschränkt" zu vertrauen.

# Umsetzung

*Noch nicht umgesetzt.* Ausgangspunkt ist die dokumentierte Grenze: Android Doze drosselt `asyncio`-Timer und Sensor-Callbacks; ein nativer Foreground Service bzw. ein Background-Location-Plugin wäre nötig (PDF: „native foreground service", README: „Bekannte Grenzen").

# Akzeptanzkriterien (Vorschlag für die Planung)

- Aufzeichnung läuft bei gesperrtem Display über > 30 Minuten ohne Snapshot-Lücken.
- Dauerhafte, sichtbare Benachrichtigung während der Aufzeichnung; Stop beendet den Dienst zuverlässig.
- Keine Netzwerk-/Cloud-Abhängigkeit, keine Veröffentlichung im Play Store nötig.

# Zugehörige Aufgaben

- [A13: Native Hintergrundzuverlässigkeit](/aufgaben/a13-native-foreground-service.md)
