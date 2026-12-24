<p align="center"><img src="docs/logo.png" alt="Scan2List" width="200"></p>

# Scan2List

Barcode eines leeren Produkts scannen → das Produkt landet automatisch auf deiner Einkaufsliste in Home Assistant.

Reine Home-Assistant-Integration in Python: kein n8n, keine KI-Pflicht, keine Integrationskosten. Produktnamen kommen aus den freien Open-*Facts-Datenbanken und werden lokal gespeichert.

## Funktionen

- **Scanner als Tastatur**: USB-/Funk-/Bluetooth-Scanner im HID-Modus (z. B. NetumScan U820) über die HA-Integration *Keyboard Remote*
- **Mehrere Scanner**: jeder Scanner ist ein eigener Eintrag mit eigener Liste (z. B. Küche → Einkaufsliste, Bad → Drogerie)
- **Produktsuche** in Open Food Facts, Open Beauty Facts, Open Pet Food Facts, Open Products Facts (Reihenfolge und Auswahl frei)
- **Lokale Produktdatenbank** (HA Storage): einmal gefundene Produkte werden ohne Internet erkannt
- **Manuelle Zuordnung**: Barcode → eigener Name (`scan2list.set_product`), hat Vorrang vor den Datenbanken
- **Jede `todo.*`-Liste**: HA-Einkaufsliste, Bring!, Todoist, Local To-do, …
- **Doppelscan-Schutz**: gleicher Barcode innerhalb von X Sekunden wird ignoriert; optional nicht hinzufügen, wenn schon offen auf der Liste
- **Unbekannte Produkte**: als „Unbekanntes Produkt <Barcode>“ hinzufügen oder ignorieren; Event `scan2list_unknown_barcode` für eigene Automationen
- **Benachrichtigung bei unbekannten Produkten**: in Home Assistant und/oder über beliebige `notify`-Dienste (Handy-App …)
- **Bestätigungston** auf einem beliebigen Mediaplayer, eigene Töne eingebaut oder eigene URL/`media-source://`
- **Import/Export** der Produktdatenbank als JSON (Backup) oder CSV (zum Bearbeiten in Excel/LibreOffice)
- **Vorratsverwaltung** (optional): Bestand und Mindestbestand pro Produkt, Modus *Verbrauchen* oder *Einlagern*
- **Handykamera**: Dashboard-Karte erkennt Barcodes per Kamera
- **Eigene Seite in der Seitenleiste**: scannen, Vorrat pflegen, unbekannte Produkte benennen
- **Kategorien**: automatisch aus Open Facts, eigener Wortliste und optionaler KI; Ort pro Produkt; Suche und Filter
- **Mehrere Barcodes pro Produkt** (`scan2list.add_barcode`), Einkaufsmodus nach Kategorien sortiert
- **Haltbarkeit schätzen** (ohne MHD-Eingabe): Sensor „Bald abgelaufen“ und Hinweis auf der Scan2List-Seite; Schätzwerte aus eigener Tabelle, pro Produkt änderbar
- **Verlauf mit Storno**: „Zuletzt gescannt“ zeigt Zugang/Abgang und Menge, mit X lässt sich jede Buchung zurücknehmen
- **Chargen und freiwilliges MHD**: jeder Einkauf wird getrennt geführt (ältester zuerst); ein echtes MHD kannst du optional pro Einkauf eintragen (`1805` genügt), sonst bleibt die Schätzung
- **Lagerort** (Kühlschrank/Vorrat/Gefrierer) pro Produkt oder pro Scanner, mit eigener Haltbarkeit für den Gefrierer
- **Automatische Sicherung**: wöchentliche JSON-Sicherung in `scan2list_backups/` (die letzten 8), zusätzlich vor jedem Import mit „Ersetzen“
- **Deutsch und Englisch**
- Einrichtung komplett per UI (Config Flow), kein YAML

## Installation

1. HACS → ⋮ → *Benutzerdefinierte Repositories* → `https://github.com/phx2k5/scan2list`, Typ *Integration*
2. *Scan2List* installieren, Home Assistant neu starten
3. *Einstellungen → Geräte & Dienste → Integration hinzufügen → Scan2List*

