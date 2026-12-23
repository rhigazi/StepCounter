---
type: Task
title: "A10: Settings & Persistenz"
description: Settings-Tab für Schwellwert, Abtastintervall und Tagesziel mit lokaler settings.json und Offline-Hinweis umsetzen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-10.md
feature: /features/settings.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Kalibrierungsparameter ohne Neubau anpassen und über App-Neustarts hinweg erhalten.

# Akzeptanzkriterien

- **AK-1:** Schwellwert 0,8–3,2 m/s², Intervall 2/5/10/15/30 s (Default 5 s), Ziel 2.000–25.000 (500er-Schritte, Default 10.000).
- **AK-2:** Änderungen wirken sofort (`detector.threshold`, Sampling-Intervall, Ringfortschritt) und werden in `settings.json` gespeichert.
- **AK-3:** Beim Start werden ungültige/fehlende Werte auf Defaults zurückgesetzt; Schreibfehler blockieren die Aufzeichnung nicht; Offline- und Speicherort-Hinweis sichtbar.

# Testfälle (TDD)

- **T1:** `load_settings`/`save_settings` Roundtrip; fehlende/korrupte Datei → `{}`.
- **T2:** `_on_threshold_change`, `_on_interval_change`, `_on_goal_change` aktualisieren Zustand, Labels und `settings.json`.
- **T3:** Initialisierung mit ungültigen Werten (`threshold: 99`, `interval_sec: 7`, `goal: -1`) → Defaults 1,6 / 5,0 / 10.000.

# Kontext

[Technische Spec](/projekt/technische-spec.md): Default-Parameter, `load_settings`, `save_settings`.

# Betroffene Dateien

`src/tracker/app.py`, `src/tracker/storage.py`, `src/tracker/logic.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** Settings-UI und Persistenz umgesetzt; `test_settings_roundtrip_and_missing` und `test_settings_handlers_update_state_and_persist` grün.
