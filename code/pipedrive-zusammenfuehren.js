// Führt die Antworten der Pipedrive-API (v2) zu einem einheitlichen Auftrag zusammen.
// Die IDs der eigenen Felder (Objektart, kWp, Adresse) sind je Pipedrive-Konto verschieden
// und müssen unten eingetragen werden.
const FELDER = {
  objektart: 'HIER_FELD_ID_OBJEKTART', // Auswahlfeld: Wohngebäude / Gewerbe
  kwp: 'HIER_FELD_ID_KWP',             // Zahl: Anlagenleistung in kWp
  strasse: 'HIER_FELD_ID_STRASSE',
  plz: 'HIER_FELD_ID_PLZ',
  ort: 'HIER_FELD_ID_ORT',
};

const basis = $('Einstellungen').first().json;
const deal = $('Pipedrive: Auftrag laden').first().json.data;
const person = $('Pipedrive: Kunde laden').first().json.data;
const produkte = $('Pipedrive: Positionen laden').first().json.data || [];
const notizen = ($('Pipedrive: Notizen laden').first().json.data || []).map(n => n.content.replace(/<[^>]+>/g, ' ').trim());

const cf = deal.custom_fields || {};
const kategorie = (name) => {
  const n = name.toLowerCase();
  if (n.includes('speicher')) return 'speicher';
  if (n.includes('wallbox')) return 'wallbox';
  if (n.includes('pv') || n.includes('modul') || n.includes('wechselrichter')) return 'pv';
  return 'sonstiges';
};
const primaerMail = (person.emails || []).find(e => e.primary) || (person.emails || [])[0];

const auftrag = {
  dealId: deal.id,
  titel: deal.title,
  kunde: {
    name: person.name,
    firma: deal.org_name || null,
    strasse: cf[FELDER.strasse] || null,
    plz: cf[FELDER.plz] || null,
    ort: cf[FELDER.ort] || null,
    email: primaerMail ? primaerMail.value : null,
  },
  objekt: { art: cf[FELDER.objektart] || 'unbekannt', kwp: Number(cf[FELDER.kwp]) || null },
  positionen: produkte.map(p => ({
    bezeichnung: p.name,
    menge: p.quantity,
    einzelpreisNetto: p.item_price,
    kategorie: kategorie(p.name),
  })),
  notizen,
  verkaeufer: deal.owner_name || '',
  anzahlungsrechnungNr: cf[basis.einstellungen.pipedriveFeldRechnungNr] || null,
};

return [{ json: { dealId: basis.dealId, einstellungen: basis.einstellungen, auftrag } }];
