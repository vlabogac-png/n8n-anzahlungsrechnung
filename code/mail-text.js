// Fester E-Mail-Text: bei Rechnungen soll jede Mail gleich und verlässlich sein.
// Daten und PDF kommen vom Eingang: entweder aus PDS oder aus dem selbst erzeugten Demo-PDF.
const d = $input.first().json;
const { rechnung: r, auftrag: a, einstellungen: e } = d;
const eur = (x) => x.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
const datum = (iso) => iso.split('-').reverse().join('.');
const anrede = `Guten Tag ${a.kunde.name}`;

const betreff = `Ihre Anzahlungsrechnung ${r.nummer} – ${a.titel}`;
const text = `${anrede},

vielen Dank für Ihr Vertrauen! Im Anhang finden Sie die Anzahlungsrechnung ${r.nummer} über ${eur(r.anzahlungBrutto)}.
Bitte überweisen Sie den Betrag bis zum ${datum(r.faelligAm)}. Sobald die Anzahlung eingegangen ist, melden wir uns mit dem Montagetermin.

Bei Fragen erreichen Sie uns unter ${e.firma.mail}.

Viele Grüße
Ihr Team von ${e.firma.name}`;

return [{
  json: { ...d, mail: { an: a.kunde.email, betreff, text } },
  binary: $input.first().binary,
}];
