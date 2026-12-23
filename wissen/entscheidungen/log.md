# Entscheidungslog

Alle Projektentscheidungen, neueste zuerst. `tools/log_schema.py` prüft dieses Schema maschinell (`pruefe_eintrag`, `pruefe_revision`); der Tagesstart ruft die Prüfung nicht auf.

**Überschrift:** exakt `## YYYY-MM-DD: <Kernsatz>` — ISO-Datum und ein nicht leerer Kernsatz, der die Entscheidung in einer Zeile benennt.

**Pflichtfelder** (in beliebiger Reihenfolge, je Zeile mit `- **Feld:** Wert`):

- **Aufgabe:** Link auf die Aufgabe, z. B. `[A58: Log-Archivierung](/aufgaben/a58-log-archivierung.md)` — oder exakt `keine Aufgabe (Projektleitung)`, wenn die Entscheidung keine Aufgabe betrifft.
- **Kontext:** Ausgangslage und Anlass der Entscheidung.
- **Entscheidung:** Was gilt.
- **Begründung:** Warum es so entschieden wurde (`Begruendung` wird ebenfalls akzeptiert).
- **Auswirkung:** Was sich ändert, welche Dateien und Aufgaben betroffen sind.

**Revision:** Ein Eintrag wird nicht umgeschrieben, sondern ersetzt. Der neue Eintrag trägt den Rückverweis `- **Ersetzt:** [YYYY-MM-DD: <Kernsatz>](#<anker>)` auf den Vorgänger. Der alte Eintrag bleibt als Historie stehen: Sein Kerntext bleibt byte-identisch und er endet mit genau einer Statuszeile `- **Ersetzt durch:** [YYYY-MM-DD: <Kernsatz>](#<anker>)` auf den neuen Eintrag. `<anker>` ist der A38-Anker der jeweiligen Überschrift (`erstelle_anker` in `tools/log_rotation.py`).

**Regeln:** Genau ein Eintrag je Entscheidung (kein Sammelabschnitt; Codezäune zählen nicht mit). Der Bestand wird nicht nachträglich umgeschrieben — Korrekturen laufen über eine Revision. Werte dürfen umbrochen werden (Fortsetzungszeilen ohne Feldnamen). Fragment-Links können nach Split/Archiv ins Leere zeigen; stabil bleiben Datum und Kernsatz (QMD).

## 2026-12-23: Foreground-Service über vorhandenen flet-geolocator-Positionsstream statt neuer Plugin-Abhängigkeit
- **Aufgabe:** [A13: Native Hintergrundzuverlässigkeit](/aufgaben/a13-native-foreground-service.md)
- **Kontext:** Der MVP nutzte `ft.Wakelock` plus Akku-Einstellung „Uneingeschränkt"; bei gesperrtem Display drohte Android Doze Sensor-/Timer-Callbacks zu drosseln. Der bereits eingebundene `flet-geolocator` 1.1.4 unterstützt Android-Foreground-Benachrichtigungen über `ForegroundNotificationConfig` im Positionsstream; seine Dart-Seite liest die Konfiguration flach, die Python-API verschachtelt.
- **Entscheidung:** Kein neues Plugin und keine neue Abhängigkeit. `src/tracker/foreground.py` erzeugt eine flache Location-Stream-Konfiguration mit `foreground_notification_*`-Schlüsseln und schaltet den Stream über Start/Resume/Pause/Stop (Aufzeichnung/Pausiert/Stopp); `StepCounterApp` nutzt frische Stream-Fixes, sonst `get_current_position()`. Manifest erhält `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_LOCATION`, `POST_NOTIFICATIONS`; `INTERNET=false` bleibt.
- **Begründung:** Der vorhandene Geolocator-Stream startet über `geolocator_android` bereits einen echten Foreground-Service mit Notification (foregroundServiceType `location`) und optionalem PARTIAL_WAKE_LOCK; damit ist die zuverlässige Hintergrundausführung ohne zusätzliche Native-Abhängigkeit erreichbar.
- **Auswirkung:** `src/tracker/foreground.py`, `src/tracker/app.py`, `pyproject.toml`, `tests/test_tracker.py`, `README.md`, [Technische Spec](/projekt/technische-spec.md), [Feature](/features/native-foreground-service.md), [US-11](/projekt/user-stories/us-11.md), [Features-Überblick](/features.md). Gerätetest T2 (> 30 min, Display gesperrt) noch ausstehend.

