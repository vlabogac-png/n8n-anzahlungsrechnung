// Berechnet die Anzahlung je Steuersatz und prüft, ob alle Pflichtangaben da sind.
// Nullsteuersatz (§ 12 Abs. 3 UStG): PV-Module, Wechselrichter, Speicher und deren Montage
// auf oder bei Wohngebäuden, bis 30 kWp gilt die Voraussetzung als erfüllt.
// Wallbox und sonstige Leistungen: 19 %.
const { einstellungen, auftrag } = $input.first().json;
const r2 = (x) => Math.round(x * 100) / 100;

const nullsteuerMoeglich = auftrag.objekt.art === 'Wohngebäude' && auftrag.objekt.kwp !== null && auftrag.objekt.kwp <= 30;
const steuersatz = (pos) => (nullsteuerMoeglich && ['pv', 'speicher'].includes(pos.kategorie)) ? 0 : 19;

const positionen = auftrag.positionen.map(p => ({
  ...p,
  netto: r2(p.menge * p.einzelpreisNetto),
  steuersatz: steuersatz(p),
}));

const gruppen = {};
for (const p of positionen) {
  gruppen[p.steuersatz] = gruppen[p.steuersatz] || { steuersatz: p.steuersatz, auftragNetto: 0 };
  gruppen[p.steuersatz].auftragNetto = r2(gruppen[p.steuersatz].auftragNetto + p.netto);
}
const pct = einstellungen.anzahlungProzent;
const steuerzeilen = Object.values(gruppen).map(g => {
  const anzahlungNetto = r2(g.auftragNetto * pct / 100);
  const ust = r2(anzahlungNetto * g.steuersatz / 100);
  return { ...g, anzahlungNetto, ust, anzahlungBrutto: r2(anzahlungNetto + ust) };
});

const summe = (k) => r2(steuerzeilen.reduce((s, z) => s + z[k], 0));
const heute = new Date();
const faellig = new Date(heute.getTime() + einstellungen.zahlungszielTage * 86400000);
const iso = (d) => d.toISOString().slice(0, 10);

// Pflichtangaben prüfen – fehlt etwas, geht der Auftrag an das Backoffice statt an den Kunden.
const fehlende = [];
if (!auftrag.kunde.email) fehlende.push('E-Mail-Adresse des Kunden fehlt');
if (!auftrag.kunde.strasse || !auftrag.kunde.plz || !auftrag.kunde.ort) fehlende.push('Rechnungsadresse unvollständig');
if (positionen.length === 0) fehlende.push('Keine Positionen am Auftrag');
if (summe('auftragNetto') <= 0) fehlende.push('Auftragssumme ist 0');
if (auftrag.objekt.kwp === null) fehlende.push('Anlagenleistung (kWp) fehlt – Steuersatz nicht sicher bestimmbar');

const rechnung = {
  nummer: `AR-${heute.getFullYear()}-${auftrag.dealId}`,
  datum: iso(heute),
  faelligAm: iso(faellig),
  anzahlungProzent: pct,
  nullsteuerHinweis: steuerzeilen.some(z => z.steuersatz === 0),
  positionen,
  steuerzeilen,
  auftragNetto: summe('auftragNetto'),
  anzahlungNetto: summe('anzahlungNetto'),
  ust: summe('ust'),
  anzahlungBrutto: summe('anzahlungBrutto'),
};

return [{ json: { einstellungen, auftrag, rechnung, pruefung: { fehlende } } }];
