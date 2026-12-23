---
type: Task
title: "A14: Hardware-Schrittzähler"
description: Androids TYPE_STEP_COUNTER über eine Flet-/Flutter-Erweiterung anbinden und mit Fallback auf StepDetector betreiben.
task_status: offen
phase: 2 Planung
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-2.md
feature: /features/os-schrittzaehler.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Die Schrittgenauigkeit durch Androids hardwaregestützten OS-Step-Counter verbessern, ohne die bestehende Datenstruktur zu brechen.

# Akzeptanzkriterien

- **AK-1:** Schritte werden aus `TYPE_STEP_COUNTER` bezogen; pro Lauf wird der Startwert (Offset) subtrahiert, sodass `steps` bei 0 beginnt.
- **AK-2:** `ACTIVITY_RECOGNITION`-Berechtigung wird in `pyproject.toml` deklariert und zur Laufzeit angefragt; bei Verweigerung oder fehlender Hardware greift der bestehende `StepDetector`-Fallback mit Hinweis.
- **AK-3:** `TrackPoint`, JSON- und CSV-Format bleiben kompatibel; die Schwellwert-Kalibrierung wird nur für den Fallback angezeigt.
- **AK-4:** Keine neue Abhängigkeit ohne vorherige Ansage und Begründung.

# Testfälle (TDD)

- **T1:** Offset-Berechnung: Startwert 12000, später 12037 → `steps == 37`, `delta_steps` zwischen Snapshots korrekt.
- **T2:** Fehlende Berechtigung / nicht verfügbarer Sensor → Fallback auf `StepDetector`, kein Abbruch, Statusmeldung sichtbar.
- **T3:** Bestehende `test_tracker.py` (27 Tests) bleibt grün.

# Kontext

[Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf): „Accuracy vs. OS pedometers", „Step accuracy on Android", `ACTIVITY_RECOGNITION` für Android 10+; [README.md](../../README.md): Hinweis zu `UserAccelerometer`.

# Betroffene Dateien

`pyproject.toml`, `src/tracker/app.py`, `src/tracker/logic.py`, neue Plattform-Erweiterung, `tests/test_tracker.py`, `README.md`, [Technische Spec](/projekt/technische-spec.md)

# Ergebnisse

*Noch nicht umgesetzt.*
