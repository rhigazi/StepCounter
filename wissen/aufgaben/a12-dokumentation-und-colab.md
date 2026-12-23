---
type: Task
title: "A12: Dokumentation & Colab-Build"
description: README mit Betriebs-/Datenschutzhinweisen und Google-Colab-Notebook für den APK-Build ohne lokale Toolchain bereitstellen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-5.md
feature: /features/dokumentation-und-colab.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Die App für persönliche Nutzung installierbar machen und die Datenschutz-, Akku- und Build-Voraussetzungen vollständig dokumentieren.

# Akzeptanzkriterien

- **AK-1:** `README.md` beschreibt Funktionen, Offline-Garantie, CSV-Transfer (USB/MTP, `adb`), Projektstruktur, Entwicklungs-/Test-/Build-Befehle, Geräteeinstellungen, CSV-Format und bekannte Grenzen.
- **AK-2:** `StepCounter.ipynb` installiert JDK 17 + Flet 1.1.4, klont das Repo via `GITHUB_TOKEN`, baut das APK und lädt es herunter; optionale Test- und Web-Vorschau-Zellen vorhanden.
- **AK-3:** Alle Angaben stimmen mit `pyproject.toml` und dem Code überein.

# Testfälle (TDD)

- **T1:** README enthält die exakten Befehle `uv sync`, `PYTHONPATH=src python3 -m unittest discover -s tests -v`, `uv run flet build apk`.
- **T2:** Notebook-Zellen 1–6 in der Reihenfolge Install → Klon → (Tests) → (Vorschau) → Build → Download; Verweise auf `flet==1.1.4` und `INTERNET=false`.

# Kontext

[README.md](../../README.md), [StepCounter.ipynb](../../StepCounter.ipynb), [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf) (Build-/Test-Notizen, Geräteeinstellungen).

# Betroffene Dateien

`README.md`, `StepCounter.ipynb`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** README und Colab-Notebook vollständig vorhanden; Notebook wurde zuletzt im Commit `75f9694` („Fix Colab notebook for StepCounter APK build") angepasst.
