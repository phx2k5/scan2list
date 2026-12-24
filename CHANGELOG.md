## Scan2List 0.14.0 – Neues Design und schlanke Bestandsverwaltung

- Die fünf Reiter stehen in einer Zeile. Auf dem Handy sitzt die Leiste fest unten.
- Produkte lassen sich nach Lagerort (Kühlschrank, Vorrat, Gefrierer) gruppieren, Schalter „Nach Lagerort“ über der Liste.
- Packungen können als angebrochen markiert werden und kommen beim Filter „Zuerst verbrauchen“ nach vorn. Neuer Dienst `scan2list.set_opened`.
- Auftauen mit einem Tipp (Dienst `scan2list.thaw`), die Haltbarkeit zählt ab dann neu.
- Seltene Aktionen pro Produkt liegen hinter dem Knopf „Mehr“, damit die Zeile übersichtlich bleibt.

## Scan2List 0.13.1 – Korrekturen bei Buchung und Storno

- Eine Buchung erzeugt nur noch einen Verlaufseintrag, auch wenn sie zusätzlich auf die Einkaufsliste geht. Doppeltes Stornieren buchte vorher zu viel zurück.
- Das Stornieren eines älteren Zugangs nimmt die Menge aus dem richtigen Einkauf, die ältere Charge bleibt erhalten.
- „Rückgängig“ legt eine beim Einlagern abgehakte Listenzeile wieder an.
- Beim Einlagern wird auch „6 x Milch“ auf der Liste abgehakt.
- Scheitert das Setzen auf die Einkaufsliste, wird der Bestand nicht verändert.
- Der Knappheitsbericht beachtet Mindestmenge 0.
- Ansagen nennen die betroffene Menge, zum Beispiel „1 von 7 Milch überfällig“.

## Scan2List 0.13.0 – Verlauf mit Storno, eigener Codes-Reiter, Chargen

- „Zuletzt gescannt“ zeigt jetzt jede Buchung mit Zugang oder Abgang, Menge und Zeit. Mit dem X stornierst du auch ältere Fehlbuchungen (Bestand und Einkaufsliste werden zurückgenommen). Neuer Dienst `scan2list.undo_scan`.
- Die Steuerungsbarcodes haben einen eigenen Reiter „Codes“. Mengen-Codes gibt es jetzt für 2 bis 10 und 12, gedruckt in zwei Spalten.
- Enthält außerdem alles aus 0.12.0 (Chargen, freiwilliges MHD, siehe unten).

## Scan2List 0.12.0 (nur in 0.13.0 enthalten) – Chargen und freiwilliges MHD

- Jeder Einkauf wird intern als eigene Charge geführt. Kaufst du Joghurt nach, startet die Uhr des alten Bechers nicht neu, und beim Verbrauchen wird zuerst die dringendste Charge genommen.
- Optional kannst du für den letzten Einkauf ein echtes MHD eintragen (Kalender-Knopf in der Produktliste und bei „Zuletzt gescannt“). Tag und Monat genügen, zum Beispiel `1805`. Ohne Eingabe bleibt die Schätzung.
- Neuer Dienst `scan2list.set_expiry`. Der Sensor „Bald ablaufen“ hat jetzt das Attribut `quantity`.
- Rückgängig stellt die Chargen exakt wieder her. Alte Daten werden automatisch übernommen.

## Scan2List 0.11.1 – Genauere Schätzung und Korrekturen

- Haltbarkeits-Schätzung erkennt Wörter jetzt am Wortende zusammengesetzter Begriffe und beachtet die Kategorie: „Milchreis“ (gekühlt), „Buttermilch“, „Zwiebelmett“, „Reiswaffeln“, „Apfelsaft“ und „Thunfisch“ bekommen sinnvolle Werte statt falscher.
- Rückgängig stellt jetzt den tatsächlich vorherigen Bestand her, auch wenn mehr verbraucht werden sollte als da war.
- Der Sensor „Bald abgelaufen“ rechnet stündlich neu, nicht nur bei Scans.
- Neuer Filter „Zuerst verbrauchen“ (nach Resttagen sortiert); „Bald ablaufen“ ebenfalls nach Dringlichkeit.
- Einstellungen-Reiter: klare Meldung, wenn Home Assistant nach einem Update noch neu gestartet werden muss.

## Scan2List 0.11.0 – Einstellungen auf der Scan2List-Seite

- Neuer Reiter „Einstellungen“ in der Seitenleiste: Einkaufsliste, Doppelscan-Schutz, Ansage per Echo, Lautsprecher, KI-Aufgabe, Vorrat, Lagerort und Sicherheitsmodus je Scanner ändern, ohne in „Geräte & Dienste“ zu wechseln.
- Speichern nur für Administratoren, Eingaben werden serverseitig geprüft.

## Scan2List 0.10.1 – Ansage nach dem Scan

- Neue Option „Ergebnis per Echo ansagen“ (Notify-Entität aus Alexa Devices): nach jedem Scan ein kurzer Satz wie „Milch, jetzt 3“. Läuft im Hintergrund und verzögert den Scan nicht.
- Anleitung im README.

