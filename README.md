# Anzahlungsrechnung mit n8n

Eine Arbeitsprobe für einen n8n-Workflow. Sobald in Pipedrive ein Auftrag auf „gewonnen“ gesetzt wird, erstellt der Workflow die Anzahlungsrechnung und schickt sie an den Kunden. Die Geschäftsführung bekommt eine kurze Info.

<img src="bilder/rechnung.png" width="480" alt="Erzeugte Anzahlungsrechnung">

## Live ausprobieren

**[Formular öffnen](https://vladb.app.n8n.cloud/form/angebot-annehmen)** · **[Workflow in n8n ansehen](https://vlabogac-png.github.io/n8n-anzahlungsrechnung/)**

Das Formular läuft mit dem Workflow in n8n Cloud. Sie nehmen dort als Kunde ein Angebot für eine PV-Anlage an. Der Workflow rechnet die Anzahlung aus, Claude liest die Absprache mit dem Vertrieb, und die Anzahlungsrechnung kommt als PDF an die angegebene E-Mail-Adresse. Name und Adresse dürfen ausgedacht sein. Jede Mail ist als Demo gekennzeichnet, und pro Tag erstellt die Demo höchstens 30 Rechnungen.

Drei Fälle zum Ausprobieren:

- Wohnhaus mit Speicher und Wallbox, ohne Absprache. Die Rechnung geht automatisch raus. PV-Anlage und Speicher haben 0 % Umsatzsteuer, die Wallbox 19 %.
- Derselbe Auftrag mit der Absprache „Anzahlung nur 20 %, Rest nach Netzanschluss“. Es geht keine Rechnung raus, und die Seite zeigt, was aufgefallen ist.
- Die Absprache „Montage bitte erst ab März“. Claude erkennt, dass das die Rechnung nicht ändert, und sie geht raus.

<img src="bilder/formular.png" width="260" alt="Das Formular"> <img src="bilder/seite-verschickt.png" width="360" alt="Seite nach dem Versand"> <img src="bilder/seite-pruefung.png" width="360" alt="Seite, wenn keine Rechnung rausgeht">

## Ablauf

<img src="bilder/ablauf-gesamt.png" alt="Der ganze Workflow in n8n">

1. Pipedrive meldet den gewonnenen Auftrag per Webhook. Der Workflow lädt Auftrag, Kunde, Positionen und Notizen.
2. Hat der Auftrag schon eine Anzahlungsrechnung, passiert nichts. So geht keine zweite Rechnung raus, wenn jemand einen Auftrag wieder öffnet und erneut auf „gewonnen“ setzt.
3. Der Workflow berechnet die Anzahlung (eingestellt sind 30 Prozent) und prüft, ob alle Pflichtangaben da sind.
4. Claude liest die freien Notizen am Auftrag und meldet Sonderabsprachen, die eine automatische Rechnung falsch machen würden. Beträge berechnet die KI nie, und sie bekommt keine Namen oder Adressen, nur Notizen, Positionen und Beträge. Ohne API-Schlüssel übernimmt eine einfache Stichwortsuche.
5. Ist alles in Ordnung, legt das ERP pds die Rechnung an. pds vergibt die fortlaufende Nummer, bucht die Rechnung und liefert das PDF. Der Workflow gleicht den Betrag mit seiner eigenen Berechnung ab und schickt die Rechnung per Mail. Die Rechnungsnummer wird am Pipedrive-Auftrag gespeichert, die Geschäftsführung bekommt eine kurze Info.
6. Fehlt etwas, gibt es eine Sonderabsprache, stimmt der Betrag nicht oder meldet pds einen Fehler, geht nichts an den Kunden. Das Backoffice bekommt eine Aufgabe mit allen Gründen.

**Prüfen und berechnen.** Ist der Auftrag schon abgerechnet, endet der Lauf hier. Sonst rechnet der Workflow die Anzahlung aus und lässt Claude die Notizen lesen.

<img src="bilder/ablauf-pruefen.png" alt="Doppelschutz, Berechnung und Prüfung der Notizen mit Claude">

**Rechnung anlegen.** Oben der Weg über pds mit Betragsabgleich, jeder Fehler geht ans Backoffice. Unten der Demo-Weg mit eigenem PDF.

<img src="bilder/ablauf-pds.png" alt="Rechnung in pds anlegen oder als Demo selbst erzeugen">

In `beispiele/` liegen drei Durchläufe aus dem Demo-Modus. Einer geht automatisch raus, einer landet beim Backoffice, und ein Auftrag ist schon abgerechnet.

## Zur pds-Anbindung

Die API-Dokumentation von pds ist nicht öffentlich. Die Pfade und Feldnamen in `code/einstellungen.js` und in den pds-Knoten sind deshalb Platzhalter, die mit der Doku angepasst werden. Getestet ist der Ablauf mit einer Attrappe in `test/pds-attrappe.py`, die auf diese Platzhalter antwortet. Geprüft sind damit der normale Fall, ein abweichender Betrag und ein nicht erreichbarer Server.

Ohne pds erzeugt der Workflow das PDF selbst. So lässt sich alles ohne Zugänge ausprobieren.

## Ausprobieren

Im Demo-Modus sind Pipedrive, Claude und der Mailversand ausgeschaltet. Die Daten kommen aus Testaufträgen, und alle Ergebnisse landen als Dateien im Ordner `ausgang/`.

```bash
npm install
python3 build_workflow.py    # baut workflow.json mit dem Pfad zu deinem ausgang/
./start-n8n.sh               # n8n auf http://localhost:5678
```

Dann `workflow.json` in n8n importieren und „Test starten“ ausführen. Im Knoten „Beispiel-Webhook (Test)“ wählt `TESTFALL` zwischen den Aufträgen A, B und C. Die Einstellungen (Anzahlung, Zahlungsziel, Firmendaten, welche Systeme verbunden sind) stehen in `code/einstellungen.js`. Der Code der einzelnen Knoten liegt in `code/`, damit er sich normal bearbeiten und versionieren lässt.

Die Fassung hinter dem Live-Formular liegt in `workflow-cloud.json`. Der Ablauf ist derselbe. Dazu kommen das Formular als zweiter Auslöser, Gmail für den Versand und PDF.co für das PDF. Zugangsdaten stehen nicht in der Datei, nach dem Import trägt man eigene ein.

Den pds-Weg mit der Attrappe testen:

```bash
python3 test/pds-attrappe.py &                              # normal, oder "abweichung" für einen falschen Betrag
PDS_TEST_URL=http://127.0.0.1:5699 python3 build_workflow.py
```
