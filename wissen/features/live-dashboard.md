---
type: Feature
title: Live-Dashboard & Snapshot-Log
description: Tracker-Tab im Dark-Material-3-Look des Mockups mit Schritt-Ring, Kennzahlen, GPS-Telemetrie, Aktionsbuttons und Snapshot-Liste.
tags: [features, ui, dashboard]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: mockup
    title: Step & GPS Tracker Android Mockup
    path: "../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html"
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
---

# Ziel

Während und nach der Aufzeichnung alle relevanten Werte und Einzelsnapshots auf einem Bildschirm sichtbar machen.

# Umsetzung

- Vier Tabs über `ft.NavigationBar`: `tracker`, `history`, `statistics`, `settings`; Palette und Layout orientieren sich am [HTML-Mockup](../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html).
- Schritt-Ring (`ring_progress`, `goal_percent`), Metrik-Karten für Distanz, Dauer (`format_duration`), Pace (`format_pace`) und Kalorien (`estimate_calories`, 0,042 kcal/Schritt).
- Status-Badge (`IDLE`, `RECORDING`, `PAUSED`), Toast-Banner, GPS-Telemetrie (`format_coordinates`, Genauigkeit, Höhe, Intervall), drei große Buttons (`Start`/`Pause`/`Stop`) und Session-Picker über dem Snapshot-Log.
- `_render_snapshots()` listet die Snapshots neueste zuerst mit Zeit, Schritten, Delta, Koordinaten und Genauigkeit; nach `Stop` bleibt der letzte Lauf sichtbar.

# Akzeptanzkriterien

- Alle Mockup-Kennzahlen live sichtbar; Pace `--:--` bei zu kurzer Strecke.
- Snapshot-Log bleibt nach Stoppen erhalten;Picker erlaubt Wechsel zwischen aktuellem und gespeicherten Läufen.

# Zugehörige User Stories & Aufgaben

- [US-5: Live-Dashboard mit Schritt-Ring, Metriken und Snapshot-Log](/projekt/user-stories/us-5.md)
- [A6: Live-Dashboard](/aufgaben/a6-live-dashboard.md)
