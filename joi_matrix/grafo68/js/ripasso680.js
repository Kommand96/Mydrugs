/* Joi 6.8 — ripasso680.js: un salvataggio della 6.6 o più vecchio ha un Brain più piccolo, che non si può copiare in quello nuovo. Le conversazioni però ci sono: il Brain nuovo le rilegge nell'ordine, un messaggio alla volta,
 * come le ha vissute quello vecchio (le frasi della persona con il loro peso, le proprie senza), e arriva all'avvio con la memoria di ciò che si era detto. Fino a RIPASSO680 messaggi, i più recenti: circa due secondi. GPL-3.0. */
const RIPASSO680 = 240; let ripassati680 = 0;
function messaggi680(C, attiva) {
  const L = Object.entries(C || {}).filter(([, c]) => c && Array.isArray(c.messages)), quando = ([, c]) => Math.max(0, +c.updatedAt || 0, +c.createdAt || 0, ...c.messages.map(m => +m.ts || +m.time || 0));
  L.sort((a, b) => (a[0] === String(attiva)) - (b[0] === String(attiva)) || quando(a) - quando(b)); return L.flatMap(([, c]) => c.messages).filter(m => m && typeof m.text === 'string' && m.text.trim()).slice(-RIPASSO680);
}
function ripassa680(b, C, attiva) {
  ripassati680 = 0; for (const m of messaggi680(C, attiva)) try { b.step(textEmbed(m.text.slice(0, 2000), b.inputDim), m.role === 'user' ? Math.tanh((m.text.match(/[!?]/g) || []).length * 0.3) : 0); ripassati680++; } catch (e) { console.warn('ripasso680', e); break; }
  return ripassati680;
}
