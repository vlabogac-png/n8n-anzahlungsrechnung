"""Baut workflow.json (n8n-Import) aus den Code-Dateien in code/.

Aufruf: python3 build_workflow.py
"""
import json
import os
import uuid
from pathlib import Path

HIER = Path(__file__).parent
CODE = HIER / "code"

nodes = []
connections = {}


def nid():
    return str(uuid.uuid4())


def add(name, typ, version, pos, params, **extra):
    node = {"parameters": params, "id": nid(), "name": name, "type": typ,
            "typeVersion": version, "position": pos}
    node.update(extra)
    nodes.append(node)
    return name


def code(name, datei, pos):
    js = (CODE / datei).read_text(encoding="utf-8")
    js = js.replace("__AUSGANG__", str((HIER / "ausgang").resolve()))
    if datei == "einstellungen.js" and os.environ.get("PDS_TEST_URL"):
        # Nur zum Testen mit der pds-Attrappe (test/pds-attrappe.py)
        js = js.replace("pdsVerbunden: false", "pdsVerbunden: true")
        js = js.replace("'https://PDS-SERVER/api'", repr(os.environ["PDS_TEST_URL"]))
    return add(name, "n8n-nodes-base.code", 2, pos, {"jsCode": js})


def wenn(name, links, pos, rechts=True, op="true", typ="boolean"):
    bedingung = {"id": nid(), "leftValue": links, "operator": {"type": typ, "operation": op}}
    if typ == "boolean":
        bedingung["operator"]["singleValue"] = True
        bedingung["rightValue"] = ""
    else:
        bedingung["rightValue"] = rechts
    return add(name, "n8n-nodes-base.if", 2.2, pos, {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
            "conditions": [bedingung],
            "combinator": "and",
        },
        "looseTypeValidation": True,
        "options": {},
    })


def datei_schreiben(name, pfad_ausdruck, pos):
    return add(name, "n8n-nodes-base.readWriteFile", 1, pos,
               {"operation": "write", "fileName": pfad_ausdruck, "dataPropertyName": "data", "options": {}})


def http(name, pos, url, **params):
    p = {"url": url, "options": {}}
    p.update(params)
    return add(name, "n8n-nodes-base.httpRequest", 4.2, pos, p)


def verbinde(von, nach, ausgang=0):
    c = connections.setdefault(von, {"main": []})
    while len(c["main"]) <= ausgang:
        c["main"].append([])
    c["main"][ausgang].append({"node": nach, "type": "main", "index": 0})


def notiz(text, pos, breite, hoehe, farbe=7):
    add(f"Notiz {len(nodes)}", "n8n-nodes-base.stickyNote", 1, pos,
        {"content": text, "width": breite, "height": hoehe, "color": farbe})


E = "$('Einstellungen').first().json.einstellungen"
DEAL = "$('Einstellungen').first().json.dealId"
RH = "$('Rechnung als HTML').first().json"

# ---------- 1 Auslöser ----------
add("Pipedrive: Auftrag gewonnen", "n8n-nodes-base.webhook", 2, [0, 0],
    {"httpMethod": "POST", "path": "pipedrive/auftrag-gewonnen", "options": {}}, webhookId=nid())
add("Test starten", "n8n-nodes-base.manualTrigger", 1, [0, 240], {})
code("Beispiel-Webhook (Test)", "beispiel-webhook.js", [220, 240])
add("Nur gewonnene Aufträge", "n8n-nodes-base.if", 2.2, [460, 100], {
    "conditions": {
        "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
        "conditions": [
            {"id": nid(), "leftValue": "={{ $json.body.data.status }}", "rightValue": "won",
             "operator": {"type": "string", "operation": "equals"}},
            {"id": nid(), "leftValue": "={{ $json.body.previous.status }}", "rightValue": "won",
             "operator": {"type": "string", "operation": "notEquals"}},
        ],
        "combinator": "and",
    },
    "looseTypeValidation": True,
    "options": {},
})
code("Einstellungen", "einstellungen.js", [700, 100])

