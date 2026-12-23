---
type: User Story
title: US-7: Sessions als CSV lokal exportieren
description: CSV-Export mit UTF-8 BOM und Semikolon-Trennzeichen für Excel/LibreOffice, einzeln und gesammelt.
story_status: umgesetzt
priority: hoch
---

# Story

Als Nutzer möchte ich meine aufgezeichneten Läufe als CSV-Datei auf dem Telefon exportieren, damit ich sie in Tabellenkalkulationen auswerten oder auf den PC kopieren kann.

# Akzeptanzkriterien

- CSV liegt im selben lokalen Ordner wie das JSON: `<session_id>.csv`, UTF-8 mit BOM (`\xef\xbb\xbf`), Trennzeichen `;`, Header `session_id;timestamp;steps;delta_steps;lat;lon;accuracy_m;cum_distance_km`.
- `Stop` erzeugt automatisch die CSV des Laufs; in der History gibt es CSV-Export je Session sowie „Export all" für alle Sessions.
- Fehlende GPS-Werte werden als leere Felder geschrieben; der Dateipfad wird als Feedback angezeigt; kein Netzwerkzugriff.

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): `SessionStore.write_csv`, `CSV_HEADER`. Aufgabe: [A8](/aufgaben/a8-csv-export.md).
