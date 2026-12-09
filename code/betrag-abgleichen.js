// Vergleicht den Betrag aus pds mit der eigenen Berechnung aus Teil 3.
// Weicht er ab, geht nichts an den Kunden und das Backoffice schaut drauf.
const d = $('PDS: Antwort auslesen').first().json;
const pdf = $input.first().binary.data;
const abweichung = Math.round((d.pds.betragBrutto - d.rechnung.anzahlungBrutto) * 100) / 100;
const betragStimmt = Math.abs(abweichung) < 0.01;
const eur = (x) => x.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });

const gruende = betragStimmt ? [] : [
  `Betrag aus pds (${eur(d.pds.betragBrutto)}) weicht von der eigenen Berechnung (${eur(d.rechnung.anzahlungBrutto)}) ab.`,
  `Rechnung ${d.pds.nummer} ist in pds angelegt, aber nicht verschickt.`,
];
return [{
  json: { ...d, rechnung: { ...d.rechnung, nummer: d.pds.nummer, quelle: 'pds' }, betragStimmt, gruende },
  binary: { data: { ...pdf, fileName: `${d.pds.nummer}.pdf`, mimeType: 'application/pdf' } },
}];