# ---------- 2 Auftragsdaten ----------
wenn("Pipedrive verbunden?", "={{ $json.einstellungen.pipedriveVerbunden }}", [940, 100])
pd = {"authentication": "predefinedCredentialType", "nodeCredentialType": "pipedriveApi"}
http("Pipedrive: Auftrag laden", [1180, -80], f"={{{{ {E}.pipedriveBasisUrl }}}}/api/v2/deals/{{{{ {DEAL} }}}}", **pd)
http("Pipedrive: Kunde laden", [1400, -80],
     f"={{{{ {E}.pipedriveBasisUrl }}}}/api/v2/persons/{{{{ $('Pipedrive: Auftrag laden').first().json.data.person_id }}}}", **pd)
http("Pipedrive: Positionen laden", [1620, -80], f"={{{{ {E}.pipedriveBasisUrl }}}}/api/v2/deals/{{{{ {DEAL} }}}}/products", **pd)
http("Pipedrive: Notizen laden", [1840, -80], f"={{{{ {E}.pipedriveBasisUrl }}}}/api/v1/notes?deal_id={{{{ {DEAL} }}}}", **pd)
code("Pipedrive-Daten zusammenführen", "pipedrive-zusammenfuehren.js", [2060, -80])
code("Beispieldaten (Demo)", "beispieldaten.js", [1400, 200])

# ---------- 3 Doppelschutz, berechnen & prüfen ----------
add("Schon abgerechnet?", "n8n-nodes-base.if", 2.2, [2300, 100], {
    "conditions": {
        "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
        "conditions": [{"id": nid(), "leftValue": "={{ $json.auftrag.anzahlungsrechnungNr }}", "rightValue": "",
                        "operator": {"type": "string", "operation": "notEmpty", "singleValue": True}}],
        "combinator": "and",
    },
    "looseTypeValidation": True,
    "options": {},
})
code("Nichts tun: Rechnung gibt es schon", "schon-abgerechnet.js", [2540, 380])
datei_schreiben("Vermerk speichern",
                f"={{{{ {E}.ausgangOrdner }}}}/Auftrag-{{{{ $json.auftrag.dealId }}}}-schon-abgerechnet.txt", [2760, 380])
X = 240  # alles ab hier eine Spalte nach rechts
code("Anzahlung berechnen & prüfen", "berechnen.js", [2300 + X, 100])
wenn("Claude verbunden?", "={{ $json.einstellungen.claudeVerbunden }}", [2540 + X, 100])
code("KI-Anfrage vorbereiten", "ki-anfrage.js", [2780 + X, -60])
http("Claude: Notizen prüfen", [3000 + X, -60], "https://api.anthropic.com/v1/messages",
     method="POST", authentication="genericCredentialType", genericAuthType="httpHeaderAuth",
     sendHeaders=True,
     headerParameters={"parameters": [
         {"name": "anthropic-version", "value": "2026-10-21"},
         {"name": "anthropic-beta", "value": "server-side-fallback-2026-07-01"},
     ]},
     sendBody=True, specifyBody="json", jsonBody="={{ JSON.stringify($json.anfrage) }}")
nodes[-1]["onError"] = "continueRegularOutput"  # Fehler der API -> Backoffice statt Abbruch
if os.environ.get("CLAUDE_CREDENTIAL_ID"):
    nodes[-1]["credentials"] = {"httpHeaderAuth": {"id": os.environ["CLAUDE_CREDENTIAL_ID"], "name": "Header Auth account"}}
code("KI-Antwort auslesen", "ki-auslesen.js", [3220 + X, -60])
code("Stichwortsuche (ohne KI)", "ki-ersatz.js", [3000 + X, 220])
code("Freigabe entscheiden", "freigabe.js", [3460 + X, 100])
wenn("Automatisch versenden?", "={{ $json.freigabe }}", [3700 + X, 100])

# ---------- 4 Rechnung anlegen: pds oder Demo-PDF ----------
wenn("PDS verbunden?", "={{ $json.einstellungen.pdsVerbunden }}", [4180, -60])
pds_auth = {"authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth"}
if os.environ.get("PDS_TEST_URL"):
    pds_auth = {"authentication": "none"}
