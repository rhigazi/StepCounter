---
type: Feature
title: Settings & Persistenz
description: Kalibrierung von Schwellwert, Abtastintervall und Tagesziel mit lokaler settings.json und Offline-Hinweis.
tags: [features, settings, kalibrierung]
status: umgesetzt
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
  - id: storage
    title: src/tracker/storage.py
    path: "../../src/tracker/storage.py"
---

# Ziel

Die Mess- und Anzeigeparameter ohne APK-Neubau anpassen und über App-Neustarts hinweg merken.

# Umsetzung

- Settings-Tab: Schwellwert-Slider 0,8–3,2 m/s² (24 Stufen), Intervall-Dropdown 2/5/10/15/30 s, Tagesziel-Slider 2.000–25.000 (500er-Schritte); Zahnrad in der App-Bar springt direkt dorthin.
- `_persist_settings()` schreibt `{threshold, interval_sec, goal}` in `<Speicher>/settings.json` (atomar); `__init__` lädt und validiert die Werte mit Defaults (1,6 / 5,0 / 10.000).
- Anzeige des lokalen Speicherordners und des Datenschutzhinweises; Button „Clear All Saved Sessions".

# Akzeptanzkriterien

- Änderungen wirken sofort (Schwellwert auf `StepDetector`, Intervall auf Sampling, Ziel auf Ring) und überleben einen Neustart.
- Ungültige oder fehlende Einstellungen fallen auf Defaults zurück; Schreibfehler blockieren die Aufzeichnung nicht.

# Zugehörige User Stories & Aufgaben

- [US-10: Abtastintervall und Tagesziel einstellen](/projekt/user-stories/us-10.md)
- [A10: Settings & Persistenz](/aufgaben/a10-settings-und-persistenz.md)
