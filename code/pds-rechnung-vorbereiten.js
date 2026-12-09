// Nimmt den gefundenen pds-Auftrag und baut die Anfrage für die Anzahlungsrechnung.
// pds rechnet Beträge und Steuern selbst, vergibt die fortlaufende Rechnungsnummer und bucht den Beleg.
const d = $('PDS: Adressen vorbereiten').first().json;
const e = d.einstellungen;
const antwort = $input.first().json;

// PLATZHALTER: Aufbau der Antwort laut pds-Doku anpassen
const treffer = antwort.data || antwort.items || [];
if (treffer.length !== 1) {
  throw new Error(`${treffer.length} pds-Aufträge zur Pipedrive-Nummer ${d.auftrag.dealId} gefunden, erwartet genau einen`);
}
const auftragId = treffer[0].id;

const anlegenUrl = e.pdsBasisUrl + e.pdsPfade.anzahlungAnlegen.replace('{auftragId}', encodeURIComponent(auftragId));
const body = { // PLATZHALTER-Felder
  prozent: d.rechnung.anzahlungProzent,
  zahlungszielTage: e.zahlungszielTage,
  text: `Anzahlung ${d.rechnung.anzahlungProzent} % laut Auftragsbestätigung`,
};
return [{ json: { ...d, pds: { ...d.pds, auftragId, anlegenUrl, body } } }];
