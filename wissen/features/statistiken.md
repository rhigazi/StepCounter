---
type: Feature
title: Statistiken & Diagramme
description: Statistics-Tab mit Balkendiagramm der Delta-Schritte und Verlaufskurve der kumulierten Distanz.
tags: [features, ui, statistik, diagramme]
status: umgesetzt
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
  - id: mockup
    title: Step & GPS Tracker Android Mockup
    path: "../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html"
---

# Ziel

Schrittverteilung und Streckenfortschritt eines Laufs lokal visualisieren.

# Umsetzung

- `_refresh_statistics()` wählt den aktiven Lauf (`self.points`) oder den zuletzt gespeicherten Lauf und zeigt Gesamtschritte und Gesamtdistanz.
- `_build_steps_chart()` zeichnet ein SVG-Balkendiagramm der `delta_steps` der letzten 14 Snapshots; `_build_distance_chart()` eine Canvas-Linie über `cum_distance_km` (bei < 2 Punkten Platzhalter).
- Diagramme werden beim Tab-Wechsel und nach Stop aktualisiert.

# Akzeptanzkriterien

- Gesamtwerte und beide Diagramme erscheinen bei vorhandenen Snapshots; ohne Daten klare Platzhalter.
- Keine externen Chart-Bibliotheken oder Netzwerkressourcen.

# Zugehörige User Stories & Aufgaben

- [US-9: Statistiken pro Lauf ansehen](/projekt/user-stories/us-9.md)
- [A9: Statistiken & Diagramme](/aufgaben/a9-statistiken.md)