Ohne HACS: Ordner `custom_components/scan2list` nach `/config/custom_components/` kopieren.

## Scanner anschließen (NetumScan U820 an Proxmox)

1. Funkstick an den Proxmox-Host stecken, `lsusb` zeigt Vendor:Device-ID.
2. In Proxmox: VM → *Hardware → Hinzufügen → USB-Gerät → Use USB Vendor/Device ID* → Stick auswählen. VM neu starten.
3. Scanner auf HID-Tastatur und Suffix **Enter (CR)** stellen (Konfig-Barcodes im Handbuch). Tastaturlayout spielt keine Rolle, Scan2List liest Tastencodes.
4. In HA die Integration **Keyboard Remote** hinzufügen und den Scanner auswählen. Bei älteren HA-Versionen per YAML:
   ```yaml
   keyboard_remote:
     - device_descriptor: /dev/input/by-id/usb-<dein-scanner>-event-kbd
       type: key_up
   ```
5. Scan2List einrichten, Eingabe *Keyboard Remote*, bei *Scanner-Gerät* einen Teil des Namens (z. B. `Netum`) eintragen.

Scan2List wertet nur `key_up`-Ereignisse aus (Standard von Keyboard Remote).

## Scan2List-Seite in der Seitenleiste

Sobald ein Scanner eingerichtet ist, erscheint in der HA-Seitenleiste automatisch der Eintrag **Scan2List** (nichts hinzuzufügen). Die Seite zeigt:

- die **Scan-Karte** mit Handykamera und Eingabefeld
- **Zuletzt gescannt**
- **Vorrat** mit +/−, Mindestbestand und „Bestand führen“ für häufig gescannte Produkte
- **Unbekannte Produkte**: Namen eintippen und speichern (manuelle Zuordnung)
- den **Modus** Verbrauchen/Einlagern je Scanner

## Handykamera als Scanner (Dashboard-Karte)

Die Integration bringt eine eigene Karte mit, sie wird automatisch geladen (kein Lovelace-Ressourcen-Eintrag nötig). Karte hinzufügen → *Manuell* → YAML:

```yaml
type: custom:scan2list-card
title: Scanner
# optional:
# config_entry_id: <ID des Scanners>   # sonst der erste Scanner
# mode: restock                          # consume oder restock
```

Die Karte öffnet die Handykamera und schickt erkannte Barcodes an `scan2list.scan`. Gibt es im Browser keine eingebaute Barcode-Erkennung (z. B. in der Android-App), nutzt Scan2List einen **eigenen Decoder** für EAN-13, EAN-8 und UPC-A (die üblichen Produktcodes). Bei mehreren Kameras gibt es eine Auswahl. Darunter ein Feld zum Eintippen und eine Modus-Auswahl.

**In der Home-Assistant-App (Android/iOS)** nutzt die Karte automatisch den **eingebauten Scanner der App**. Das funktioniert auch über `http://` im Heimnetz, ohne Zertifikat. Mehrere Produkte lassen sich hintereinander scannen, das Ergebnis erscheint direkt im Scanner.

**Im Browser** gilt: Die Kamera funktioniert nur über **https** (z. B. Nabu Casa oder eigene Domain mit Zertifikat), nicht über `http://192.168…`, und mit Kameraerlaubnis (Android: *Einstellungen → Apps → Home Assistant → Berechtigungen → Kamera*). Die Karte sagt dir, woran es hakt. Tipp: Barcode quer und ruhig halten, ca. 15–25 cm Abstand.

## Ohne Scanner testen

Eingabe *Manuell* wählen und unter *Entwicklerwerkzeuge → Aktionen* ausführen:

```yaml
action: scan2list.scan
data:
  barcode: "4000417025005"
```

Die Antwort zeigt, was passiert ist (`added`, `duplicate`, `already_on_list`, `unknown_ignored`, `error`).

## Vorratsverwaltung

In den Scanner-Optionen unter *Vorrat* → *Bestand führen* einschalten. Dann gibt es pro Scanner die Auswahl **Scan-Modus**:

