// Arbitro, passo 0: che cosa proporrebbe OGNI modulo della 6.9.2 a ogni messaggio, invece del primo che si fa avanti. Sola lettura della pagina. GPL-3.0.
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => { const c = await chromium.launch({ args: ['--no-sandbox', '--js-flags=--max-old-space-size=8192'] }), p = await c.newPage();
await p.goto('file://' + path.resolve(process.argv[2]), { timeout: 900000 }); await p.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled && window.Joi653 && Joi653.stato.pronto", null, { timeout: 900000 }); console.log('aperta');
await p.evaluate(() => JoiEmozioni.prepara());
const D = JSON.parse(fs.readFileSync('/home/user/v700/rr/estratti.json')).R, S = JSON.parse(fs.readFileSync('/home/user/v700/rr/scelti.json')), out = [], t0 = Date.now();
for (const l of ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']) for (const m of D.filter(d => d.L === l && S.includes(d.i))) {
  const r = await p.evaluate(async ([q, l, i]) => { const o = {}, id = 'arbitro' + i, prova = async (n, f) => { try { const x = await Promise.race([f(), new Promise(r => setTimeout(() => r('TEMPO'), 9000))]); if (x) o[n] = x; } catch (e) { o[n] = { errore: String(e).slice(0, 160) }; } };
    const T = d => d && d.testo ? { t: d.testo, a: d.atto || d.tipo || '', f: d.fiducia ?? null, s: d.fonte || '' } : null, K = k => k && k.sentences && k.sentences.length ? { t: k.sentences.join(' '), a: k.title || '', f: k.fiducia ?? k.conf ?? null } : null, old = activeConvId; activeConvId = id;
    await prova('dialogo', async () => T(joiDialogo().risposta(q, { lingua: l, rispondiDiretto: () => null, seme: i })));
    await prova('ascolto', async () => T(await JoiPsi.ascolta(q, l, id, { moltiplicatore: psi656Molt(l === 'it'), emozione: true, insieme: true, frena: 1 })));
    await prova('emozioni', async () => T(await JoiEmozioni.rispondi(q, l, id, {})));
    await prova('mondo', async () => { const M = l === 'it' ? joiMondo() : joiMondoML(l); return T(M && M.rispondi(q)); });
    await prova('sapere', async () => K(await joiSapere657(q, l)));
    await prova('conoscenza', async () => K(await joiKnowledge6(q, l, false)));
    await prova('persone', async () => T(await JoiPersone.rispondi(q, l)));
    activeConvId = old; return o; }, [m.q, l, m.i]).catch(e => ({ errore: String(e).slice(0, 200) }));
  out.push({ i: m.i, L: l, q: m.q, r }); if (out.length % 20 === 0) console.log(out.length, Math.round((Date.now() - t0) / out.length)); fs.writeFileSync(process.argv[3], JSON.stringify(out)); }
await c.close(); console.log('fine'); })().catch(e => { console.error(String(e).slice(0, 800)); process.exit(1); });