## 2026-12-23: StepCounter-Wissensbundle aus Ist-Stand und Vorlagen neu aufgebaut
- **Aufgabe:** keine Aufgabe (Projektleitung)
- **Kontext:** Das PM-Tool-`wissen/` wurde für das neue Projekt StepCounter geleert (Sicherung `wissen-backup-20261223-074436.tar.gz`); App-Code, `README.md`, 27 grüne Tests, gebautes APK sowie [Flet Sensor Overview](../../../Flet%20Sensor%20Overview.pdf) und [Android-Mockup](../../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) lagen bereits vor.
- **Entscheidung:** Konzept, Technische Spec, 12 User Stories, 16 Features und 16 Aufgaben werden aus den Quellen und dem tatsächlichen Code rückwirkend dokumentiert: A1–A12 als `abgeschlossen`, A13–A16 als `offen` für die systematische Erweiterung. Keine alten PM-Tool-Inhalte werden wiederhergestellt.
- **Begründung:** Die Projektleitung forderte „Konzept und alles was schon umgesetzt wurde" als Grundlage für spätere Features; nur ein lückenloses, am Code verifiziertes Bundle erlaubt saubere Planung ohne Erfindungen.
- **Auswirkung:** Befüllt [Konzept](/projekt/konzept.md), [Technische Spec](/projekt/technische-spec.md), [User Stories](/projekt/user-stories/index.md), [Features](/features.md), [Aufgaben](/aufgaben/index.md) und [Projekt-Log](/log.md).

## 2026-12-23: Keine Kartenansicht mit Online-Tiles; Statistiken rein lokal
- **Aufgabe:** [A9: Statistiken & Diagramme](/aufgaben/a9-statistiken.md)
- **Kontext:** Der [Flet Sensor Overview](../../../Flet%20Sensor%20Overview.pdf) weist darauf hin, dass Karten-Tiles Anfragen an Tile-Server und damit deren IP-Log auslösen; der Nutzer verlangt ausschließlich lokale Speicherung.
- **Entscheidung:** Im MVP gibt es keinen Karten-View; die Statistiken zeigen ein SVG-Balkendiagramm der Delta-Schritte und eine Canvas-Distanzkurve. Eine spätere Karte ist nur mit vorab gecachten/offline Tiles oder rein vektoriell zulässig.
- **Begründung:** Die Offline-Garantie wäre mit Online-Karten gebrochen; die lokalen Diagramme erfüllen den Visualisierungszweck ohne Zusatzabhängigkeit oder Netzwerk.
- **Auswirkung:** `src/tracker/app.py` (`_build_steps_chart`, `_build_distance_chart`); Folgeoption [A15: Offline-Kartenansicht](/aufgaben/a15-offline-kartenansicht.md) / [US-12](/projekt/user-stories/us-12.md).

## 2026-12-23: Wakelock und Akku-Einstellung „Uneingeschränkt" statt nativem Foreground Service im MVP
- **Aufgabe:** [A3: Tracking-Lifecycle](/aufgaben/a3-tracking-lifecycle.md)
- **Kontext:** Android Doze und OEM-Akkuoptimierung können `asyncio`-Timer und Sensor-Callbacks bei gesperrtem Bildschirm drosseln; die App ist ausschließlich zum persönlichen Sideload bestimmt.
- **Entscheidung:** Der MVP nutzt `ft.Wakelock` (best effort) plus den dokumentierten Hinweis, die App in den Android-Akkueinstellungen auf „Uneingeschränkt" zu setzen. Ein nativer Foreground Service wird nicht im MVP gebaut, sondern als [A13](/aufgaben/a13-native-foreground-service.md) / [US-11](/projekt/user-stories/us-11.md) vorgemerkt.
- **Begründung:** Ohne Play-Store-Einreichung genügt für kurze Läufe mit eingeschaltetem Display die Geräteeinstellung; ein nativer Dienst würde eine zusätzliche Plattformerweiterung und neue Berechtigungen erfordern.
- **Auswirkung:** `pyproject.toml` (`WAKE_LOCK = true`), `src/tracker/app.py` (`Wakelock.enable/disable`), `README.md` (Installationshinweise, bekannte Grenzen), [Technische Spec](/projekt/technische-spec.md).

## 2026-12-23: Persönlicher Sideload statt Play-Store-Veröffentlichung
- **Aufgabe:** keine Aufgabe (Projektleitung)
- **Kontext:** Die Projektleitung stellte klar: „Ich habe nicht vor, diese App zu veröffentlichen. Nur persönliche Benutzung."
- **Entscheidung:** Die App wird als Release-APK per `flet build apk` (lokal oder über `StepCounter.ipynb` in Colab) sideloaded; `ACCESS_BACKGROUND_LOCATION` und Play-Store-Richtlinienprüfungen entfallen.
- **Begründung:** Ohne Store-Vertrieb entfallen die strengen Hintergrundstandort-Prüfungen; die Standard-Signatur von Flet und „Install unknown apps" genügen für den Eigenbedarf.
- **Auswirkung:** [Projektkonzept](/projekt/konzept.md) Nicht-Ziele, `pyproject.toml` (`org = "local.personal"`), `README.md` (Android-Build, Akku-Hinweise), `StepCounter.ipynb`.

