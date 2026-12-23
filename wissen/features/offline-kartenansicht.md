---
type: Feature
title: Offline-Kartenansicht
description: Dokumentierte Folgeoption: Kartendarstellung des Laufs ausschließlich mit vorab gecachten/offline Tiles.
tags: [features, karte, offline, offen]
status: offen
priority: niedrig
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pdf
    title: Flet Sensor Overview (Map tiles caveat)
    path: "../../Flet Sensor Overview.pdf"
  - id: readme
    title: README.md (Kein Karten-View)
    path: "../../README.md"
---

# Ziel

Den aufgezeichneten Weg auf einer Karte sichtbar machen, ohne die Offline-Garantie zu brechen.

# Umsetzung

*Noch nicht umgesetzt.* Laut PDF treffen Karten-Tiles einen Tile-Server und damit dessen IP-Log; eine Kartenansicht ist daher nur mit vorab gecachten/offline Tiles oder rein vektorieller Darstellung zulässig.

# Akzeptanzkriterien (Vorschlag für die Planung)

- Keine HTTP-/Tile-Anfragen zur Laufzeit (verifizierbar bei deaktiviertem `INTERNET`).
- Wegpunkte aus `SessionSnapshot.points` werden lokal gezeichnet; Display der Distanzkurve bleibt erhalten.

# Zugehörige Aufgaben

- [A15: Offline-Kartenansicht](/aufgaben/a15-offline-kartenansicht.md)
