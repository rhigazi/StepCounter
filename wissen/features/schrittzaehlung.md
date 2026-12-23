---
type: Feature
title: Schritterkennung & Kalibrierung
description: Peak-/Schwellwert-Erkennung aus UserAccelerometer-Messwerten mit Cooldown und einstellbarer Empfindlichkeit.
tags: [features, sensoren, schritte]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: logic
    title: src/tracker/logic.py
    path: "../../src/tracker/logic.py"
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
---

# Ziel

Schritte ohne zusätzliche Hardware über das Beschleunigungssignal zählen und an die Trageposition anpassen können.

# Umsetzung

- `StepDetector.feed(x, y, z, now)` in `logic.py`: `√(x²+y²+z²) > threshold` und `now - last_step_time >= cooldown_sec` (Default 1,6 m/s², 0,35 s); `reset()` für neuen Lauf; `threshold` dynamisch änderbar.
- `ft.UserAccelerometer(interval=100ms, enabled=False)` in `page.services`; `_on_accel_reading()` zählt nur bei `status == "recording"` und aktualisiert die Anzeige; `_on_sensor_error()` zeigt eine gedrosselte Warnung per Toast.
- `delta_steps` wird in `_take_snapshot()` aus `steps - last_logged_steps` gebildet.

# Akzeptanzkriterien

- Schwellwert und Cooldown verhindern Doppelzählung; Reset bei neuem Start.
- Live-Änderung des Schwellwerts wirkt sofort und wird persistiert.
- Sensorfehler beenden die Aufzeichnung nicht.

# Zugehörige User Stories & Aufgaben

- [US-2: Schritte erkennen und Schwellwert kalibrieren](/projekt/user-stories/us-2.md)
- [A4: Schritterkennung](/aufgaben/a4-schritterkennung.md)