code("PDS: Adressen vorbereiten", "pds-adressen.js", [4420, -460])
http("PDS: Auftrag suchen", [4640, -460], "={{ $json.pds.suchUrl }}", **pds_auth)
nodes[-1]["onError"] = "continueErrorOutput"
code("PDS: Rechnung vorbereiten", "pds-rechnung-vorbereiten.js", [4860, -460])
nodes[-1]["onError"] = "continueErrorOutput"
http("PDS: Anzahlungsrechnung anlegen", [5080, -460], "={{ $json.pds.anlegenUrl }}", method="POST",
     sendBody=True, specifyBody="json", jsonBody="={{ JSON.stringify($json.pds.body) }}", **pds_auth)
nodes[-1]["onError"] = "continueErrorOutput"
code("PDS: Antwort auslesen", "pds-antwort.js", [5300, -460])
nodes[-1]["onError"] = "continueErrorOutput"
http("PDS: Rechnung als PDF holen", [5520, -460], "={{ $json.pds.pdfUrl }}",
     options={"response": {"response": {"responseFormat": "file"}}}, **pds_auth)
nodes[-1]["onError"] = "continueErrorOutput"
code("Betrag abgleichen", "betrag-abgleichen.js", [5740, -460])
wenn("Betrag stimmt?", "={{ $json.betragStimmt }}", [5960, -460])
code("PDS-Fehler fürs Backoffice", "pds-fehler.js", [5300, -760])

code("Rechnung als HTML", "rechnung-html.js", [4420, -60])
datei_schreiben("HTML speichern", f"={{{{ {RH}.dateien.html }}}}", [4640, -60])
add("PDF erzeugen", "n8n-nodes-base.executeCommand", 1, [4860, -60], {
    "command": f"=\"{{{{ {E}.chromePfad }}}}\" --headless=new --disable-gpu --no-pdf-header-footer "
               f"--print-to-pdf=\"{{{{ {RH}.dateien.pdf }}}}\" \"file://{{{{ {RH}.dateien.html }}}}\""})
add("PDF laden", "n8n-nodes-base.readWriteFile", 1, [5080, -60],
    {"operation": "read", "fileSelector": f"={{{{ {RH}.dateien.pdf }}}}", "options": {}})
code("Rechnung bereit (Demo)", "rechnung-bereit.js", [5300, -60])

# ---------- 5 Versand ----------
MT = "$('E-Mail-Text').first().json"
code("E-Mail-Text", "mail-text.js", [6200, -60])
wenn("E-Mail-Versand aktiv?", "={{ $json.einstellungen.mailVersand }}", [6420, -60])
add("E-Mail senden", "n8n-nodes-base.emailSend", 2.1, [6660, -200], {
    "fromEmail": f"={{{{ {E}.firma.mail }}}}", "toEmail": "={{ $json.mail.an }}",
    "subject": "={{ $json.mail.betreff }}", "emailFormat": "text", "text": "={{ $json.mail.text }}",
    "options": {"attachments": "data"}})
code("E-Mail-Vorschau (Demo)", "mail-vorschau.js", [6660, 60])
datei_schreiben("E-Mail-Vorschau speichern",
                f"={{{{ {E}.ausgangOrdner }}}}/{{{{ {MT}.rechnung.nummer }}}}-email.txt", [6880, 60])
code("Info an Geschäftsführung", "gf-info.js", [7100, -60])
datei_schreiben("Info speichern", f"={{{{ {E}.ausgangOrdner }}}}/{{{{ {MT}.rechnung.nummer }}}}-info-gf.txt", [7320, -60])
wenn("Pipedrive verbunden? (Rückmeldung)", f"={{{{ {E}.pipedriveVerbunden }}}}", [7540, -60])
http("Pipedrive: Rechnungsnummer am Auftrag speichern", [7780, -200],
     f"={{{{ {E}.pipedriveBasisUrl }}}}/api/v2/deals/{{{{ {DEAL} }}}}", method="PATCH",
     sendBody=True, specifyBody="json",
     jsonBody=f"={{{{ JSON.stringify({{ custom_fields: {{ [{E}.pipedriveFeldRechnungNr]: {MT}.rechnung.nummer }} }}) }}}}",
     **pd)