- **Verbrauchen** (Standard): Ein Scan nimmt 1 Stück aus dem Vorrat. Fällt der Bestand unter den Mindestbestand, kommt das Produkt auf die Liste. Produkte ohne Bestand verhalten sich wie ohne Vorratsverwaltung (direkt auf die Liste).
- **Einlagern**: Nach dem Einkauf alles einscannen. Jeder Scan legt 1 Stück in den Vorrat (ohne Doppelscan-Schutz, damit 6 Joghurts auch 6 sind) und hakt das Produkt auf der Liste ab.

Bestand und Mindestbestand pro Produkt: `scan2list.set_stock`. Der Sensor **Vorrat** zeigt die Anzahl vorrätiger Produkte, als Attribute die ganze Liste (`products`) und was knapp ist (`low_stock`).

Tipp: Den Modus per Dashboard-Button oder per Barcode-Automation umschalten (`select.select_option`).

## Steuerungsbarcodes (Modus, Menge, Rückgängig, Info)

Mit aktivierter Vorratsverwaltung lassen sich Scanner ohne Handy oder Dashboard umschalten.
Öffne **Scan2List → Scannen → Scanner-Modus → Steuerungsbarcodes**, lade die Druckvorlage herunter oder drucke sie direkt.

| Barcode (Code 128) | Aktion |
| --- | --- |
| `S2L-RESTOCK` | Einlagern |
| `S2L-CONSUME` | Verbrauchen |
| `S2L-LOCK` | Gesperrt – Produktbuchungen werden ignoriert |
| `S2L-QTY-2` bis `S2L-QTY-10` und `S2L-QTY-12` | Menge für den **nächsten** Scan (danach wieder 1) |
| `S2L-UNDO` | Letzte Buchung dieses Scanners rückgängig machen (innerhalb von 10 Minuten) |
| `S2L-INFO` | Das nächste Produkt nur anzeigen (Bestand, Lagerort, Resttage), ohne zu buchen |

- **Alltagsmodus (Standard):** Verbrauch nach Neustart; nach Inaktivität im Einlagermodus wieder Verbrauch.
- **Sicherheitsmodus:** In den Vorratsoptionen des Scanners aktivieren. Nach Neustart und Inaktivität ist der Scanner gesperrt. Zum Freischalten einen der Modus-Barcodes scannen oder den Modus bewusst in HA wählen.
- Das Inaktivitätslimit ist pro Scanner einstellbar (1–120 Minuten, Standard 10). Jeder Produktscan im aktiven Modus startet es erneut; eine explizite einmalige Modusangabe bei der Aktion `scan2list.scan` ändert die Sitzung nicht.
- Ohne Vorratsverwaltung bleibt das bisherige Scan-Verhalten unverändert.
- Bei mehreren USB-Scannern eindeutige Gerätefilter setzen. Mehrdeutige Scans werden nicht gebucht. Ein eindeutiger Filter hat Vorrang vor einem leeren Filter.
- Die Modusauswahl in HA zeigt den aktuellen Status einschließlich Ablaufzeit. Bei konfiguriertem Media Player erfolgt eine Erfolgs- bzw. Fehlerrückmeldung.

### Optionale Scanner-Statusleuchte

Jede HA-kompatible RGB-Leuchte kann den Modus anzeigen: Rot = gesperrt, Grün = Einlagern, Gelb = Verbrauchen.
Für ein kleines Gehäuse eignet sich auch ein ESPHome-Gerät mit einer einzelnen adressierbaren RGB-LED. Ein Zusatzgerät ist nicht erforderlich.

Beispielautomation (Entitäts-IDs ersetzen; in Home Assistant unter Einstellungen → Automatisierungen → YAML bearbeiten einfügen):

```yaml
alias: Scan2List Scanner-Statusleuchte
triggers:
  - trigger: state
    entity_id: select.kuche_scan_mode
    to:
      - locked
      - restock
      - consume
      - unavailable
      - unknown
  - trigger: homeassistant
    event: start
actions:
  - action: light.turn_on
    target:
      entity_id: light.scanner_status
    data:
      brightness_pct: 35
      rgb_color: >-
        {{ [0, 255, 0] if is_state('select.kuche_scan_mode', 'restock')
        else [255, 180, 0] if is_state('select.kuche_scan_mode', 'consume')
        else [255, 0, 0] }}
mode: restart
```

