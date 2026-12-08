// Ersatz, solange Claude nicht verbunden ist: einfache Stichwortsuche in den Notizen.
// Findet nur bekannte Formulierungen – die KI versteht auch freie Sätze.
const daten = $input.first().json;
const stichworte = /anzahlung|prozent|%|rabatt|skonto|nachlass|rechnung an|ratenzahlung|vereinbart|abweichend/i;
const treffer = daten.auftrag.notizen.filter(n => stichworte.test(n));

const ki = {
  quelle: 'Stichwortsuche (ohne KI)',
  freigabe: treffer.length === 0,
  hinweise: treffer.map(n => `Notiz mit möglicher Sonderabsprache: „${n}“`),
};

return [{ json: { ...daten, ki } }];
