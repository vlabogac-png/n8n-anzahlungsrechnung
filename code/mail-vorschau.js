// Demo-Modus: statt zu versenden wird die E-Mail als Datei abgelegt.
const d = $input.first().json;
const vorschau = `An: ${d.mail.an}
Betreff: ${d.mail.betreff}
Anhang: ${d.rechnung.nummer}.pdf

${d.mail.text}
`;
return [{
  json: d,
  binary: { data: { data: Buffer.from(vorschau).toString('base64'), mimeType: 'text/plain', fileName: `${d.rechnung.nummer}-email.txt` } },
}];
