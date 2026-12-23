---
type: Feature
title: Lokaler CSV-Export
description: Excel-/LibreOffice-tauglicher CSV-Export (UTF-8 BOM, Semikolon) automatisch bei Stop, einzeln und für alle Sessions.
tags: [features, csv, export, offline-first]
status: umgesetzt
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: storage
    title: src/tracker/storage.py
    path: "../../src/tracker/storage.py"
  - id: pdf
    title: Flet Sensor Overview (CSV-Formatvorgabe)
    path: "../../Flet Sensor Overview.pdf"
---

# Ziel

Jeden Lauf lokal als CSV exportieren, ohne Netzwerk oder Cloud-Dienst.

# Umsetzung

- `SessionStore.write_csv()` schreibt `<session_id>.csv` mit UTF-8 BOM (`\xef\xbb\xbf`), `;` als Trennzeichen, `\n` als Zeilenende und Header `session_id;timestamp;steps;delta_steps;lat;lon;accuracy_m;cum_distance_km`.
- Koordinaten 6, Genauigkeit 1 und Distanz 4 Nachkommastellen; `None`-GPS-Werte werden zu leeren Feldern; atomarer Write.
- Auslöser: automatisch bei `_on_stop()`, `CSV` je History-Karte (`_on_export_session_csv`) und „Export all" (`_on_export_all_csv`); Ergebnis wird per Toast gemeldet.

# Akzeptanzkriterien

- Gültige `;`-getrennte UTF-8-BOM-CSV mit exakt dem spezifizierten Header; leere GPS-Felder erlaubt.
- Export ausschließlich in `<App-Dokumente>/tracker_sessions/`, kein Netzwerkaufruf.

# Zugehörige User Stories & Aufgaben

- [US-7: Sessions als CSV lokal exportieren](/projekt/user-stories/us-7.md)
- [A8: Lokaler CSV-Export](/aufgaben/a8-csv-export.md)