Der Modus-Select ist auch für andere Automationen nutzbar. Ereignis:
`scan2list_mode_changed` mit `entry_id`, `mode` und `reason`.
Die Leuchte ist nur eine Anzeige und bestätigt keine einzelne Produktbuchung.

## Kategorien, Einkaufsmodus und Lernen

### Automatische Kategorien

Scan2List verwendet lokal eine kuratierte Zuordnung exakter Open-Facts-Kategorie-
und Lebensmittelgruppen-Tags, zusätzlich deutsche und englische Produktbegriffe.
Nicht eindeutig erkannte Produkte bleiben ohne Kategorie. Es gibt keine zusätzliche
Datenbankabfrage und keine KI-Pflicht.

Manuell gesetzte oder bewusst geleerte Kategorien bleiben bei späteren Scans
erhalten. Ältere gespeicherte Kategorien werden ebenfalls unverändert übernommen,
da ihre ursprüngliche Herkunft nicht sicher bekannt ist. Fehlende Kategorien
älterer Produkte können beim nächsten Scan anhand des gespeicherten Namens
ergänzt werden. JSON- und CSV-Backups enthalten die Kategorie-Herkunft und Sperre.
Die Kategorie wird außerdem im Scan-Ergebnis und Scan-Event ausgegeben.

### Einkaufsmodus

Die Scan2List-Seitenleiste enthält eine nach Kategorien gruppierte Ansicht der
echten Home-Assistant-To-do-Liste. Produkte lassen sich mit einem Fingertipp
abhaken; Einträge werden nicht kopiert und Kategorien werden nicht in den Namen
geschrieben. Sind mehrere Scanner mit unterschiedlichen Listen eingerichtet,
kannst du die Liste wechseln. Nicht eindeutig zuordenbare Einträge (z. B.
manuell in der To-do-Liste eingetragene Namen) erscheinen unter „Ohne Kategorie“.

Die kompakte Karte kann auch direkt im Dashboard verwendet werden:

```yaml
type: custom:scan2list-shopping-card
# optional:
# entity: todo.shopping_list
# title: Einkauf
# category_order: [fruit_veg, bakery, pantry, dairy, frozen]
```

Ohne feste YAML-Reihenfolge lässt sich der Ladengang über die Karte sortieren.
Diese Reihenfolge bleibt **pro Browser und To-do-Liste** lokal gespeichert;
sie wird nicht zwischen Geräten synchronisiert. Fehlende Kategorien werden
in der Standardreihenfolge ergänzt. Die Karte nutzt die Berechtigungen des
angemeldeten HA-Nutzers für die native To-do-Liste.

### Lokale Lernregeln

Im Produktdialog kann optional ein konkretes Wort oder eine Phrase aus dem
Produktnamen eingegeben und gemeinsam mit der Kategorie gespeichert werden
(z. B. „Power Tabs“ → Haushalt). Nur ausdrücklich bestätigte Regeln werden
gelernt. Reine Markenregeln sind nicht erlaubt; bei widersprüchlichen Regeln
wird keine Lernkategorie vergeben. Bereits kategorisierte Produkte bleiben
unverändert, unbekannte Kategorien werden beim nächsten Scan geprüft. Die Regel
ist an das bestätigende Produkt gebunden und kann durch Leeren des Felds
entfernt werden. JSON und CSV enthalten die Regeln; es gibt keine externen
Abfragen dafür.

Bei einem vorübergehenden Fehler einer Produktdatenbank werden weiterhin die
anderen konfigurierten Quellen versucht. Ist kein Produkt auffindbar und
mindestens eine Quelle nicht erreichbar, meldet der Scan einen Fehler statt
eines unbekannten Produkts. Ein neuer Scan ist sofort möglich.

### Optionale KI-Kategorisierung

Standardmäßig ausgeschaltet. Ab HA 2025.8 kann in den Scanner-Optionen eine
vorhandene `ai_task.*`-Entität ausgewählt werden. Nur ein erkanntes,
noch nicht kategorisiertes Produkt wird einmalig im Hintergrund zur
Kategorisierung vorgeschlagen. Der Einkauf wartet nicht auf die Antwort.
Nur gültige Kategorien werden gespeichert und manuelle Entscheidungen
werden nie überschrieben. Produktname und Marke gehen an den ausgewählten
KI-Anbieter (bei Cloud-Anbietern ggf. kostenpflichtig); für einen rein
lokalen Betrieb die Einstellung leer lassen oder eine lokale KI verwenden.

