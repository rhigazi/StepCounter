---
type: Feature
title: History, JSON-Inspektor & Clear All
description: Übersicht lokal gespeicherter Läufe, formatierte JSON-Rohansicht mit Kopieren und bestätigtes Löschen des Bestands.
tags: [features, history, json, datenschutz]
status: umgesetzt
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: app
    title: src/tracker/app.py
    path: "../../src/tracker/app.py"
---

# Ziel

Gespeicherte Läufe prüfen, Rohdaten kopieren und den lokalen Datenbestand bewusst und sicher löschen können.

# Umsetzung

- `_refresh_history()` / `_session_card()` zeigen Anzahl gespeicherter Sessions sowie Label, Schritte, Distanz, Dauer, Anzahl GPS-Checkpoints und `session_id`; je Karte Buttons `CSV` und `JSON`.
- `_on_inspect_session()` öffnet den JSON-Inspektor (`SessionStore.session_json`), `_on_copy_json()` kopiert über `ft.Clipboard` in die Zwischenablage; Hinweis „Preview only. Use CSV for spreadsheet export."
- `_on_clear_all()` verweigert das Löschen während einer laufenden Aufzeichnung und zeigt sonst einen modalen `ft.AlertDialog`; `_confirm_clear_all()` ruft `SessionStore.clear_all()` auf und aktualisiert Picker, History und Statistiken.

# Akzeptanzkriterien

- Alle lokalen Sessions erscheinen neueste zuerst; JSON-Vorschau und Kopieren funktionieren.
- Clear All löscht nur nach Bestätigung und nur im `idle`-Zustand; danach sind keine Dateien mehr gelistet.

# Zugehörige User Stories & Aufgaben

- [US-8: History prüfen, JSON inspizieren und Bestand löschen](/projekt/user-stories/us-8.md)
- [A7: History, JSON-Inspektor & Clear All](/aufgaben/a7-history-und-clear-all.md)
