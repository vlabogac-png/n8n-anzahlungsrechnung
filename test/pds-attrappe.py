"""Attrappe der pds-API, um den pds-Weg ohne Zugang zu testen.

Sie antwortet auf die Platzhalter-Pfade aus code/einstellungen.js mit festen Werten.
Aufruf: python3 test/pds-attrappe.py [normal|abweichung]   (läuft auf http://localhost:5699)
Workflow dafür bauen: PDS_TEST_URL=http://localhost:5699 python3 build_workflow.py
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

MODUS = sys.argv[1] if len(sys.argv) > 1 else "normal"
BETRAG = 7000.53 if MODUS == "normal" else 7100.00  # Testfall A: 30 % Anzahlung Familie Becker
PDF = Path(__file__).with_name("beispiel-beleg.pdf")


class Attrappe(BaseHTTPRequestHandler):
    def antwort(self, daten, typ="application/json"):
        body = daten if isinstance(daten, bytes) else json.dumps(daten).encode()
        self.send_response(200)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/PLATZHALTER/auftraege?externeNummer="):
            self.antwort({"data": [{"id": "PDS-A-1042"}]})
        elif self.path == "/PLATZHALTER/belege/PDS-B-77/pdf":
            self.antwort(PDF.read_bytes(), "application/pdf")
        else:
            self.send_error(404)

    def do_POST(self):
        laenge = int(self.headers.get("Content-Length", 0))
        anfrage = json.loads(self.rfile.read(laenge) or b"{}")
        if self.path == "/PLATZHALTER/auftraege/PDS-A-1042/anzahlungsrechnungen":
            print("Anzahlungsrechnung angefragt:", anfrage, flush=True)
            self.antwort({"data": {"id": "PDS-B-77", "nummer": "RE-2026-00123", "betragBrutto": BETRAG}})
        else:
            self.send_error(404)


HTTPServer(("127.0.0.1", 5699), Attrappe).serve_forever()
