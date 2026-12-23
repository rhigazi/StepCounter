---
type: Task
title: "A8: Lokaler CSV-Export"
description: CSV-Schreiber mit UTF-8 BOM und Semikolon-Trennzeichen sowie Export bei Stop, einzeln und für alle Sessions.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
user_story: /projekt/user-stories/us-7.md
feature: /features/csv-export.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Jeden Lauf lokal als Excel-/LibreOffice-taugliche CSV exportieren — automatisch bei Stop sowie manuell aus der History.

# Akzeptanzkriterien

- **AK-1:** Datei `<session_id>.csv` im selben Ordner wie das JSON, UTF-8 mit BOM `\xef\xbb\xbf`, Trenner `;`, Header `session_id;timestamp;steps;delta_steps;lat;lon;accuracy_m;cum_distance_km`.
- **AK-2:** Zahlenformate: lat/lon 6, accuracy 1, Distanz 4 Nachkommastellen; `None`-GPS-Werte → leeres Feld.
- **AK-3:** Auslöser: `_on_stop()`, `CSV`-Button je Session, „Export all"; Toast mit Dateipfad, kein Netzwerkzugriff.

# Testfälle (TDD)

- **T1:** `write_csv()` → Datei beginnt mit BOM, Header exakt wie spezifiziert, Session-ID in jeder Zeile, `None`-Koordinaten erzeugen `;;`.
- **T2:** `export_csv(sid)` lädt die Session und schreibt die Datei; unbekannte ID → `None`.
- **T3:** Stop mit Snapshots erzeugt `run_*.json` und `run_*.csv`.

# Kontext

[Technische Spec](/projekt/technische-spec.md): `CSV_HEADER`, `write_csv`, `export_csv`; [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf): CSV-Exportformat.

# Betroffene Dateien

`src/tracker/storage.py`, `src/tracker/app.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** CSV-Export und alle Auslöser umgesetzt; `test_csv_export_format_bom_delimiter_header`, `test_export_csv_by_id` und `test_full_start_pause_resume_stop_persists_json_and_csv` grün.
