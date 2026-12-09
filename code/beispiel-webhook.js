// Simuliert den Webhook, den Pipedrive schickt, wenn ein Auftrag auf "gewonnen" gesetzt wird.
// Testfall A: Privathaus, alles in Ordnung -> Rechnung geht automatisch raus.
// Testfall B: Gewerbe mit Sonderabsprache in der Notiz -> geht zur Prüfung ans Backoffice.
// Testfall C: Auftrag hat schon eine Anzahlungsrechnung -> es passiert nichts.
const TESTFALL = 'A';

const dealId = { A: 4711, B: 4712, C: 4713 }[TESTFALL];

return [{
  json: {
    body: {
      meta: { action: 'change', entity: 'deal', version: '2.0' },
      data: { id: dealId, status: 'won' },
      previous: { status: 'open' },
    },
  },
}];
