---
type: Task
title: "A11: Tests & APK-Build"
description: 27 Unit-/Lifecycle-Tests bereitstellen und den Android-Release-Build stepcounter.apk erfolgreich erzeugen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-1.md
feature: /features/tests-und-build.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Logik, Speicherung, CSV und Tracking-Lifecycle automatisiert absichern und ein installierbares APK nachweisen.

# Akzeptanzkriterien

- **AK-1:** `PYTHONPATH=src python3 -m unittest discover -s tests -v` endet mit 27 Tests, alle grün.
- **AK-2:** Abgedeckt: Haversine, Pace/Dauer/Kalorien/Ziel, `StepDetector`, JSON-Roundtrip, korrupte Dateien, Sortierung, eindeutige IDs, CSV-BOM/Header, kompletter Lifecycle, GPS-/Berechtigungsfehler, >30 m-Filter, Settings, Clear-All-Dialog.
- **AK-3:** `build/apk/stepcounter.apk` ist erzeugt (mit `.sha1`), ohne `INTERNET`-Berechtigung.

# Testfälle (TDD)

- **T1:** Gesamtlauf `unittest discover -s tests` → `Ran 27 tests ... OK`.
- **T2:** `flet build apk` → `build/apk/stepcounter.apk` vorhanden und nicht leer.

# Kontext

[Technische Spec](/projekt/technische-spec.md): Build-, Start- & Test-Befehle; `tests/test_tracker.py`; `README.md` Tests/Abschnitte.

# Betroffene Dateien

`tests/test_tracker.py`, `build/apk/stepcounter.apk`, `build/apk/stepcounter.apk.sha1`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** 27/27 Tests grün (0,392 s); `build/apk/stepcounter.apk` vorhanden (144.922.095 Bytes, Build-Zeit 2026-12-23 07:14).
