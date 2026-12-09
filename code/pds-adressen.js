// Baut die Adresse, unter der der passende Auftrag in pds gesucht wird.
// Pfade und Feldnamen der pds-API sind Platzhalter (siehe Einstellungen), bis die Doku vorliegt.
const d = $input.first().json;
const e = d.einstellungen;
const suchUrl = e.pdsBasisUrl + e.pdsPfade.auftragSuchen.replace('{dealId}', encodeURIComponent(d.auftrag.dealId));
return [{ json: { ...d, pds: { suchUrl } } }];
