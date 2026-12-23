---
type: Feature
title: Tracking-Lifecycle (Start/Pause/Resume/Stop)
description: Zustandsmaschine mit GPS-Berechtigungsprüfung, Sensor-/Wakelock-Steuerung, Dauerzählung und Finalisierung.
tags: [features, lifecycle, gps, android]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
---

# Ziel

Eine Aufzeichnung zuverlässig beginnen, unterbrechen, fortsetzen und beenden — mit klarem Feedback bei fehlenden Android-Berechtigungen.

# Umsetzung

- `status`: `idle | recording | paused` in `StepCounterApp`.
- `_ensure_location_ready()`: `is_location_service_enabled()`, `get_permission_status()`/`request_permission()`; `DENIED`/`DENIED_FOREVER` blockieren den Start, Ausnahmen erlauben Step-only-Fallback.
- `_on_start()` setzt Zähler, Session-ID, `created_at`, `detector.reset()`, aktiviert `Wakelock` + `UserAccelerometer`, startet `_sample_loop()` und `_ticker_loop()` (0,25 s).
- `_on_pause()` hält an, `_on_start()` im `paused`-Zustand verrechnet `paused_total` und setzt fort; `_on_stop()` bricht Tasks ab, schreibt JSON + CSV bei vorhandenen Snapshots und aktualisiert Picker, History und Statistiken.

# Akzeptanzkriterien

- Start/Pause/Resume/Stop ohne Datenverlust; Pausenzeit zählt nicht in `duration_sec`.
- Fehlender GPS-Dienst/verweigerte Berechtigung → klare Meldung, kein Absturz.
- Leere Sessions erzeugen keine Dateien; Services bleiben in `page.services` registriert.

# Zugehörige User Stories & Aufgaben

- [US-1: Aufzeichnung starten, pausieren, fortsetzen und stoppen](/projekt/user-stories/us-1.md)
- [A3: Tracking-Lifecycle](/aufgaben/a3-tracking-lifecycle.md)
