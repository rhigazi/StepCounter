---
type: Feature
title: Dokumentation & Colab-Build
description: README mit Installations-, Datenschutz- und Build-Anleitungen sowie Google-Colab-Notebook für den APK-Build ohne lokale Toolchain.
tags: [features, doku, colab, build]
status: umgesetzt
priority: mittel
generated: { by: "opencode/hy4-flash-free", at: 2026-12-23T07:55:00Z }
sources:
  - id: readme
    title: README.md
    path: "../../README.md"
  - id: notebook
    title: StepCounter.ipynb
    path: "../../StepCounter.ipynb"
---

# Ziel

Die App ohne lokale Android-Toolchain bauen und die Bedienung, Datenhaltung und Grenzen nachvollziehbar dokumentieren.

# Umsetzung

- `README.md`: Funktionen, Offline-/Datenschutzregeln, Transferwege für CSV (USB/MTP, `adb run-as`), Projektstruktur, Entwicklungs- und Build-Befehle, Geräteeinstellungen (Standort erlauben, Akku „Uneingeschränkt"), Tests, CSV-Format und bekannte Grenzen.
- `StepCounter.ipynb`: Colab-Notebook mit Badge, installiert JDK 17 + `flet[all]==1.1.4` + `flet-geolocator==1.1.4`, klont/aktualisiert das Repo via `GITHUB_TOKEN`-Secret, führt optional Tests (Schritt 3) und Web-Vorschau (Schritt 4) aus, baut `flet build apk --verbose --yes` (Schritt 5) und lädt das APK herunter (Schritt 6).

# Akzeptanzkriterien

- Build-Anleitung und Colab-Ablauf sind vollständig und konsistent mit `pyproject.toml`.
- Datenschutz- und Akku-Hinweise sind dokumentiert.

# Zugehörige Aufgaben

- [A12: Dokumentation & Colab-Build](/aufgaben/a12-dokumentation-und-colab.md)
