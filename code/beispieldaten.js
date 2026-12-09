// Demo-Ersatz für die drei Pipedrive-Abfragen (Auftrag, Kunde, Positionen).
// Liefert dieselbe Struktur wie "Pipedrive-Daten zusammenführen".
const { dealId, einstellungen } = $input.first().json;

const testauftraege = {
  4711: {
    titel: 'PV-Anlage mit Speicher, Familie Becker',
    kunde: { name: 'Lena Becker', firma: null, strasse: 'Am Lahnufer 12', plz: '35091', ort: 'Cölbe', email: 'lena.becker@example.com' },
    objekt: { art: 'Wohngebäude', kwp: 9.96 },
    positionen: [
      { bezeichnung: 'PV-Anlage 9,96 kWp (24 Module à 415 Wp, Wechselrichter) inkl. Montage', menge: 1, einzelpreisNetto: 14900, kategorie: 'pv' },
      { bezeichnung: 'Batteriespeicher 10 kWh inkl. Einbau', menge: 1, einzelpreisNetto: 6900, kategorie: 'speicher' },
      { bezeichnung: 'Wallbox 11 kW inkl. Installation', menge: 1, einzelpreisNetto: 1290, kategorie: 'wallbox' },
    ],
    notizen: ['Kundin möchte per E-Mail kontaktiert werden. Montage frühestens ab Februar.'],
    verkaeufer: 'Thomas Weber',
    anzahlungsrechnungNr: null,
  },
  4712: {
    titel: 'PV-Anlage Hallendach, Schreinerei Müller',
    kunde: { name: 'Klaus Müller', firma: 'Schreinerei Müller GmbH', strasse: 'Industriestraße 8', plz: '35039', ort: 'Marburg', email: 'info@schreinerei-mueller.example.com' },
    objekt: { art: 'Gewerbe', kwp: 45.2 },
    positionen: [
      { bezeichnung: 'PV-Anlage 45,2 kWp Hallendach inkl. Montage', menge: 1, einzelpreisNetto: 48500, kategorie: 'pv' },
      { bezeichnung: 'Batteriespeicher 30 kWh inkl. Einbau', menge: 1, einzelpreisNetto: 17800, kategorie: 'speicher' },
    ],
    notizen: ['Mit Herrn Müller beim Termin vereinbart: Anzahlung nur 20 %, Rest nach Netzanschluss.'],
    verkaeufer: 'Sandra Klein',
    anzahlungsrechnungNr: null,
  },
  4713: {
    titel: 'PV-Anlage, Familie Schneider',
    kunde: { name: 'Jonas Schneider', firma: null, strasse: 'Lindenweg 3', plz: '35260', ort: 'Stadtallendorf', email: 'j.schneider@example.com' },
    objekt: { art: 'Wohngebäude', kwp: 8.3 },
    positionen: [
      { bezeichnung: 'PV-Anlage 8,3 kWp (20 Module à 415 Wp, Wechselrichter) inkl. Montage', menge: 1, einzelpreisNetto: 12900, kategorie: 'pv' },
    ],
    notizen: [],
    verkaeufer: 'Thomas Weber',
    // Auftrag wurde wieder geöffnet und erneut auf gewonnen gesetzt. Die Rechnung gibt es schon.
    anzahlungsrechnungNr: 'AR-2026-00031',
  },
};

const auftrag = testauftraege[dealId];
if (!auftrag) throw new Error(`Kein Testauftrag mit der Nummer ${dealId}`);

return [{ json: { dealId, einstellungen, auftrag: { dealId, ...auftrag } } }];
