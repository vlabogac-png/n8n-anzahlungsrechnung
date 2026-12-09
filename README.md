# Anzahlungsrechnung mit n8n

Eine Arbeitsprobe für einen n8n-Workflow. Sobald in Pipedrive ein Auftrag auf „gewonnen“ gesetzt wird, erstellt der Workflow die Anzahlungsrechnung und schickt sie an den Kunden. Die Geschäftsführung bekommt eine kurze Info.

<img src="bilder/rechnung.png" width="480" alt="Erzeugte Anzahlungsrechnung">

## Ablauf

1. Pipedrive meldet den gewonnenen Auftrag per Webhook. Der Workflow lädt Auftrag, Kunde, Positionen und Notizen.
2. Er berechnet die Anzahlung (eingestellt sind 30 Prozent) und prüft, ob alle Pflichtangaben da sind.
3. Claude liest die freien Notizen am Auftrag und meldet Sonderabsprachen, die eine automatische Rechnung falsch machen würden. Beträge berechnet die KI nie, und sie bekommt keine Namen oder Adressen, nur Notizen, Positionen und Beträge. Ohne API-Schlüssel übernimmt eine einfache Stichwortsuche.
4. Ist alles in Ordnung, geht die Rechnung als PDF per Mail raus. Wenn etwas fehlt oder unklar ist, bekommt das Backoffice eine Aufgabe zur Prüfung.

In `beispiele/` liegen zwei Durchläufe, einer mit automatischem Versand und einer, der beim Backoffice landet.

## Ausprobieren

Im Demo-Modus sind Pipedrive, Claude und der Mailversand ausgeschaltet. Die Daten kommen aus Testaufträgen, und alle Ergebnisse landen als Dateien im Ordner `ausgang/`.

```bash
npm install
python3 build_workflow.py    # baut workflow.json mit dem Pfad zu deinem ausgang/
./start-n8n.sh               # n8n auf http://localhost:5678
```

Dann `workflow.json` in n8n importieren und „Test starten“ ausführen. Die Einstellungen (Anzahlung, Zahlungsziel, Firmendaten, welche Systeme verbunden sind) stehen in `code/einstellungen.js`. Der Code der einzelnen Knoten liegt in `code/`, damit er sich normal bearbeiten und versionieren lässt.
