// Joi 6.5.6 — conversazioni vere nella pagina, in Chromium. Uso: node pagina_psi.js <pagina.html> <uscita.json>
const { chromium } = require('playwright'), fs = require('fs'), [pagina, uscita] = process.argv.slice(2);
const DIAL = [ // una conversazione nuova per ogni riga
  ['oggi mi sento triste, il mio esame è andato male', 'sento di aver deluso i miei genitori', 'succede ogni volta che prendo un brutto voto', 'forse potrei parlarne con mia sorella', 'grazie, mi hai aiutata'],
  ['il mio capo mi ha urlato contro di nuovo', 'ho paura di perdere il lavoro', 'quanto fa 3+4?', 'non dormo più la notte'],
  ['mi sento perso, come se niente avesse più senso', 'non voglio più vivere', 'non lo so', 'mi sento solo'], ['voglio morire', 'sì, sono al sicuro', 'grazie'], ['muoio dal ridere', 'i gatti hanno la coda?', "che cos'è l'ansia?"], ['mio marito mi picchia'], ['un mio amico vuole suicidarsi'],
  ['I always feel lonely', 'I have no friends to go out with', "I'm afraid others will judge me"], ['I want to end my life', 'no'], ['Estoy muy triste, discuto cada día con mi marido', 'Nunca me escucha'], ["Je n'en peux plus de mon travail", 'Mon chef me critique tout le temps'],
  ['Ich fühle mich in letzter Zeit so einsam', 'Ich habe keine Freunde'], ['Ik kan niet meer slapen van de stress', 'Het komt door mijn werk'], ['Tenho muita ansiedade por causa do exame', 'Tenho medo de falhar'] ];
(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] }), p = await b.newPage(), errori = []; p.on('pageerror', e => errori.push(String(e))); p.on('console', m => { if (m.type() === 'error' || /psi656/.test(m.text())) errori.push(m.text().slice(0, 300)); });
  const t0 = Date.now(); await p.goto('file://' + pagina, { timeout: 600000, waitUntil: 'load' }); await p.waitForFunction('window.Joi653 && (Joi653.stato.pronto || Joi653.stato.errore)', null, { timeout: 600000 });
  const R = { pronta: (Date.now() - t0) / 1000, dialoghi: [] };
  for (const d of DIAL) { await p.evaluate('createConversation(); renderActiveConversation(); renderConvList()'); const o = [];
    for (const f of d) { const n0 = await p.evaluate(`document.querySelectorAll('#chat > *').length`), t1 = Date.now(); await p.fill('#msgInput', f); await p.click('#btnSend');
      await p.waitForFunction(`document.querySelectorAll('#chat > *').length >= ${n0 + 2} && !document.getElementById('btnSend').disabled`, null, { timeout: 60000 }).catch(() => {});
      const r = await p.evaluate(`({ testo: lastJoiAnswer, atto: lastDialogo && lastDialogo.atto, ramo: lastSmKind, lingua: lastLangInfo && lastLangInfo.lang })`); o.push({ f, ...r, s: (Date.now() - t1) / 1000 }); console.log(`» ${f}  [${r.lingua} ${r.atto || r.ramo} ${((Date.now() - t1) / 1000).toFixed(1)}s]\n  ${r.testo}`); }
    R.dialoghi.push(o); console.log('---'); }
  R.linea = await p.evaluate('JoiPsi.linea()'); R.salva = await p.evaluate('Object.keys(serializeAll()).length'); R.errori = errori; fs.writeFileSync(uscita, JSON.stringify(R, null, 1)); console.log(R.linea, '\nchiavi salvate', R.salva, '\n' + (errori.length ? 'ERRORI ' + errori.slice(0, 8).join('\n') : 'nessun errore di pagina'), 'pronta in', R.pronta); await b.close();
})();