## Einstellungen direkt auf der Scan2List-Seite

Im Reiter **Einstellungen** der Scan2List-Seite änderst du je Scanner die wichtigsten Optionen, ohne zu „Geräte & Dienste → Konfigurieren“ zu wechseln: Einkaufsliste, Doppelscan-Schutz, Ansage per Echo, Lautsprecher, KI-Aufgabe, Vorrat, Lagerort und Sicherheitsmodus. Nach dem Speichern lädt der Scanner kurz neu. Ändern dürfen das nur Administratoren. Töne und Benachrichtigungsziele bleiben im Dialog unter Geräte & Dienste.

## Ansage nach dem Scan („Milch, jetzt 3“)

Nach jedem Scan kann ein Echo einen kurzen Satz sprechen: beim Einlagern „Milch, jetzt 3“, beim Verbrauchen „Milch, noch 2“, bei neuen Listeneinträgen „Milch auf der Liste“, außerdem Moduswechsel, Menge, Rückgängig und Fehler. Die Ansage verzögert den Scan nie.

**Einrichten (Klick für Klick):**

1. Voraussetzung: Integration **Alexa Devices** mit deinem Echo (Einstellungen → Geräte & Dienste).
2. Auf der **Scan2List-Seite → Einstellungen** bei **Ansage per Echo** die Entität deines Echos wählen, die auf `_speak` endet (z. B. `notify.küche_echo_speak`). `_announce` spielt zusätzlich einen Hinweiston vorab.
3. **Speichern**, einen Barcode scannen.

Ohne Auswahl bleibt es still. Die Sätze gibt es auf Deutsch und Englisch (Sprache von Home Assistant).

## Menge für den nächsten Scan

Du willst z. B. sechs Flaschen auf einmal einlagern oder verbrauchen, ohne sechsmal zu scannen? Stelle die Menge vor dem Scan ein. Sie gilt **nur für den nächsten Scan** und springt danach auf 1 zurück, auch wenn du nach zwei Minuten nicht scannst.

- **Zahl-Entität** `number.<scanner>_menge_nachster_scan` (1 bis 99), z. B. auf dem Dashboard oder in Automationen.
- **Aktion** `scan2list.set_quantity` mit `quantity: 6`.
- Wirkung: Beim *Einlagern* steigt der Bestand um die Menge, beim *Verbrauchen* sinkt er darum. Ohne Vorratsverwaltung kommt der Eintrag als „6 x Milch“ auf die Einkaufsliste.

### Per Alexa: „Alexa, schalte Menge sechs ein“

1. **Einstellungen → Automatisierungen & Szenen → Skripte → Skript hinzufügen → ⋮ → In YAML bearbeiten**, einfügen und speichern:

```yaml
alias: Menge 6
sequence:
  - action: scan2list.set_quantity
    data:
      quantity: 6
```

2. Dasselbe für 2, 3, 4 … 10 wiederholen (jeweils Alias und Zahl ändern). Ein Skript lässt sich über **⋮ → Duplizieren** kopieren.
3. **Einstellungen → Home Assistant Cloud → Alexa → Entitäten verwalten**: die Skripte freigeben.
4. In der Alexa-App unter **Geräte** neue Geräte suchen. Dann sagst du „Alexa, schalte Menge sechs ein“ und scannst danach.

**Ohne Skripte:** Home Assistant Cloud unterstützt Zahl-Entitäten (`number`) für Alexa. Gib die Entität „Menge nächster Scan“ unter **Einstellungen → Home Assistant Cloud → Alexa → Entitäten verwalten** frei, nenne sie z. B. **Scanmenge**, suche in der Alexa-App neue Geräte und sag „Alexa, stelle Scanmenge auf sechs“. Das steht so in der Home-Assistant-Dokumentation, ich habe es nicht selbst mit Alexa getestet; die Skripte sind der sichere Weg.

