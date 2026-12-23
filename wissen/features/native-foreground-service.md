---
type: Feature
title: Native Hintergrundzuverlässigkeit (Foreground Service)
description: Dokumentierte Folgeoption: Android-Foreground-Service für zuverlässige GPS-/Sensor-Aufzeichnung bei ausgeschaltetem Display.
tags: [features, android, hintergrund, offen]
status: umgesetzt
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pdf
    title: Flet Sensor Overview (Background execution / Doze-Hinweise)
    path: "../../../Flet Sensor Overview.pdf"
  - id: readme
    title: README.md (Bekannte Grenzen)
    path: "../../../README.md"
---

# Ziel

Aufzeichnung auch bei längerem Lauf mit gesperrtem Bildschirm ohne GPS-/Sensor-Lücken fortsetzen, statt auf `Wakelock` und „Uneingeschränkt" zu vertrauen.

# Umsetzung

Umgesetzt über den vorhandenen `flet-geolocator`-Positionsstream (keine neue Abhängigkeit): `src/tracker/foreground.py` konfiguriert die Android-Foreground-Notification flach (Titel/Text/Channel/`set_ongoing`/Wake-Lock) und schaltet sie mit dem Aufzeichnungsstatus um (`Start`/`Resume` → Aufzeichnung, `Pause` → pausiert, `Stop` → Stream abbestellt und Dienst beendet). `pyproject.toml` deklariert `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_LOCATION` und `POST_NOTIFICATIONS`; `INTERNET` bleibt deaktiviert. Snapshots verwenden frische Stream-Fixes, sonst `get_current_position()`; JSON-/CSV-Format unverändert. Offen bleibt der 30-Minuten-Gerätetest mit gesperrtem Display (T2).

# Akzeptanzkriterien (Vorschlag für die Planung)

- Aufzeichnung läuft bei gesperrtem Display über > 30 Minuten ohne Snapshot-Lücken.
- Dauerhafte, sichtbare Benachrichtigung während der Aufzeichnung; Stop beendet den Dienst zuverlässig.
- Keine Netzwerk-/Cloud-Abhängigkeit, keine Veröffentlichung im Play Store nötig.

# Zugehörige Aufgaben

- [A13: Native Hintergrundzuverlässigkeit](/aufgaben/a13-native-foreground-service.md)
