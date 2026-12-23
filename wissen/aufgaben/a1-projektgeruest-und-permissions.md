---
type: Task
title: "A1: Projektgerüst, Abhängigkeiten & Android-Permissions"
description: Flet-Projekt anlegen, Abhängigkeiten pinnern, Android-Berechtigungen mit deaktiviertem INTERNET setzen und Einstiegspunkt verdrahten.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-5.md
feature: /features/projektgeruest-und-android-permissions.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Ein Flet-Android-Projekt mit exakt den benötigten Berechtigungen und technisch erzwungener Offline-Garantie (`INTERNET = false`), aus dem die App gestartet und gebaut werden kann.

# Akzeptanzkriterien

- **AK-1:** `pyproject.toml` deklariert `flet==1.1.4`, `flet-geolocator==1.1.4`, `flet-cli==1.1.4` (Dev), Python ≥ 3.11, `org = "local.personal"`, `product = "StepCounter"`, `[tool.flet.app] path = "src"`.
- **AK-2:** `[tool.flet.android.permission]` enthält `ACCESS_FINE_LOCATION = true`, `ACCESS_COARSE_LOCATION = true`, `WAKE_LOCK = true`, `INTERNET = false`.
- **AK-3:** `src/main.py` ruft `ft.run(main)` auf; `StepCounterApp.create()` konfiguriert Dark-Theme und löst den lokalen Speicher auf.

# Testfälle (TDD)

- **T1:** `tomllib.load(pyproject)` → `INTERNET` ist `False`, die drei übrigen Permissions sind `True`.
- **T2:** `PYTHONPATH=src python3 -c "import main, tracker.app"` → Import ohne Fehler.
- **T3:** `flet build apk` erzeugt `build/apk/stepcounter.apk` (ohne `INTERNET` im Manifest).

# Kontext

[Projektkonzept](/projekt/konzept.md), [Technische Spec](/projekt/technische-spec.md), [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf) Abschnitt „Project Setup (`pyproject.toml`)". Keine neuen Abhängigkeiten über die genannten hinaus.

# Betroffene Dateien

`pyproject.toml`, `src/main.py`, `src/tracker/__init__.py`, `src/tracker/app.py`, `uv.lock`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** `pyproject.toml` und `src/main.py` vorhanden und wie oben spezifiziert; `uv.lock` vorhanden. Keine separaten Review-/Tester-Protokolle aus der Ursprungsentwicklung überliefert — die Übernahme stützt sich auf Code, README und grüne Tests (27/27) sowie das gebaute APK.
