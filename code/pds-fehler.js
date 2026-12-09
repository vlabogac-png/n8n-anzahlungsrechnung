// Ein pds-Schritt ist fehlgeschlagen: nichts geht an den Kunden, das Backoffice bekommt eine Aufgabe.
const d = $('PDS: Adressen vorbereiten').first().json;
const f = $input.first().json;
const meldung = typeof f.error === 'string' ? f.error : (f.error?.message || f.message || JSON.stringify(f));

let angelegt = null;
try { angelegt = $('PDS: Antwort auslesen').first().json.pds.nummer; } catch (e) { /* Rechnung noch nicht angelegt */ }

const gruende = [`pds-Schnittstelle: ${meldung}`];
if (angelegt) gruende.push(`Rechnung ${angelegt} ist in pds schon angelegt. Nicht neu anlegen, nur prüfen und versenden.`);
return [{ json: { ...d, gruende } }];
