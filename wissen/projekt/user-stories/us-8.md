---
type: User Story
title: US-8: History prüfen, JSON inspizieren und Bestand löschen
description: History-Tab mit Sitzungskarten, JSON-Vorschau/Kopieren und bestätigtem Clear All.
story_status: umgesetzt
priority: mittel
---

# Story

Als Nutzer möchte ich gespeicherte Läufe im Detail prüfen, die Rohdaten kopieren und den lokalen Bestand bewusst löschen können, damit ich die Kontrolle über meine Daten behalte.

# Akzeptanzkriterien

- History zeigt Anzahl lokal gespeicherter Sessions sowie Datum, Schritte, Distanz, Dauer und Anzahl GPS-Checkpoints je Lauf.
- JSON-Button öffnet die formatierte Rohansicht der Session; JSON kann in die Zwischenablage kopiert werden; Preview ersetzt keinen CSV-Export.
- „Clear All Saved Sessions" öffnet einen modalen Bestätigungsdialog, ist nur im `idle`-Zustand erlaubt und entfernt JSON-, CSV- und temporäre Dateien.

# Technische Hinweise

[Technische Spec](/projekt/technische-spec.md): `_refresh_history`, `_session_card`, `_on_inspect_session`, `_on_clear_all`. Aufgabe: [A7](/aufgaben/a7-history-und-clear-all.md).
