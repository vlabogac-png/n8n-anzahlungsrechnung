// Zusammenführen: Pflichtangaben vollständig UND keine Sonderabsprache -> automatischer Versand.
const daten = $input.first().json;
const gruende = [...daten.pruefung.fehlende, ...daten.ki.hinweise];

return [{
  json: {
    ...daten,
    freigabe: daten.pruefung.fehlende.length === 0 && daten.ki.freigabe,
    gruende,
  },
}];