**Per Barcode:** Auf der Scan2List-Seite unter **Steuerungsbarcodes** gibt es Codes für 2x, 6x und 12x, die du ausdrucken und neben den Scanner hängen kannst.

## Haltbarkeit und Kategorien per KI (Gemini)

Optional, standardmäßig aus. Mit einer KI schätzt Scan2List die Haltbarkeit pro Produkt und Lagerort **einmal** (gespeichert, danach kein Abruf mehr), zieht **10 % Puffer** ab und ordnet unbekannte Produkte einer Kategorie zu. Reihenfolge: eigener Wert von dir, dann KI, dann die eingebaute Tabelle. Ohne KI bleibt alles wie bisher.

**Einrichten mit Google Gemini (Klick für Klick):**

1. Im Browser auf <https://aistudio.google.com/app/apikey> mit deinem Google-Konto anmelden und **API-Schlüssel erstellen**. Den Schlüssel kopieren und niemandem schicken.
2. In Home Assistant: **Einstellungen → Geräte & Dienste → Integration hinzufügen**, nach **Google Gemini** suchen (früher „Google Generative AI“) und den Schlüssel einfügen.
3. Prüfen, dass es eine **KI-Aufgabe** (`ai_task`) gibt: in der Integration unter dem Eintrag gegebenenfalls **Dienst hinzufügen → KI-Aufgabe**. Du brauchst Home Assistant 2025.8 oder neuer.
4. **Einstellungen → Geräte & Dienste → Scan2List → dein Scanner → Konfigurieren**: bei **KI-Aufgabe** die Gemini-KI-Aufgabe wählen und speichern.

**Gut zu wissen:** Es werden nur Produktname, Marke und Kategorie an Google gesendet, einmal pro Produkt und Lagerort. Im kostenlosen Tarif nutzt Google die Anfragen laut Home-Assistant-Dokumentation zur Produktverbesserung, und es gibt Mengenlimits. Der Scan wartet nie auf die KI. Die KI-Zahl ist eine Schätzung, kein aufgedrucktes Datum; im Bearbeiten-Dialog kannst du sie jederzeit mit eigenen Tagen überschreiben.

## Vorrat per Alexa abfragen

Die Aktion `scan2list.pantry_report` erzeugt einen kurzen, vorlesbaren Text und kann ihn auf einem Echo ansagen. Mit `what` wählst du: `summary` (Überblick mit „bald leer“ und „bald ablaufen“), `low`, `expiring`, `fridge`, `pantry`, `freezer` oder `product` (mit `product: Milch`; der Namensteil genügt und mehrere Treffer werden zusammengezählt). `max_items` hält die Ansage kurz. Ohne `speak_entity` gibt die Aktion den Text nur zurück.

**Voraussetzung:** Integration *Alexa Devices* mit deinen Echos. Sie bringt je Echo Benachrichtigungs-Entitäten `notify.<name>_speak` und `notify.<name>_announce` mit.

### Weg 1: Alexa-Routine (einfach, fester Satz)

1. In Home Assistant: **Einstellungen → Automatisierungen & Szenen → Skripte → Skript hinzufügen → ⋮ → In YAML bearbeiten**, einfügen und speichern (Entität an deinen Echo anpassen):

```yaml
alias: Vorrat ansagen
sequence:
  - action: scan2list.pantry_report
    data:
      what: summary
      speak_entity: notify.wohnzimmer_echo_announce
```

2. **Einstellungen → Home Assistant Cloud → Alexa**: das Skript freigeben („Entitäten verwalten“).
3. In der **Alexa-App**: Geräte → Szenen/Skripte neu suchen. Dann **Mehr → Routinen → +**: Wenn *Sprachbefehl* „Vorrat“, Aktion *Smart Home* → das Skript.

Ein Satz pro Skript, also z. B. „Was ist knapp“ (`what: low`) oder „Was läuft ab“ (`what: expiring`). Gezielte Fragen wie „wie viel Milch“ gehen so nur mit einem eigenen Skript und einer Routine je Produkt, z. B. `what: product`, `product: Milch`.

### Weg 2: Frei fragen („Alexa, frag Vorrat, wie viel Milch haben wir“)

