---
type: Concept
title: Projektkonzept — Step & GPS Tracker
description: Ziel, Vision, Rahmenbedingungen und Nicht-Ziele des persönlichen Offline-First-Schritt- und GPS-Trackers für Android.
tags: [projekt, konzept, android, offline-first]
status: aktuell
priority: hoch
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: pdf-sensor-overview
    title: Flet Sensor Overview (Anforderungs- und Konzeptionsgespräch)
    path: "../../Flet Sensor Overview.pdf"
  - id: html-mockup
    title: Step & GPS Tracker Android Mockup
    path: "../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html"
  - id: readme
    title: README.md (umgesetzter Stand)
    path: "../../README.md"
---

# Ziel

Eine kleine, ausschließlich persönlich genutzte **Android-App**, mit der Bewegung aufgezeichnet und Schritte gezählt werden. Ein Startknopf beginnt die Aufzeichnung; in regelmäßigen Abständen werden GPS-Koordinaten und Schritte erfasst. Nach dem Anhalten bleiben alle Snapshots auf dem Bildschirm sichtbar und können als CSV exportiert werden.

Quellen: [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf), [README.md](../../README.md).

# Vision

Ein zuverlässiges, datenschutzfreundliches Trainings-/Bewegungstagebuch ohne Konto, ohne Cloud, ohne Werbung und ohne Netzwerkverkehr: alle Messwerte und Exporte verbleiben auf dem Telefon. Die Oberfläche folgt dem abgenommenen [Android-Mockup](../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) (Dark Material 3, vier Tabs: Tracker, History, Statistics, Settings).

# Ziele

- **Start / Pause / Resume / Stop** einer Aufzeichnung mit großen, einhändig bedienbaren Buttons.
- **Periodische Snapshots** mit Zeitstempel, kumulierten und inkrementellen Schritten, GPS-Koordinaten, Genauigkeit, Höhe und kumulierter Distanz.
- **Live-Anzeige** von Schritt-Ring, Distanz, Dauer, Pace, Kalorien und GPS-Telemetrie.
- **Lokale Historie**: gespeicherte Läufe bleiben über App-Neustart hinaus sichtbar und nachschlagbar.
- **CSV-Export** lokal auf dem Gerät, Excel-/LibreOffice-tauglich (`;`, UTF-8 BOM).
- **Kalibrierung** von Schwellwert, Abtastintervall und Tagesziel direkt in der App.
- **Offline-Garantie**: keine Cloud-Synchronisation, kein Login, keine Telemetrie, kein Karten-Tile-Zugriff.

# Nicht-Ziele

- Veröffentlichung im Google Play Store (keine Play-Store-Richtlinienprüfung für Hintergrundstandort).
- Mehrbenutzer-, Konto-, Cloud- oder Serverfunktionen.
- Echtzeit-Kartenansicht mit Online-Tiles (würde IP-Anfragen an Tile-Server auslösen).
- Medizinisch oder sportwissenschaftlich zertifizierte Schritt-/Kalorienmessung: die Schritterkennung ist ein `UserAccelerometer`-Prototyp, kein OS-Step-Counter.
- Hintergrundaufzeichnung bei ausgeschaltetem Bildschirm per nativem Foreground Service (im MVP bewusst nicht umgesetzt; siehe [Technische Spec](/projekt/technische-spec.md)).

# Rahmenbedingungen

- **Plattform:** Android, persönlicher Sideload (`flet build apk`, alternativ Build über `StepCounter.ipynb` in Google Colab). Paket-ID `local.personal.stepcounter`.
- **Tech-Stack:** Python ≥ 3.11, `flet==1.1.4`, `flet-geolocator==1.1.4`, `flet-cli==1.1.4` (Dev).
- **Berechtigungen:** `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION`, `WAKE_LOCK`; `INTERNET` explizit `false`.
- **Speicherort:** privates App-Dokumentverzeichnis (`<App-Dokumente>/tracker_sessions/`); Desktop-Fallback `./tracker_data/`.
- **Geräteeinstellung:** Akku-Optimierung auf „Uneingeschränkt" für zuverlässige Sensor-/Timer-Callbacks.
- **Projektsteuerung:** Projektmanager pflegt das OKF-Bundle `pmTool/wissen/`; Umsetzung läuft über die Subagenten des PM-Tools nach [Phasenmodell](/projekt/phasen.md).
- **Referenzen:** [Flet Sensor Overview](../../Flet%20Sensor%20Overview.pdf) (Anforderungen, Task-Spezifikation, Akzeptanzkriterien), [HTML-Mockup](../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) (Layout, Metriken, Datenstruktur).

# Offene Fragen

*Noch keine blockierenden Fragen — der Ist-Stand ist umgesetzt und übernommen (siehe [Features-Überblick](/features.md)).*

Für spätere Erweiterungen sind die dokumentierten Grenzen in [Offene Features](/features.md) der Ausgangspunkt (Hintergrundservice, OS-Step-Counter, Offline-Karte, Teilen/Downloads).
