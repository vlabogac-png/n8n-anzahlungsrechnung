"""Baut workflow.json (n8n-Import) aus den Code-Dateien in code/.

Aufruf: python3 build_workflow.py
"""
import json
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

# ---------- 3 Berechnen & prüfen ----------
code("Anzahlung berechnen & prüfen", "berechnen.js", [2300, 100])
wenn("Claude verbunden?", "={{ $json.einstellungen.claudeVerbunden }}", [2540, 100])
code("KI-Anfrage vorbereiten", "ki-anfrage.js", [2780, -60])
http("Claude: Notizen prüfen", [3000, -60], "https://api.anthropic.com/v1/messages",
     method="POST", authentication="genericCredentialType", genericAuthType="httpHeaderAuth",
     sendHeaders=True,
     headerParameters={"parameters": [
         {"name": "anthropic-version", "value": "2026-10-21"},
         {"name": "anthropic-beta", "value": "server-side-fallback-2026-07-01"},
     ]},
     sendBody=True, specifyBody="json", jsonBody="={{ JSON.stringify($json.anfrage) }}")
nodes[-1]["onError"] = "continueRegularOutput"  # Fehler der API -> Backoffice statt Abbruch
import os
if os.environ.get("CLAUDE_CREDENTIAL_ID"):
    nodes[-1]["credentials"] = {"httpHeaderAuth": {"id": os.environ["CLAUDE_CREDENTIAL_ID"], "name": "Header Auth account"}}
code("KI-Antwort auslesen", "ki-auslesen.js", [3220, -60])
code("Stichwortsuche (ohne KI)", "ki-ersatz.js", [3000, 220])
code("Freigabe entscheiden", "freigabe.js", [3460, 100])
wenn("Automatisch versenden?", "={{ $json.freigabe }}", [3700, 100])

# ---------- 4 Rechnung & Versand ----------
code("Rechnung als HTML", "rechnung-html.js", [3940, -60])
datei_schreiben("HTML speichern", f"={{{{ {RH}.dateien.html }}}}", [4160, -60])
add("PDF erzeugen", "n8n-nodes-base.executeCommand", 1, [4380, -60], {
    "command": f"=\"{{{{ {E}.chromePfad }}}}\" --headless=new --disable-gpu --no-pdf-header-footer "
               f"--print-to-pdf=\"{{{{ {RH}.dateien.pdf }}}}\" \"file://{{{{ {RH}.dateien.html }}}}\""})
add("PDF laden", "n8n-nodes-base.readWriteFile", 1, [4600, -60],
    {"operation": "read", "fileSelector": f"={{{{ {RH}.dateien.pdf }}}}", "options": {}})
code("E-Mail-Text", "mail-text.js", [4820, -60])
wenn("E-Mail-Versand aktiv?", "={{ $json.einstellungen.mailVersand }}", [5060, -60])
add("E-Mail senden", "n8n-nodes-base.emailSend", 2.1, [5300, -200], {
    "fromEmail": f"={{{{ {E}.firma.mail }}}}", "toEmail": "={{ $json.mail.an }}",
    "subject": "={{ $json.mail.betreff }}", "emailFormat": "text", "text": "={{ $json.mail.text }}",
    "options": {"attachments": "data"}})
code("E-Mail-Vorschau (Demo)", "mail-vorschau.js", [5300, 60])
datei_schreiben("E-Mail-Vorschau speichern",
                f"={{{{ {E}.ausgangOrdner }}}}/{{{{ {RH}.rechnung.nummer }}}}-email.txt", [5520, 60])
code("Info an Geschäftsführung", "gf-info.js", [5760, -60])
datei_schreiben("Info speichern", f"={{{{ {E}.ausgangOrdner }}}}/{{{{ {RH}.rechnung.nummer }}}}-info-gf.txt", [5980, -60])

