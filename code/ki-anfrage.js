// Baut die Anfrage an Claude. Beträge und Kundentexte kommen nie von der KI –
// sie liest nur die freien Notizen am Auftrag und meldet Sonderabsprachen, die eine
// automatische Rechnung falsch machen würden. Die Antwort kommt als festes JSON.
const { auftrag, rechnung } = $input.first().json;

// Datenminimierung: Claude bekommt keine Namen, keinen Auftragstitel und keine Adresse,
// nur was für den Abgleich der Notizen mit der Rechnung nötig ist.
const daten = {
  objekt: auftrag.objekt,
  positionen: rechnung.positionen.map(p => `${p.bezeichnung}: ${p.netto} € netto, ${p.steuersatz} % USt`),
  geplanteAnzahlung: `${rechnung.anzahlungProzent} % = ${rechnung.anzahlungBrutto} € brutto, fällig ${rechnung.faelligAm}`,
  notizen: auftrag.notizen,
};

const anfrage = {
  model: 'claude-opus-5-5',
  max_tokens: 2000,
  fallbacks: 'default',
  output_config: {
    effort: 'low',
    format: {
      type: 'json_schema',
      schema: {
        type: 'object',
        properties: {
          freigabe: { type: 'boolean', description: 'true, wenn die Anzahlungsrechnung genau so automatisch verschickt werden kann' },
          hinweise: { type: 'array', items: { type: 'string' }, description: 'Konkrete Punkte, die ein Mensch prüfen sollte' },
        },
        required: ['freigabe', 'hinweise'],
        additionalProperties: false,
      },
    },
  },
  system:
    'Du prüfst Aufträge eines Solar-Fachbetriebs, bevor automatisch eine Anzahlungsrechnung verschickt wird. ' +
    'Lies die Notizen des Vertriebs und vergleiche sie mit der geplanten Rechnung. ' +
    'Gib freigabe=false nur bei echten Widersprüchen oder Sonderabsprachen, die Betrag, Prozentsatz, Fälligkeit, ' +
    'Rechnungsempfänger oder Steuersatz betreffen. Organisatorische Notizen (Termine, Kontaktwunsch) sind kein Grund. ' +
    'Formuliere Hinweise kurz und konkret auf Deutsch.',
  messages: [{ role: 'user', content: JSON.stringify(daten, null, 2) }],
};

return [{ json: { ...$input.first().json, anfrage } }];
