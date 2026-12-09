// Zentrale Einstellungen – hier wird der Workflow an den Betrieb angepasst.
// Im Demo-Modus sind alle externen Systeme aus: Daten kommen aus Testaufträgen,
// Rechnung, E-Mail und Info an die Geschäftsführung landen als Dateien im Ausgang-Ordner.
const webhook = $input.first().json;

return [{
  json: {
    dealId: webhook.body.data.id,
    einstellungen: {
      anzahlungProzent: 30,          // Anteil der Auftragssumme
      zahlungszielTage: 10,
      pipedriveVerbunden: false,     // true = Auftragsdaten live aus Pipedrive laden
      pipedriveBasisUrl: 'https://DEINE-FIRMA.pipedrive.com',
      claudeVerbunden: false,        // true = KI-Prüfung über die Claude-API (Zugangsdaten in n8n hinterlegen)
      mailVersand: false,            // true = Rechnung wirklich per E-Mail verschicken (SMTP / Microsoft 365)
      pdsVerbunden: false,           // true = Anzahlungsrechnung im ERP (pds) anlegen: Nummer, Buchung und PDF kommen von dort
      pdsBasisUrl: 'https://PDS-SERVER/api',
      // Pfade der pds-API. Platzhalter, bis die API-Dokumentation von pds vorliegt.
      pdsPfade: {
        auftragSuchen: '/PLATZHALTER/auftraege?externeNummer={dealId}',
        anzahlungAnlegen: '/PLATZHALTER/auftraege/{auftragId}/anzahlungsrechnungen',
        belegPdf: '/PLATZHALTER/belege/{belegId}/pdf',
      },
      // Eigenes Feld am Pipedrive-Auftrag für die Nummer der Anzahlungsrechnung (Schutz vor doppelten Rechnungen)
      pipedriveFeldRechnungNr: 'HIER_FELD_ID_ANZAHLUNGSRECHNUNG',
      ausgangOrdner: '__AUSGANG__',          // setzt build_workflow.py auf <Repo>/ausgang
      chromePfad: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
      firma: {
        name: 'Muster Solar GmbH (Beispiel)',
        zeile: 'Musterstraße 1 · 35000 Musterstadt',
        mail: 'buchhaltung@example.com',
        iban: 'DE00 0000 0000 0000 0000 00 (Beispiel)',
        geschaeftsfuehrungMail: 'gf@example.com',
      },
    },
  },
}];
