---
type: Feature
title: Tests & APK-Build
description: 27 automatisierte Unit- und Lifecycle-Tests sowie erfolgreicher Android-Release-Build als stepcounter.apk.
tags: [features, tests, build, android]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: tests
    title: tests/test_tracker.py
    path: "../../tests/test_tracker.py"
  - id: readme
    title: README.md (Test- und Build-Abschnitte)
    path: "../../README.md"
---

# Ziel

Die UI-freie Logik, Persistenz und den kompletten Aufzeichnungs-Lifecycle automatisiert absichern und ein installierbares Android-APK erzeugen.

# Umsetzung

- `tests/test_tracker.py` mit 27 `unittest`-Tests in drei Gruppen: `LogicTests` (Haversine, Dauer/Pace, Kalorien, Ziel, Koordinaten, `StepDetector`), `StorageTests` (JSON-Roundtrip, korrupte Dateien, Sortierung, eindeutige IDs, CSV-BOM/Header, Clear All, Settings) und Lifecycle-/UI-Tests mit Fake-Services (Start→Pause→Resume→Stop, GPS-Sperren, GPS-Fehler, >30 m-Filter, Clear-All-Dialog, Settings-Handler).
- Ausführung: `PYTHONPATH=src python3 -m unittest discover -s tests -v` → **27 Tests, OK** (Stand 2026-12-23, 0,392 s).
- `flet build apk` erzeugt `build/apk/stepcounter.apk` (144.922.095 Bytes, mit `.sha1`); Flet-/Flutter-Build-Cache liegt unter `build/`.

# Akzeptanzkriterien

- Alle 27 Tests grün; Build-Artefakt `build/apk/stepcounter.apk` vorhanden.
- Keine echten Gerätesensoren für die Testausführung nötig.

# Zugehörige Aufgaben

- [A11: Tests & APK-Build](/aufgaben/a11-tests-und-build.md)
