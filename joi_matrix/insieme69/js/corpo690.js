/* Joi 6.9 — corpo690.js: attenzione (salienza) ed energia del Brain. GPL-3.0.
 * Fino alla 6.8 erano ferme: la salienza era tanh(norma del ricordo + …) e con centinaia di neuroni la norma vale una decina, quindi sempre 1; l'energia si consumava secondo la stessa norma e recuperava solo se la salienza scendeva, quindi arrivava a 0 in una decina di messaggi e ci restava.
 *  - salienza: quanto questo messaggio si scosta da ciò che è abituale per questo individuo (ricordo richiamato, sorpresa), più il tono e, dalla 6.9, il cambio di modo dell'insieme dei moduli. Media .5, qualunque sia il numero di neuroni.
 *  - energia: si consuma con l'attività, in proporzione a quella abituale, e torna con il riposo vero (il tempo che passa, anche a pagina chiusa) e con il sonno. */
const CORPO690 = { costo: .0075, ricordi: .1, riposo: 1200000, sonno: .7, kr: .6, ks: .9, kt: 1.5, kn: 1.5, finestra: 60, ferma: .2, attivita: .2, inizio: { ricordo: [.325, .005], sorpresa: [.96, .003] }, ora: () => Date.now() };
function corpo690Nuovo() { const i = CORPO690.inizio; return { ricordo: { m: i.ricordo[0], v: i.ricordo[1] }, sorpresa: { m: i.sorpresa[0], v: i.sorpresa[1] }, novita: null, ora: null }; }
/** scarto dall'abituale, in deviazioni standard; poi l'abituale si aggiorna */
function scarto690(s, x) { const z = Math.max(-3, Math.min(3, (x - s.m) / Math.sqrt(Math.max(s.v, 1e-6)))), a = 1 / CORPO690.finestra, d = x - s.m; s.m += a * d; s.v = (1 - a) * (s.v + a * d * d); return z; }
function salienza690(b, ricordo, tono, sorpresa) {
  const c = b.corpo690 || (b.corpo690 = corpo690Nuovo()), K = CORPO690, z = K.kr * (b.memory.keys.length ? scarto690(c.ricordo, ricordo / Math.sqrt(b.d)) : 0) + K.ks * scarto690(c.sorpresa, sorpresa) + K.kt * tono + (c.novita === null ? 0 : K.kn * (c.novita - K.ferma)); c.novita = null; return 1 / (1 + Math.exp(-z));
}
function riposa690(b, ms) { if (ms > 0) b.energy = clip(1 - (1 - b.energy) * Math.exp(-ms / CORPO690.riposo), 0, 1); }
function energia690(b, attivita) { const c = b.corpo690 || (b.corpo690 = corpo690Nuovo()), t = CORPO690.ora(); if (c.ora !== null) riposa690(b, t - c.ora); c.ora = t; b.energy = clip(b.energy - CORPO690.costo * attivita / (CORPO690.attivita * Math.sqrt(b.d)), 0, 1); return b.energy; }
/** un salvataggio fino alla 6.8 ha l'energia ferma a 0 e tutti i ricordi con salienza 1: non dicono niente, si riparte riposati e con i ricordi alla pari */
function migra690(b, sb) { if (sb && sb.corpo690) { b.corpo690 = sb.corpo690; return false; } b.corpo690 = corpo690Nuovo(); b.energy = 1; if (b.memory && Array.isArray(b.memory.salience)) b.memory.salience = b.memory.salience.map(x => x * .5); return true; }