## Scan2List 0.10.0 – Mengen-Codes, Rückgängig, Info

- Neue Steuerungsbarcodes zum Ausdrucken: `S2L-QTY-2`, `S2L-QTY-6`, `S2L-QTY-12` (Menge für den nächsten Scan), `S2L-UNDO` (letzte Buchung rückgängig: Bestand und neu angelegter Listeneintrag) und `S2L-INFO` (nächstes Produkt nur anzeigen, ohne Buchung).
- Mengen-Codes funktionieren auch ohne Vorratsverwaltung.
- Das Info-Ergebnis erscheint als Benachrichtigung und als Ereignis `scan2list_info`.
- README: Zahl-Entität „Menge nächster Scan“ für Alexa freigeben (laut Home-Assistant-Dokumentation unterstützt).

## Scan2List 0.9.0 – Haltbarkeit per KI

- Optional (gewählte `ai_task`-Entität, z. B. Gemini): Haltbarkeit pro Produkt und Lagerort einmal schätzen lassen, gespeichert, mit 10 % Puffer. Priorität: eigener Wert, KI, eingebaute Tabelle. Ohne KI unverändert.
- Beim Einlagern und beim Wechsel des Lagerorts wird die KI im Hintergrund gefragt, der Scan wartet nicht.
- Im Bearbeiten-Dialog steht, ob der Wert eine KI-Schätzung ist. Anleitung zur Gemini-Einrichtung im README.
- Ohne gewählte KI-Aufgabe passiert nichts anders als vorher; es werden keine Daten gesendet.

## Scan2List 0.8.1 – Menge für den nächsten Scan

- Neue Zahl-Entität „Menge nächster Scan“ und Aktion `scan2list.set_quantity` (1 bis 99). Gilt nur für den nächsten Produktscan und springt danach, oder nach zwei Minuten, auf 1 zurück.
- Einlagern erhöht und Verbrauchen senkt den Bestand um die Menge. Ohne Vorratsverwaltung steht „6 x Milch“ auf der Liste.
- Anleitung für Skripte „Menge 1 bis 10“ und Alexa im README.

## Scan2List 0.8.0 – Vorrat per Alexa abfragen

- Neue Aktion `scan2list.pantry_report`: kurzer, vorlesbarer Text zum Vorrat (Überblick, bald leer, bald ablaufen, Kühlschrank/Vorrat/Gefrierer oder ein Produkt nach Namensteil mit Summe). Optional direkt auf einem Echo ansagen (Alexa Devices).
- Anleitung mit Skript und Alexa-Routine im README; Vorlage für einen eigenen Alexa-Skill mit Produkt-Platzhalter.
- Test: Beim ersten Einlagern kommt ein neues Produkt automatisch in den Bestand.

## Scan2List 0.7.3 – Kurze Einträge für Alexa

- Unbekannte Produkte stehen jetzt kurz als „Unbekannt 4771“ (letzte vier Ziffern) auf der Liste statt mit dem ganzen Barcode, damit Alexa es sinnvoll vorliest. Die Benachrichtigung nennt weiterhin den vollen Barcode.
- Codes mit Buchstaben oder Links (z. B. QR-Codes) sind keine Produktbarcodes und werden nicht mehr auf die Liste gesetzt (Ergebnis „Kein Produktbarcode“, Fehlerton). Eigene Steuer- und Zusatzcodes funktionieren weiter.
- Benennst du ein unbekanntes Produkt (Scan2List-Seite oder `scan2list.set_product`), wird der offene Listeneintrag automatisch umbenannt, auch bei älteren Einträgen „Unbekanntes Produkt …“.

## Scan2List 0.7.2 – Optionen speichern

- Behoben: Die Scanner-Optionen ließen sich nicht speichern („Nicht alle Pflichtfelder sind ausgefüllt“), weil Felder in den zugeklappten Abschnitten „Benachrichtigung & Ton“ und „Vorrat“ bei älteren Einträgen leer waren. Die Felder sind jetzt nie Pflicht und mit den Standardwerten vorbelegt.
- Test für den Options-Dialog mit einem älteren Eintrag.

## Scan2List 0.7.1 – Lagerort und Gefrierer

- Lagerort pro Produkt (Kühlschrank, Vorrat, Gefrierer) mit eigener Haltbarkeits-Schätzung, z. B. Hackfleisch 2 Tage im Kühlschrank, etwa 3 Monate im Gefrierer.
- Schneeflocken-Knopf „Eingefroren“ im Panel: ein Tipp setzt den Lagerort und startet die Schätzung neu. Aktion `scan2list.set_storage`.
- Optionaler Standard-Lagerort pro Scanner (z. B. Scanner am Gefrierschrank): eingelagerte Produkte bekommen ihn automatisch, ohne Tippen.

## Scan2List 0.7.0 – Haltbarkeit schätzen

