# Update-Log Wissensdatenbank

<!-- Einträge neueste zuerst; Format: ## YYYY-MM-DD (ISO-Datum), darunter Stichpunkte mit **Update**/**Creation**/**Deprecation** -->

<!-- Dateien: `log.md` aktiv, Fortsetzungen `log-2.md`, `log-3.md` … (ebenfalls aktiv, werden gelesen); Archiv `archiv/log-<YYYY-MM>.md`, `-2.md` … (archiviert). Grenzen je Datei: Vorwarnung ab 250 KiB, Split ab 300 KiB — Split ≠ Archivieren. Der Tagesstart splittet mechanisch (ohne Flag), archiviert aber nur mit `--rotieren-bis <YYYY-MM-DD>` durch den Master nach bestätigtem Wellenabschluss (Standard: Trockenlauf-Bericht). Einträge sind Fundstellen: kurz halten, Details in der kanonischen Zieldatei verlinken; gelesen wird über QMD (`hole <dokument> --eintrag <anker>` liefert genau einen Abschnitt). Abschnitte werden beim Split/Archiv byte-identisch übernommen, Überschriften und Anker bleiben unverändert. -->

## 2026-12-23: Erstbefüllung des StepCounter-Wissensbundes aus Ist-Stand und Vorlagen
- **Creation:** [Projektkonzept](/projekt/konzept.md) und [Technische Spec](/projekt/technische-spec.md) aus [Flet Sensor Overview](../Flet%20Sensor%20Overview.pdf), [Android-Mockup](../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html), Code und `README.md`.
- **Creation:** 12 User Stories unter [/projekt/user-stories/](/projekt/user-stories/index.md) (US-1–US-10 umgesetzt, US-11–US-12 offen) sowie 16 Feature-Konzepte unter [/features/](/features.md).
- **Creation:** 16 Aufgaben unter [/aufgaben/](/aufgaben/index.md): A1–A12 als `abgeschlossen` aus dem dokumentierten Ist-Stand übernommen (27/27 Tests grün, `build/apk/stepcounter.apk` vorhanden), A13–A16 als `offen` für spätere Erweiterungen.
- **Update:** [Features-Überblick](/features.md), [Aufgaben-Index](/aufgaben/index.md), [User-Stories-Index](/projekt/user-stories/index.md), [Entscheidungslog](/entscheidungen/log.md) (7 Entscheidungen) und [Wissens-Index](/index.md) konsistent verlinkt.