Dafür braucht Alexa einen eigenen Skill mit einem Produkt-Platzhalter. Er braucht ein Amazon-Entwicklerkonto und laut der Home-Assistant-Anleitung für Alexa-Intents zusätzlich ein AWS-Konto für eine Lambda-Funktion (kostenlos im Rahmen der Free Tier). Der Skill ruft dann in Home Assistant einen `intent_script` auf, der `scan2list.pantry_report` mit dem gesprochenen Produkt aufruft und die Antwort vorliest:

```yaml
intent_script:
  VorratIntent:
    action:
      - action: scan2list.pantry_report
        data:
          what: product
          product: "{{ Produkt }}"
        response_variable: bericht
    speech:
      text: "{{ bericht.text }}"
```

Das ist deutlich aufwendiger (zwei Konten, Skill-Konsole, Lambda). Es lohnt sich nur, wenn Weg 1 nicht reicht.

## Alexa

Scan2List schreibt auf jede `todo.*`-Liste. Damit Alexa dieselbe Liste sieht, die Alexa-Einkaufsliste in HA verfügbar machen, z. B. mit einer HACS-Integration für die Alexa-Listen oder über Bring! mit dem Bring!-Alexa-Skill. Für eine gesprochene Bestätigung auf einem Echo eignet sich eine Automation auf das Event `scan2list_scanned` mit `notify.alexa_media_…` (Alexa Media Player), da Echos nicht jede Audio-URL abspielen.

## Aktionen

| Aktion | Zweck |
|---|---|
| `scan2list.scan` | Barcode verarbeiten wie gescannt (optional `config_entry_id`, `mode`) |
| `scan2list.set_product` | Barcode → Name (+ Marke) fest zuordnen |
| `scan2list.delete_product` | Barcode aus der lokalen Datenbank löschen |
| `scan2list.set_stock` | Bestand und/oder Mindestbestand setzen |
| `scan2list.export_products` | Datenbank als `.json` oder `.csv` in den Config-Ordner schreiben |
| `scan2list.import_products` | Aus `.json`/`.csv` laden (zusammenführen oder `replace: true`) |

CSV-Format (Trennzeichen `;` oder `,`): `barcode;name;brand;stock;min_stock`. Zeilen mit Namen gelten als manuelle Zuordnung.

## Entitäten und Events

- `sensor.<scanner>_letzter_scan`: zuletzt gescanntes Produkt, Details als Attribute (`result`, `stock`, `mode` …)
- `sensor.<scanner>_vorrat` und `select.<scanner>_scan_modus` (nur mit Vorratsverwaltung)
- Event `scan2list_scanned` bei jedem Scan, `scan2list_unknown_barcode` bei unbekannten Barcodes

Beispiel: Benachrichtigung bei unbekanntem Produkt

```yaml
triggers:
  - trigger: event
    event_type: scan2list_unknown_barcode
actions:
  - action: notify.mobile_app_handy
    data:
      message: "Unbekannter Barcode {{ trigger.event.data.barcode }}"
```

## Roadmap

- ✓ Scanner (USB/Funk), mehrere Scanner, Open-Facts-Suche, Vorrat, Kamera, Seitenleiste, Kategorien, Einkaufsmodus, Steuerungsbarcodes
- **Als Nächstes**: MQTT/ESPHome-Scanner, Abhaken auf der Liste = Einlagern, Schnell-Inventur
- **Später**: Angebotsalarm für häufig gekaufte Produkte

Versionshistorie: [CHANGELOG](CHANGELOG.md).

## Entwicklung

```bash
pip install -r requirements_test.txt ruff
ruff check .
pytest
```

Produktdaten: [Open Food Facts](https://world.openfoodfacts.org) und Schwesterprojekte, Lizenz ODbL.

## Fehler melden

Bitte ein [Issue](https://github.com/phx2k5/scan2list/issues/new/choose) öffnen, mit HA-Version, Scan2List-Version (steht im Kopf der Scan2List-Seite), Scanner-Typ und dem Log-Auszug (Einstellungen → System → Protokolle, Filter „scan2list“). Bitte keine Zugangsdaten oder Tokens posten.

## Lizenz

MIT
