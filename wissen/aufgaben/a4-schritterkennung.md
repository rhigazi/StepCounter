---
type: Task
title: "A4: Schritterkennung"
description: StepDetector mit Schwellwert/Cooldown und Anbindung an UserAccelerometer inklusive Sensorfehlerbehandlung.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-2.md
feature: /features/schrittzaehlung.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Schritte aus den Beschleunigungswerten erkennen, Doppelzählungen vermeiden und den Schwellwert live kalibrierbar machen.

# Akzeptanzkriterien

- **AK-1:** `StepDetector.feed()` zählt einen Schritt bei `√(x²+y²+z²) > threshold` und Abstand ≥ `cooldown_sec` (Default 1,6 / 0,35 s).
- **AK-2:** `UserAccelerometer` mit 100 ms Intervall in `page.services`; Zählung nur bei `status == "recording"`; `SensorErrorEvent` zeigt eine Warnung, bricht nicht ab.
- **AK-3:** `delta_steps` entspricht der Differenz zum letzten Snapshot; `reset()` bei neuem Lauf.

# Testfälle (TDD)

- **T1:** Wert unter Schwelle → kein Schritt; Wert über Schwelle → genau 1 Schritt; unmittelbar darauffolgender Wert innerhalb Cooldown → kein Schritt.
- **T2:** Nach `cooldown_sec` erneut über Schwelle → 2. Schritt; nach `reset()` wieder bei 0 beginnend.
- **T3:** `threshold` zur Laufzeit ändern → Empfindlichkeit ändert sich entsprechend.

# Kontext

[Technische Spec](/projekt/technische-spec.md): `StepDetector`, Default-Parameter; [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf) Step-Counting-Ansatz.

# Betroffene Dateien

`src/tracker/logic.py`, `src/tracker/app.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** `StepDetector` und Sensor-Callbacks umgesetzt; `test_step_detector_threshold_cooldown_and_reset` und `test_step_detector_threshold_change` grün.
