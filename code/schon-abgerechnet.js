// Am Auftrag steht schon eine Anzahlungsrechnung (z. B. Auftrag wieder geöffnet und erneut gewonnen).
// Es wird nichts verschickt. Im Demo-Modus landet ein kurzer Vermerk im Ausgang-Ordner.
const d = $input.first().json;
const text = `Keine neue Anzahlungsrechnung: Auftrag ${d.auftrag.dealId} hat schon die Rechnung ${d.auftrag.anzahlungsrechnungNr}.\n`;
return [{
  json: d,
  binary: { data: { data: Buffer.from(text).toString('base64'), mimeType: 'text/plain', fileName: `Auftrag-${d.auftrag.dealId}-schon-abgerechnet.txt` } },
}];
