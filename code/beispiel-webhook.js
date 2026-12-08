// Simuliert den Webhook, den Pipedrive schickt, wenn ein Auftrag auf "gewonnen" gesetzt wird.
// Testfall A: Privathaus, alles in Ordnung -> Rechnung geht automatisch raus.
// Testfall B: Gewerbe mit Sonderabsprache in der Notiz -> geht zur Prüfung ans Backoffice.
const TESTFALL = 'A';

const dealId = TESTFALL === 'A' ? 4711 : 4712;

return [{
  json: {
    body: {
      meta: { action: 'change', entity: 'deal', version: '2.0' },
      data: { id: dealId, status: 'won' },
      previous: { status: 'open' },
    },
  },
}];
