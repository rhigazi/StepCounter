---
type: Task
title: "A7: History, JSON-Inspektor & Clear All"
description: History-Tab mit Sitzungskarten, JSON-Vorschau/Kopieren und bestätigtem Löschen lokaler Sessions umsetzen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-8.md
feature: /features/history-und-clear-all.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
---

# Ziel

Gespeicherte Läufe einsehen, Rohdaten kopieren und den lokalen Bestand nur nach ausdrücklicher Bestätigung löschen.

# Akzeptanzkriterien

- **AK-1:** History zeigt Anzahl und je Session Datum, Schritte, Distanz, Dauer, Checkpoint-Anzahl und `session_id`; Buttons `CSV` und `JSON`.
- **AK-2:** JSON-Inspektor zeigt formatiertes JSON; Kopieren über `ft.Clipboard` mit Toast-Feedback.
- **AK-3:** „Clear All Saved Sessions" ist nur im `idle`-Zustand erlaubt, öffnet einen modalen Bestätigungsdialog und löscht danach alle JSON-/CSV-/tmp-Dateien.

# Testfälle (TDD)

- **T1:** Nach zwei gespeicherten Läufen zeigt `_refresh_history()` zwei Karten und die korrekte Anzahl; JSON-Inspektor enthält `session_id` und `points`.
- **T2:** `_on_clear_all()` während `recording` → kein Dialog; im `idle` → Dialog; Bestätigung → `list_sessions() == []`.

# Kontext

[Technische Spec](/projekt/technische-spec.md): `_refresh_history`, `_on_inspect_session`, `_on_clear_all`, `SessionStore.clear_all()`.

# Betroffene Dateien

`src/tracker/app.py`, `src/tracker/storage.py`, `tests/test_tracker.py`

# Ergebnisse

- **2026-12-23 (Ist-Stand übernommen):** History, Inspektor, Clipboard und Bestätigungsdialog umgesetzt; `test_clear_all_removes_json_and_csv_only`, `test_clear_all_dialog_and_confirmation`, `test_clear_all_blocked_while_recording` grün.
