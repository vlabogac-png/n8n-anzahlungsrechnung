// Kurze Info an die Geschäftsführung (im Betrieb: Teams-Nachricht; im Demo-Modus: Datei).
const d = $('E-Mail-Text').first().json;
const { rechnung: r, auftrag: a } = d;
const eur = (x) => x.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
const datum = (iso) => iso.split('-').reverse().join('.');

const text = `✅ Anzahlungsrechnung verschickt
Auftrag: ${a.titel} (${a.dealId}), Vertrieb: ${a.verkaeufer}
Auftragswert netto: ${eur(r.auftragNetto)}
Anzahlung: ${eur(r.anzahlungBrutto)} brutto, fällig am ${datum(r.faelligAm)}
Rechnung: ${r.nummer} an ${a.kunde.email} (erstellt in: ${r.quelle})
KI-Prüfung: ${d.ki.quelle}, ohne Auffälligkeiten
`;
return [{
  json: { ...d, gfInfo: text },
  binary: { data: { data: Buffer.from(text).toString('base64'), mimeType: 'text/plain', fileName: `${r.nummer}-info-gf.txt` } },
}];