# ---------- 6 Backoffice ----------
code("Aufgabe fürs Backoffice", "backoffice.js", [6200, 400])
datei_schreiben("Aufgabe speichern",
                f"={{{{ {E}.ausgangOrdner }}}}/{{{{ $json.rechnung.nummer }}}}-pruefen.txt", [6420, 400])

# ---------- Verbindungen ----------
verbinde("Pipedrive: Auftrag gewonnen", "Nur gewonnene Aufträge")
verbinde("Test starten", "Beispiel-Webhook (Test)")
verbinde("Beispiel-Webhook (Test)", "Nur gewonnene Aufträge")
verbinde("Nur gewonnene Aufträge", "Einstellungen")
verbinde("Einstellungen", "Pipedrive verbunden?")
verbinde("Pipedrive verbunden?", "Pipedrive: Auftrag laden", 0)
verbinde("Pipedrive verbunden?", "Beispieldaten (Demo)", 1)
verbinde("Pipedrive: Auftrag laden", "Pipedrive: Kunde laden")
verbinde("Pipedrive: Kunde laden", "Pipedrive: Positionen laden")
verbinde("Pipedrive: Positionen laden", "Pipedrive: Notizen laden")
verbinde("Pipedrive: Notizen laden", "Pipedrive-Daten zusammenführen")
verbinde("Pipedrive-Daten zusammenführen", "Schon abgerechnet?")
verbinde("Beispieldaten (Demo)", "Schon abgerechnet?")
verbinde("Schon abgerechnet?", "Nichts tun: Rechnung gibt es schon", 0)
verbinde("Schon abgerechnet?", "Anzahlung berechnen & prüfen", 1)
verbinde("Nichts tun: Rechnung gibt es schon", "Vermerk speichern")
verbinde("Anzahlung berechnen & prüfen", "Claude verbunden?")
verbinde("Claude verbunden?", "KI-Anfrage vorbereiten", 0)
verbinde("Claude verbunden?", "Stichwortsuche (ohne KI)", 1)
verbinde("KI-Anfrage vorbereiten", "Claude: Notizen prüfen")
verbinde("Claude: Notizen prüfen", "KI-Antwort auslesen")
verbinde("KI-Antwort auslesen", "Freigabe entscheiden")
verbinde("Stichwortsuche (ohne KI)", "Freigabe entscheiden")
verbinde("Freigabe entscheiden", "Automatisch versenden?")
verbinde("Automatisch versenden?", "PDS verbunden?", 0)
verbinde("Automatisch versenden?", "Aufgabe fürs Backoffice", 1)
verbinde("PDS verbunden?", "PDS: Adressen vorbereiten", 0)
verbinde("PDS verbunden?", "Rechnung als HTML", 1)
verbinde("PDS: Adressen vorbereiten", "PDS: Auftrag suchen")
verbinde("PDS: Auftrag suchen", "PDS: Rechnung vorbereiten")
verbinde("PDS: Rechnung vorbereiten", "PDS: Anzahlungsrechnung anlegen")
verbinde("PDS: Anzahlungsrechnung anlegen", "PDS: Antwort auslesen")
verbinde("PDS: Antwort auslesen", "PDS: Rechnung als PDF holen")
verbinde("PDS: Rechnung als PDF holen", "Betrag abgleichen")
for schritt in ["PDS: Auftrag suchen", "PDS: Rechnung vorbereiten", "PDS: Anzahlungsrechnung anlegen",
                "PDS: Antwort auslesen", "PDS: Rechnung als PDF holen"]:
    verbinde(schritt, "PDS-Fehler fürs Backoffice", 1)
