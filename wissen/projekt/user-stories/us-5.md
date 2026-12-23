---
type: User Story
title: US-5: Live-Dashboard mit Schritt-Ring, Metriken und Snapshot-Log
description: Tracker-Tab nach Android-Mockup mit Schritt-Ring, Kennzahlen, GPS-Karte, Aktionsbuttons und Snapshot-Liste.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich während und nach dem Lauf auf einen Blick Schritte, Distanz, Dauer, Pace, Kalorien, GPS-Status und die einzelnen Snapshots sehen, damit ich den Fortschritt verfolgen und das Ergebnis direkt prüfen kann.

# Akzeptanzkriterien

- Vier Tabs (`Tracker`, `History`, `Statistics`, `Settings`) mit Navigation Bar; dunkle Material-3-Palette aus dem Mockup.
- Schritt-Ring mit Fortschritt zum Tagesziel (Prozent), dazu Distanz, Dauer, Pace (`--:--` bei < 0,01 km) und Kalorien (`0,042 kcal/Schritt`).
- Große Start-/Pause-/Stop-Buttons, Status-Badge (`IDLE`/`RECORDING`/`PAUSED`), Toast-Meldungen und Session-Auswahl über dem Snapshot-Log.
- Das Snapshot-Log bleibt nach dem Stoppen sichtbar und zeigt Zeitstempel, Schritte, Delta, Koordinaten und Genauigkeit.

# Technische Hinweise

[Android-Mockup](../../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html), [Technische Spec](/projekt/technische-spec.md): `logic.py`-Formatierer, `_build_tracker_view`. Aufgabe: [A6](/aufgaben/a6-live-dashboard.md).
