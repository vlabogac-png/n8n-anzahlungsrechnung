// Kein automatischer Versand: Aufgabe fürs Backoffice mit allen Gründen
// (im Betrieb: Aktivität in Pipedrive + Teams-Nachricht; im Demo-Modus: Datei).
const d = $input.first().json;
const { rechnung: r, auftrag: a } = d;
const eur = (x) => x.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });

const text = `⚠️ Anzahlungsrechnung bitte prüfen – nicht automatisch verschickt
Auftrag: ${a.titel} (${a.dealId}), Vertrieb: ${a.verkaeufer}
Kunde: ${a.kunde.firma || a.kunde.name}
Geplante Anzahlung: ${r.anzahlungProzent} % = ${eur(r.anzahlungBrutto)} brutto

Gründe:
${d.gruende.map(g => `• ${g}`).join('\n')}

Geprüft von: ${d.ki.quelle}
`;
return [{
  json: { ...d, backofficeInfo: text },
  binary: { data: { data: Buffer.from(text).toString('base64'), mimeType: 'text/plain', fileName: `${r.nummer}-pruefen.txt` } },
}];
