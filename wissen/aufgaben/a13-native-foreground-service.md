---
type: Task
title: "A13: Native Hintergrundzuverlässigkeit"
description: Android-Foreground-Service für zuverlässige GPS-/Sensor-Aufzeichnung bei gesperrtem Display evaluieren und umsetzen.
task_status: zur Abnahme
phase: 7 Dokumentation
priority: mittel
assigned_to: coder
user_story: /projekt/user-stories/us-11.md
feature: /features/native-foreground-service.md
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
freigabe: true
---

# Ziel

Die Aufzeichnung auch bei längerem Lauf mit ausgeschaltetem Bildschirm und aktiver Akku-Optimierung ohne Snapshot-Lücken fortsetzen.

# Akzeptanzkriterien

- **AK-1:** Während `recording` läuft ein sichtbarer Android-Foreground-Service (Benachrichtigung); bei `Pause` wird er angepasst, bei `Stop` zuverlässig beendet.
- **AK-2:** Bei gesperrtem Display bleibt die Snapshot-Folge über einen definierten Testzeitraum (> 30 min) lückenlos.
- **AK-3:** Keine Netzwerk-/Cloud-Abhängigkeit; `FOREGROUND_SERVICE` und ggf. `FOREGROUND_SERVICE_LOCATION` werden in `pyproject.toml` deklariert; bestehende JSON-/CSV-Formate bleiben unverändert.
- **AK-4:** Bewusst offen: Die Entscheidung für eine konkrete Plugin-/Platform-Channel-Architektur trifft der `planner` in der Planungsphase (keine neue Abhängigkeit ohne Ansage).

# Testfälle (TDD)

- **T1:** Service-Lifecycle-Unit-Test: `start` → Benachrichtigung aktiv, `pause` → Status `paused`, `stop` → Dienst beendet, keine hängenden Tasks.
- **T2:** Integration auf realem Android-Gerät: 30-min-Lauf mit gesperrtem Display, benachbarte Snapshot-Zeitstempel innerhalb `interval_sec + Toleranz`.
- **T3:** Manifest-Test: deklarierte Foreground-Service-Permissions vorhanden, `INTERNET` weiterhin `false`.

# Kontext

[Flet Sensor Overview](../../../Flet%20Sensor%20Overview.pdf): „Background execution" und „Screen-off vs. Wakelock"; [README.md](../../../README.md): „Bekannte Grenzen / Hinweise"; [Technische Spec](/projekt/technische-spec.md). Der aktuelle MVP nutzt `Wakelock` + Akku-Einstellung „Uneingeschränkt".

# Betroffene Dateien

`pyproject.toml`, `src/tracker/app.py`, ggf. neue Android-/Plugin-Module, `tests/test_tracker.py`, `README.md`, [Technische Spec](/projekt/technische-spec.md)

# Ergebnisse

- **2026-12-23 (Umsetzung):** Android-Foreground-Service über den bereits vorhandenen `flet-geolocator`-Positionsstream verdrahtet (keine neue Abhängigkeit): `src/tracker/foreground.py` erzeugt die flache `ForegroundNotificationConfiguration` (Titel, Text, Channel, `set_ongoing`, Wake-Lock) und schaltet den Stream bei `Start`/`Resume` auf „Recording“, bei `Pause` auf „Tracking paused“ und entfernt bei `Stop` Handler + Konfiguration, sodass Android den Dienst beendet. `StepCounterApp` nutzt frische Stream-Fixes für Snapshots und fällt sonst auf `get_current_position()` zurück; Task-Cancellation beim Stop wartet auf `loop_task`/`ticker_task` (keine hängenden Tasks).
- **2026-12-23 (T1/T3):** 31/31 Unit-Tests grün (`PYTHONPATH=src python3 -m unittest discover -s tests`): Foreground-Service-Lifecycle, Notification-Texte, Stream-Fix ohne Polling, Manifest-Test.
- **2026-12-23 (AK-3):** `pyproject.toml` deklariert `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_LOCATION` und `POST_NOTIFICATIONS`; `INTERNET` bleibt `false`; JSON-/CSV-Formate unverändert.
- **Offen (T2/AK-2):** 30-Minuten-Lauf mit gesperrtem Display auf realem Android-Gerät ist in dieser Umgebung nicht ausführbar und muss beim Gerätetest nachgeholt werden.
