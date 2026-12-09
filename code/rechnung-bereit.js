// Demo-Weg: Rechnungsdaten und das selbst erzeugte PDF für den Versand zusammenlegen.
const d = $('Rechnung als HTML').first().json;
return [{
  json: { ...d, rechnung: { ...d.rechnung, quelle: 'eigenes PDF (Demo)' } },
  binary: $input.first().binary,
}];
