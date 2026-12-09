// Liest die angelegte Rechnung aus der pds-Antwort (PLATZHALTER-Feldnamen).
const d = $('PDS: Rechnung vorbereiten').first().json;
const e = d.einstellungen;
const beleg = $input.first().json.data || $input.first().json;
if (!beleg.id || !beleg.nummer) throw new Error('pds hat keine Belegnummer zurückgegeben');

const pdfUrl = e.pdsBasisUrl + e.pdsPfade.belegPdf.replace('{belegId}', encodeURIComponent(beleg.id));
return [{ json: { ...d, pds: { ...d.pds, belegId: beleg.id, nummer: beleg.nummer, betragBrutto: Number(beleg.betragBrutto), pdfUrl } } }];
