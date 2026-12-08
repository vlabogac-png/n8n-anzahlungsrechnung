// Liest die Antwort von Claude aus. Bei Ablehnung, Abbruch oder unlesbarer Antwort
// gilt: lieber ein Mensch schaut drauf, als dass eine falsche Rechnung rausgeht.
const vorher = $('KI-Anfrage vorbereiten').first().json;
const antwort = $input.first().json;

let ki;
try {
  if (antwort.error) throw new Error(antwort.error.message || JSON.stringify(antwort.error));
  if (antwort.stop_reason === 'refusal') throw new Error('KI hat die Anfrage abgelehnt');
  if (antwort.stop_reason === 'max_tokens') throw new Error('Antwort der KI abgeschnitten');
  const text = (antwort.content || []).find(b => b.type === 'text');
  if (!text) throw new Error('Keine Textantwort der KI');
  const json = JSON.parse(text.text);
  ki = { quelle: 'Claude', freigabe: json.freigabe === true, hinweise: json.hinweise || [] };
} catch (e) {
  ki = { quelle: 'Claude', freigabe: false, hinweise: [`KI-Prüfung fehlgeschlagen: ${e.message}`] };
}

const { anfrage, ...rest } = vorher;
return [{ json: { ...rest, ki } }];