## 2026-12-23: UserAccelerometer-Peak-Erkennung als Schrittzähler-Prototyp
- **Aufgabe:** [A4: Schritterkennung](/aufgaben/a4-schritterkennung.md)
- **Kontext:** Flet stellt keinen dedizierten OS-Pedometer-/Step-Counter-Service bereit; das [HTML-Mockup](../../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) und der [Flet Sensor Overview](../../../Flet%20Sensor%20Overview.pdf) fordern Schrittzählung mit kalibrierbarem Schwellwert.
- **Entscheidung:** Schritte werden über `ft.UserAccelerometer` (100 ms) mit Magnitude-Schwelle (Default 1,6 m/s²) und 350 ms Cooldown in der UI-freien Klasse `StepDetector` erkannt; `TYPE_STEP_COUNTER` bleibt als [A14](/aufgaben/a14-os-schrittzaehler.md) offen.
- **Begründung:** Kein zusätzliches natives Plugin nötig, sofort auf Android lauffähig und über den Schwellwert-Slider an Tasche/Armband anpassbar; die geringere Genauigkeit gegenüber Hardware-Zählern wird bewusst dokumentiert.
- **Auswirkung:** `src/tracker/logic.py`, `src/tracker/app.py`, `tests/test_tracker.py`, [Projektkonzept](/projekt/konzept.md), [Technische Spec](/projekt/technische-spec.md).

## 2026-12-23: JSON pro Lauf plus `;`-getrennte UTF-8-BOM-CSV im App-Privatverzeichnis
- **Aufgabe:** [A8: Lokaler CSV-Export](/aufgaben/a8-csv-export.md)
- **Kontext:** Alle Daten sollen ausschließlich auf dem Telefon gespeichert und als CSV exportierbar sein; Excel/LibreOffice sollen die Datei ohne Import-Dialog korrekt öffnen.
- **Entscheidung:** Jeder Lauf wird atomar als `<App-Dokumente>/tracker_sessions/run_YYYYMMDD_HHMMSS.json` gespeichert und bei Stop bzw. auf Knopf als `<session_id>.csv` mit UTF-8 BOM (`\xef\xbb\xbf`), `;`-Trenner und festem Header `session_id;timestamp;steps;delta_steps;lat;lon;accuracy_m;cum_distance_km` geschrieben. Kein Cloud-Sync, kein Share-Sheet im MVP.
- **Begründung:** Atomare Writes schützen vor abgebrochenen Prozessen; BOM + Semikolon sind die im PDF vorgegebene Excel/LibreOffice-Konvention; das App-Privatverzeichnis erfüllt die Offline-Forderung ohne extra Speicherberechtigung.
- **Auswirkung:** `src/tracker/models.py`, `src/tracker/storage.py`, `src/tracker/app.py`, `README.md` (CSV-Format, Transfer per USB/MTP/`adb`), [Technische Spec](/projekt/technische-spec.md); Folgeoption [A16](/aufgaben/a16-csv-downloads-und-teilen.md).

## 2026-12-23: `INTERNET` explizit deaktiviert und HTML-Mockup als UI-Referenz
- **Aufgabe:** [A1: Projektgerüst, Abhängigkeiten & Android-Permissions](/aufgaben/a1-projektgeruest-und-permissions.md)
- **Kontext:** Die Projektleitung verlangt „Es soll nichts in die Cloud gehen"; gleichzeitig liegt das interaktive [Step & GPS Tracker Android Mockup](../../../Step%20%26%20GPS%20Tracker%20Android%20Mockup.html) als gestalterische Vorlage vor.
- **Entscheidung:** In `pyproject.toml` wird `android.permission.INTERNET = false` gesetzt (nur `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION`, `WAKE_LOCK` = true); die Flet-UI übernimmt Dark-Material-3-Palette, vier Tabs und Kennzahlen aus dem Mockup. Für USB-Hot-Reload darf `INTERNET` temporär aktiviert werden.
- **Begründung:** Die Manifest-Permission macht die Offline-Garantie technisch überprüfbar statt nur per Konvention; das Mockup liefert eine abgestimmte, bereits akzeptierte Oberfläche.
- **Auswirkung:** `pyproject.toml`, `src/tracker/app.py` (Palette, `TABS`, Layout), `README.md`, [Technische Spec](/projekt/technische-spec.md); `flet run --android` benötigt temporär `INTERNET = true`.