# ---------- 5 Backoffice ----------
code("Aufgabe fürs Backoffice", "backoffice.js", [3940, 300])
datei_schreiben("Aufgabe speichern",
                f"={{{{ {E}.ausgangOrdner }}}}/{{{{ $json.rechnung.nummer }}}}-pruefen.txt", [4160, 300])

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
verbinde("Pipedrive-Daten zusammenführen", "Anzahlung berechnen & prüfen")
verbinde("Beispieldaten (Demo)", "Anzahlung berechnen & prüfen")
verbinde("Anzahlung berechnen & prüfen", "Claude verbunden?")
verbinde("Claude verbunden?", "KI-Anfrage vorbereiten", 0)
verbinde("Claude verbunden?", "Stichwortsuche (ohne KI)", 1)
verbinde("KI-Anfrage vorbereiten", "Claude: Notizen prüfen")
verbinde("Claude: Notizen prüfen", "KI-Antwort auslesen")
verbinde("KI-Antwort auslesen", "Freigabe entscheiden")
verbinde("Stichwortsuche (ohne KI)", "Freigabe entscheiden")
verbinde("Freigabe entscheiden", "Automatisch versenden?")
verbinde("Automatisch versenden?", "Rechnung als HTML", 0)
verbinde("Automatisch versenden?", "Aufgabe fürs Backoffice", 1)
verbinde("Rechnung als HTML", "HTML speichern")
verbinde("HTML speichern", "PDF erzeugen")
verbinde("PDF erzeugen", "PDF laden")
verbinde("PDF laden", "E-Mail-Text")
verbinde("E-Mail-Text", "E-Mail-Versand aktiv?")
verbinde("E-Mail-Versand aktiv?", "E-Mail senden", 0)
verbinde("E-Mail-Versand aktiv?", "E-Mail-Vorschau (Demo)", 1)
verbinde("E-Mail-Vorschau (Demo)", "E-Mail-Vorschau speichern")
verbinde("E-Mail senden", "Info an Geschäftsführung")
verbinde("E-Mail-Vorschau speichern", "Info an Geschäftsführung")
verbinde("Info an Geschäftsführung", "Info speichern")
verbinde("Aufgabe fürs Backoffice", "Aufgabe speichern")

# ---------- Notizen auf der Arbeitsfläche ----------
notiz("## 1 · Auslöser\nPipedrive meldet per Webhook, dass ein Auftrag **gewonnen** wurde.\nZum Testen: „Test starten“ – Testfall A oder B im Knoten „Beispiel-Webhook“ wählen.",
      [-60, -200], 720, 600, 7)
notiz("## 2 · Auftragsdaten holen\nLive: Auftrag, Kunde, Positionen und Notizen über die Pipedrive-API.\nDemo: zwei Testaufträge (Privathaus / Gewerbe).\n_Pipedrive-Zweig ohne echtes Konto nicht live getestet – Feld-IDs eintragen._",
      [880, -280], 1400, 680, 5)
notiz("## 3 · Berechnen & prüfen\nAnzahlung je Steuersatz (Nullsteuersatz § 12 Abs. 3 UStG für PV + Speicher am Wohnhaus).\nPflichtangaben prüfen. **Claude liest die Notizen** und meldet Sonderabsprachen. Beträge auf der Rechnung und Texte an Kunden kommen nie von der KI.",
      [2240, -280], 1660, 680, 4)
notiz("## 4 · Rechnung & Versand\nPDF erzeugen, E-Mail mit festem Text, kurze Info an die Geschäftsführung.\nIm Betrieb kommt die Rechnung aus dem ERP (PDS-API), Versand über Microsoft 365.\nDemo: alles landet im Ordner „ausgang“.",
      [3880, -400], 2300, 600, 6)
notiz("## 5 · Mensch entscheidet\nFehlt etwas oder gibt es eine Sonderabsprache, geht nichts an den Kunden – das Backoffice bekommt eine Aufgabe mit allen Gründen.",
      [3880, 220], 520, 300, 3)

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