verbinde("Betrag abgleichen", "Betrag stimmt?")
verbinde("Betrag stimmt?", "E-Mail-Text", 0)
verbinde("Betrag stimmt?", "Aufgabe fürs Backoffice", 1)
verbinde("PDS-Fehler fürs Backoffice", "Aufgabe fürs Backoffice")
verbinde("Rechnung als HTML", "HTML speichern")
verbinde("HTML speichern", "PDF erzeugen")
verbinde("PDF erzeugen", "PDF laden")
verbinde("PDF laden", "Rechnung bereit (Demo)")
verbinde("Rechnung bereit (Demo)", "E-Mail-Text")
verbinde("E-Mail-Text", "E-Mail-Versand aktiv?")
verbinde("E-Mail-Versand aktiv?", "E-Mail senden", 0)
verbinde("E-Mail-Versand aktiv?", "E-Mail-Vorschau (Demo)", 1)
verbinde("E-Mail-Vorschau (Demo)", "E-Mail-Vorschau speichern")
verbinde("E-Mail senden", "Info an Geschäftsführung")
verbinde("E-Mail-Vorschau speichern", "Info an Geschäftsführung")
verbinde("Info an Geschäftsführung", "Info speichern")
verbinde("Info speichern", "Pipedrive verbunden? (Rückmeldung)")
verbinde("Pipedrive verbunden? (Rückmeldung)", "Pipedrive: Rechnungsnummer am Auftrag speichern", 0)
verbinde("Aufgabe fürs Backoffice", "Aufgabe speichern")

# ---------- Notizen auf der Arbeitsfläche ----------
notiz("## 1 · Auslöser\nPipedrive meldet per Webhook, dass ein Auftrag **gewonnen** wurde.\nZum Testen: „Test starten“, Testfall A, B oder C im Knoten „Beispiel-Webhook“ wählen.",
      [-60, -200], 720, 600, 7)
notiz("## 2 · Auftragsdaten holen\nLive: Auftrag, Kunde, Positionen und Notizen über die Pipedrive-API.\nDemo: drei Testaufträge.\n_Pipedrive-Zweig ohne echtes Konto nicht live getestet. Feld-IDs eintragen._",
      [880, -280], 1320, 680, 5)
notiz("## 3 · Prüfen & berechnen\n**Doppelschutz:** Hat der Auftrag schon eine Anzahlungsrechnung, passiert nichts.\nAnzahlung je Steuersatz (Nullsteuersatz § 12 Abs. 3 UStG für PV + Speicher am Wohnhaus), Pflichtangaben prüfen.\n**Claude liest die Notizen** und meldet Sonderabsprachen. Beträge und Kundentexte kommen nie von der KI.",
      [2240, -280], 1860, 820, 4)
notiz("## 4 · Rechnung anlegen\n**Oben, Betrieb:** pds legt die Rechnung an (fortlaufende Nummer, Buchung, PDF). Der Betrag wird mit der eigenen Berechnung abgeglichen.\n_pds-Pfade und Feldnamen sind Platzhalter bis zur API-Doku. Getestet mit einer Attrappe._\n**Unten, Demo:** eigenes PDF.",
      [4120, -900], 2000, 1060, 6)
notiz("## 5 · Versand\nE-Mail mit festem Text, Info an die Geschäftsführung, Rechnungsnummer zurück an den Pipedrive-Auftrag (Doppelschutz).",
      [6140, -380], 1880, 560, 6)
notiz("## 6 · Mensch entscheidet\nFehlt etwas, gibt es eine Sonderabsprache, stimmt der Betrag nicht oder hakt pds, geht nichts an den Kunden. Das Backoffice bekommt eine Aufgabe mit allen Gründen.",
      [6140, 240], 520, 340, 3)

workflow = {
    "id": "AnzahlungDemo001",
    "name": "Anzahlungsrechnung nach gewonnenem Auftrag (Arbeitsprobe)",
    "nodes": nodes,
    "connections": connections,
    "settings": {"executionOrder": "v1"},
    "pinData": {},
    "active": False,
}
(HIER / "workflow.json").write_text(json.dumps(workflow, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"workflow.json geschrieben: {len([n for n in nodes if 'stickyNote' not in n['type']])} Knoten")
