---
type: Task
title: "A16: CSV in Downloads / Teilen"
description: Exportierte CSV-Dateien direkt in Android Downloads oder in den Teilen-Dialog geben, weiterhin rein lokal.
task_status: offen
phase: 2 Planung
priority: niedrig
assigned_to: coder
user_story: /projekt/user-stories/us-7.md
feature: /features/csv-downloads-und-teilen.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Das Herausholen der CSV vom Telefon ohne USB oder `adb` ermöglichen.

# Akzeptanzkriterien

- **AK-1:** Neben dem bestehenden lokalen `<session_id>.csv` gibt es eine Aktion „Teilen"/„In Downloads speichern", die dieselbe Datei über das Android-System übergibt.
- **AK-2:** Kein Cloud-Upload, kein Netzwerkzugriff; `INTERNET` bleibt `false`; Auth-/Speicherberechtigungen werden versionabhängig korrekt behandelt.
- **AK-3:** Bei fehlender Systemunterstützung bleibt der klassische lokale Export mit verständlicher Meldung erhalten; 27 bestehende Tests bleiben grün.

# Testfälle (TDD)

- **T1:** `share_csv(sid)` übergibt den Pfad einer vorhandenen, BOM-kodierten CSV an den Share-Kanal; unbekannte ID → Fehler-Meldung ohne Dateizerstörung.
- **T2:** Ausfall des Share-Kanals → Fallback-Meldung mit lokalem Dateipfad, App bleibt stabil.
- **T3:** Manifest-Test: `INTERNET == false`.

# Kontext

[Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf): „Getting the CSV Off Your Phone", „optional share sheet"; [README.md](../../README.md): Transfer über USB/MTP und `adb run-as`.

# Betroffene Dateien

`src/tracker/app.py`, `src/tracker/storage.py`, `pyproject.toml`, `tests/test_tracker.py`, `README.md`, [Technische Spec](/projekt/technische-spec.md)

# Ergebnisse

*Noch nicht umgesetzt.*
