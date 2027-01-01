// Misura prima/dopo (6.3 vs 6.4) sull'insieme di prova scritto a mano: domande sì/no, aperte e copioni di conversazione,
// inviati alla pagina reale nel browser. Uso: node misura64.js pagina.html etichetta [domande.json]
const { chromium } = require('playwright'); const fs = require('fs');
const F = process.argv[2], TAG = process.argv[3] || 'x';
const D = JSON.parse(fs.readFileSync(process.argv[4] || '/home/user/work/kg64/prova/domande.json', 'utf8'));
const ready = pg => pg.waitForFunction("document.getElementById('btnSend') && !document.getElementById('btnSend').disabled", null, { timeout: 300000 });
async function ask(pg, q) {
  const n = await pg.$$eval('#chat .msg.ai', e => e.length);
  await pg.fill('#msgInput', q); await pg.click('#btnSend');
  try { await pg.waitForFunction((n) => document.querySelectorAll('#chat .msg.ai').length > n && !document.getElementById('btnSend').disabled, n, { timeout: 90000 });
    return await pg.$$eval('#chat .msg.ai', e => e[e.length - 1].firstChild.textContent); } catch (e) { return '<<TIMEOUT>>'; }
}
// giudizio sul solo testo (uguale per le due versioni)
function giudicaConv(tag, t) {
  const [k, arg] = tag.split(':');
  const R = {
    'saluto': /^(ciao|buongiorno|buonasera|salve)/i.test(t), 'stato+domanda': /\b(bene|stanca)\b/i.test(t) && /\?/.test(t),
    'riconosce': /piacere|contenta|bene/i.test(t), 'nome': /Luca/.test(t), 'ricorda': t.includes(arg || ''),
    'empatia': /dispiace|capisco/i.test(t), 'empatia+domanda': /dispiace|capisco/i.test(t) && /\?/.test(t),
    'ringraziamento': /prego|figurati/i.test(t), 'congedo': /a presto|a domani|buonanotte|arrivederci/i.test(t),
    'interesse': /\?/.test(t) && /bello|piace|interessante/i.test(t), 'su_joi': /mi piace/i.test(t),
    'sn': arg === 'n' ? /^(no|probabilmente no)(?![\p{L}])/iu.test(t) : /^(sì|probabilmente sì)(?![\p{L}])/iu.test(t),
    'correzione': /ragione|scusa/i.test(t) && /\bno\b/i.test(t), 'complimento': /grazie/i.test(t), 'gioia': /complimenti|bella notizia|contenta/i.test(t),
  };
  return !!R[k];
}
(async () => {
  const out = { tag: TAG, sn: [], qu: [], conv: [] };
  const browser = await chromium.launch();
  const nuova = async () => { const ctx = await browser.newContext({ viewport: { width: 1300, height: 900 } }); const pg = await ctx.newPage(); await pg.goto('file://' + F, { timeout: 300000 }); await ready(pg); return { ctx, pg }; };
  // domande: una pagina, conversazione unica (come farebbe una persona)
  let { ctx, pg } = await nuova();
  for (const [i, [q, a]] of D.SN.entries()) {
    const t = await ask(pg, q);
    const dir = /^(sì|si|no)(?![\p{L}])/iu.test(t) ? (/^no(?![\p{L}])/iu.test(t) ? 'n' : 's') : (/^probabilmente sì/i.test(t) ? 's' : /^probabilmente no/i.test(t) ? 'n' : null);
    out.sn.push({ q, a, t, diretta: dir !== null, giusta: dir === a, parte: i % 2 ? 'ver' : 'dev' });
  }
  for (const [i, [q, acc]] of D.QU.entries()) {
    const t = await ask(pg, q);
    const first = t.split(/(?<=[.!?])\s/)[0].toLowerCase();
    out.qu.push({ q, t, giusta: acc.some(w => first.includes(w)), nomat: /non ho materiale/i.test(t), parte: i % 2 ? 'ver' : 'dev' });
  }
  await ctx.close();
  for (const copione of D.CONV) {
    ({ ctx, pg } = await nuova());
    for (const [msg, tag] of copione) { const t = await ask(pg, msg); out.conv.push({ msg, tag, t, ok: giudicaConv(tag, t) }); }
    await ctx.close();
  }
  await browser.close();
  const pct = (L, f) => L.length ? +(100 * L.filter(f).length / L.length).toFixed(1) : 0;
  const R = {
    sn_dirette: pct(out.sn, x => x.diretta), sn_giuste: pct(out.sn, x => x.giusta), sn_giuste_ver: pct(out.sn.filter(x => x.parte === 'ver'), x => x.giusta),
    qu_giuste: pct(out.qu, x => x.giusta), qu_nessun_materiale: pct(out.qu, x => x.nomat), conv_ok: pct(out.conv, x => x.ok),
  };
  console.log(TAG, JSON.stringify(R));
  fs.writeFileSync('/home/user/joi65/prove/misura64_' + TAG + '.json', JSON.stringify({ R, out }, null, 1));
})();