- Automatische Schätzung, wie lange ein Produkt im Vorrat hält, ohne dass du ein MHD eingibst oder scannst. Grundlage ist eine eigene Tabelle typischer Haltbarkeiten pro Kategorie und Stichwort (z. B. Hackfleisch kurz, Konserven lang). Es ist eine Schätzung, nicht das aufgedruckte Datum.
- Der Zeitpunkt, ab dem ein Produkt im Vorrat ist, wird beim Einlagern automatisch gemerkt.
- Neuer Sensor „Bald abgelaufen (Schätzung)“ mit der Produktliste, nutzbar für Automationen und Benachrichtigungen; Chip „Bald ablaufen“ und Hinweis „ca. X Tage übrig“ auf der Scan2List-Seite.
- Eigene Haltbarkeit pro Produkt im Bearbeiten-Dialog oder per `scan2list.set_product` (`shelf_days`). Aus der tatsächlichen Liegedauer wird „meist nach X Tagen verbraucht“ angezeigt.

## Scan2List 0.6.1 – Pflege

- Automatische wöchentliche Sicherung der Produktdatenbank nach `scan2list_backups/` (die letzten 8), zusätzlich vor einem Import mit „Ersetzen“.
- Code-Aufräumen (ruff) und ruff-Prüfung in der CI.
- README neu geordnet, Issue-Vorlagen und Hinweise zum Fehlermelden.

## Scan2List 0.6.0 – Scanner modes

- Optionaler Sicherheitsmodus pro Vorrats-Scanner: gesperrt nach Neustart und Inaktivität.
- Alltagsmodus mit Verbrauch als Standard und zeitbegrenztem Einlagermodus.
- Druck- und Downloadvorlage für drei lokale Code-128-Steuerungsbarcodes; keine API-/Produktbuchung durch Steuerungscodes.
- Synchronisierte HA-Modusauswahl, Ablaufzeit, Countdown und Erfolgs-/Fehlerton über vorhandenes Medienfeedback.
- Mehrdeutige USB-Scanner-Zuordnungen werden nicht mehr gebucht; eindeutige Gerätefilter haben Vorrang.
- Optionale Statusleuchte via HA-Automation, dokumentiert im README.
- HA-Regressionstests für USB-Eingabe, mehrere Scanner, Sperre, Zeitlimit und Reload sowie Browser-/Barcode-Tests.

## Scan2List 0.5.2 – Seitenleisten-Frontend

- Eindeutig versionierte Asset-Pfade für das Scan2List-Frontend und ein eigener, isolierter Einstiegspunkt der Seitenleiste.
- Modernes Panel und seine Karten werden auch dann geladen, wenn ältere (gleichnamige) Komponenten bereits im Browser registriert sind.
- Eine veraltete Scan2List-eigene Panel-Registrierung wird ersetzt; fremde Panels bleiben unangetastet.
- Die Versionsnummer erscheint im Panel-Kopf. Die Datenbank und Scanner-Einstellungen bleiben unverändert.
- Ergänzte HA-Registrierungs- und Browser-Regressionsprüfungen.

## Scan2List 0.5.1 – Modern mobile UX

- Drei kompakte Ansichten: Scannen, Einkaufen und Produkte.
- Neu gestaltete Kamera- und Einkaufs-Dashboard-Karten, klare Statusanzeigen und native HA-Farben im Hell-/Dunkelmodus.
- Kategorie-Icons, bessere Touch-Bedienung sowie überarbeitete Produkt-, Vorrats- und Bearbeitungsansichten.
- Kamera wird beim Wechsel der Ansicht beendet. Bestehende Daten und Konfiguration bleiben erhalten.
- Browser-Smoke-Test für mobile und Desktop-Breiten (Playwright, nur in der Entwicklungs-/Testumgebung).

## Scan2List 0.5.0 – Einkaufsmodus und intelligente Kategorien

### Neu
- Automatische Zuordnung von Open-Facts-Kategorien und deutschen/englischen Produktbegriffen zu 12 Einkaufsbereichen.
- Kategorisierte Einkaufsansicht mit nativer Home-Assistant-To-do-Liste, direktem Abhaken und kompakter Dashboard-Karte.
- Individuelle Ladengang-Reihenfolge pro Browser und Einkaufsliste oder fest über YAML.
- Lokale, ausdrücklich bestätigte Wort-/Phrasen-Lernregeln aus Produktkorrekturen, inklusive Backup.
- Optionaler, einmaliger KI-Fallback über eine ausgewählte HA-`ai_task`-Entität (ab HA 2025.8; standardmäßig deaktiviert).

### Verbesserungen
- Manuelle Kategorien und bewusst leere Kategorien bleiben geschützt.
- Ausgefallene Produktdatenbanken werden von tatsächlich unbekannten Produkten unterschieden.
- Lokales HA-Branding und HACS-Validierung ohne Ausnahmen.

### Hinweise zum Update
- Die lokale Produktdatenbank und die vorhandenen Scanner-/To-do-Konfigurationen werden weiterverwendet.
- Keine neuen Python-Laufzeitabhängigkeiten. Die optionale KI kann bei Cloud-Anbietern Kosten verursachen.
- Nach dem Update Home Assistant neu starten und das Dashboard neu laden.
