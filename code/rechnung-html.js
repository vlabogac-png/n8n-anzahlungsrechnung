// Erzeugt die Anzahlungsrechnung als HTML (wird danach zu PDF).
// Im echten Betrieb vergibt das ERP (PDS) Rechnungsnummer und Beleg – dann wird dieser
// Schritt durch einen API-Aufruf an PDS ersetzt, der das fertige PDF zurückgibt.
const d = $input.first().json;
const { rechnung: r, auftrag: a, einstellungen: e } = d;
const eur = (x) => x.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
const datum = (iso) => iso.split('-').reverse().join('.');
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const posZeilen = r.positionen.map(p => `
  <tr><td>${esc(p.bezeichnung)}</td><td class="r">${p.steuersatz} %</td><td class="r">${eur(p.netto)}</td></tr>`).join('');
const steuerZeilen = r.steuerzeilen.map(z => `
  <tr><td>Anzahlung ${r.anzahlungProzent} % auf ${eur(z.auftragNetto)} (${z.steuersatz} % USt)</td>
      <td class="r">${eur(z.anzahlungNetto)}</td><td class="r">${eur(z.ust)}</td><td class="r">${eur(z.anzahlungBrutto)}</td></tr>`).join('');

const html = `<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>${r.nummer}</title>
<style>
 @page{size:A4;margin:18mm 18mm 16mm}
 body{font-family:-apple-system,"Helvetica Neue",Arial,sans-serif;font-size:10pt;color:#191919;line-height:1.45}
 .kopf{display:flex;justify-content:space-between;border-bottom:2px solid #191919;padding-bottom:5mm}
 .firma{font-weight:700;letter-spacing:.15em;text-transform:uppercase}
 .klein{font-size:8.5pt;color:#6f6e69}
 .adresse{margin:12mm 0 10mm}
 h1{font-size:15pt;margin:0 0 2mm}
 .meta td{padding:0 8mm 0 0}
 table.t{width:100%;border-collapse:collapse;margin-top:6mm}
 table.t th{text-align:left;font-size:8.5pt;color:#6f6e69;border-bottom:1px solid #191919;padding:1.5mm 0}
 table.t td{border-bottom:1px solid #e9e9e7;padding:1.8mm 0;vertical-align:top}
 .r{text-align:right;white-space:nowrap;padding-left:4mm}
 table.t th.r{text-align:right}
 .summe td{font-weight:700;border-bottom:2px solid #191919}
 .hinweis{margin-top:8mm;font-size:9pt}
</style></head><body>
<div class="kopf"><div><div class="firma">${esc(e.firma.name)}</div><div class="klein">${esc(e.firma.zeile)}</div></div>
<div class="klein" style="text-align:right">${esc(e.firma.mail)}</div></div>
<div class="adresse"><div class="klein">${esc(e.firma.name)} · ${esc(e.firma.zeile)}</div>
${a.kunde.firma ? esc(a.kunde.firma) + '<br>' : ''}${esc(a.kunde.name)}<br>${esc(a.kunde.strasse)}<br>${esc(a.kunde.plz)} ${esc(a.kunde.ort)}</div>
<h1>Anzahlungsrechnung</h1>
<table class="meta"><tr><td>Rechnungsnr.: <b>${r.nummer}</b></td><td>Datum: ${datum(r.datum)}</td><td>Auftrag: ${a.dealId}</td></tr></table>
<p>Guten Tag ${esc(a.kunde.name)},</p>
<p>vielen Dank für Ihren Auftrag „${esc(a.titel)}“. Wie vereinbart berechnen wir eine Anzahlung von ${r.anzahlungProzent} % der Auftragssumme.</p>
<table class="t"><tr><th>Auftragsumfang</th><th class="r">USt</th><th class="r">Netto</th></tr>${posZeilen}
<tr><td><b>Auftragssumme netto</b></td><td></td><td class="r"><b>${eur(r.auftragNetto)}</b></td></tr></table>
<table class="t"><tr><th>Anzahlung</th><th class="r">Netto</th><th class="r">USt</th><th class="r">Brutto</th></tr>${steuerZeilen}
<tr class="summe"><td>Zu zahlen</td><td class="r">${eur(r.anzahlungNetto)}</td><td class="r">${eur(r.ust)}</td><td class="r">${eur(r.anzahlungBrutto)}</td></tr></table>
<div class="hinweis">
<p>Bitte überweisen Sie <b>${eur(r.anzahlungBrutto)}</b> bis zum <b>${datum(r.faelligAm)}</b> auf ${esc(e.firma.iban)}, Verwendungszweck ${r.nummer}.</p>
${r.nullsteuerHinweis ? '<p>Für Photovoltaikanlage und Speicher gilt der Nullsteuersatz nach § 12 Abs. 3 UStG.</p>' : ''}
<p>Die Anzahlung wird in der Schlussrechnung verrechnet.</p>
<p class="klein">Beispielrechnung, erstellt automatisch mit n8n (Arbeitsprobe).</p></div>
</body></html>`;

return [{
  json: { ...d, dateien: { html: `${e.ausgangOrdner}/${r.nummer}.html`, pdf: `${e.ausgangOrdner}/${r.nummer}.pdf` } },
  binary: { data: { data: Buffer.from(html).toString('base64'), mimeType: 'text/html', fileName: `${r.nummer}.html` } },
}];
