// ---- Joi 6.5: il corpo (MATRIX) dentro la pagina — GPL-3.0 ----
// Dati in blocchi <script type="application/octet-stream" id="j65_…"> (base64, gzip se data-gz="1"),
// letti solo quando servono. Tre schede: Aspetto (viso, pelle, occhi, capelli in WebGL2), Corpo in movimento
// (MuJoCo + maestro CMC + riflessi in WebAssembly, in un Web Worker), Biologia (dal genotipo al colore, validazioni),
// più il modello fisico completo da scaricare.
const Joi65 = (function () {
  const el = id => { const e = document.getElementById(id); if (!e) throw new Error('blocco ' + id + ' assente'); return e; };
  const cache = {};
  async function grezzo(id) {
    const e = el(id);
    const r = await fetch('data:application/octet-stream;base64,' + e.textContent.trim());
    return r.arrayBuffer();
  }
  async function bin(id) {
    const e = el(id);
    const buf = await grezzo(id);
    if (e.dataset.gz !== '1') return buf;
    const s = new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(s).arrayBuffer();
  }
  async function json(id) {
    if (cache[id]) return cache[id];
    const e = el(id);
    if (e.type === 'application/json') return (cache[id] = JSON.parse(e.textContent));
    return (cache[id] = JSON.parse(new TextDecoder().decode(await bin(id))));
  }
  function url(id) { const e = el(id); return 'data:' + (e.dataset.mime || 'image/png') + ';base64,' + e.textContent.trim(); }
  let wURL = null, oURL = null; const testoB = id => new TextDecoder().decode(Uint8Array.from(atob(el(id).textContent.trim()), c => c.charCodeAt(0)));
  // Joi 6.9.7: due versioni dello stesso motore. Quella veloce usa le istruzioni «relaxed SIMD» (Chrome 114, Firefox 145 e altri): dove mancano si usa l'altra
  const rilassate = () => { try { return WebAssembly.validate(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0, 10, 15, 1, 13, 0, 65, 1, 253, 15, 65, 2, 253, 15, 253, 128, 2, 11])); } catch (_) { return false; } };
  function workerURL() {
    if (wURL) return wURL; const v = rilassate() && document.getElementById('j697_motore_veloce_js'); Joi65.motore = v ? 'veloce' : 'semplice';
    wURL = URL.createObjectURL(new Blob([testoB(v ? 'j697_motore_veloce_js' : 'j65_motore_js'), '\n', el('j65_worker_js').textContent], { type: 'text/javascript' }));
    return wURL;
  }
  function occhiURL() { return oURL || (oURL = URL.createObjectURL(new Blob([testoB('j697_occhi_js'), '\n', el('j697_operaio_occhi').textContent], { type: 'text/javascript' }))); }
  async function scarica(id, nome) {
    const e = el(id);
    const b = new Blob([await grezzo(id)], { type: e.dataset.gz === '1' ? 'application/gzip' : 'application/octet-stream' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = nome; document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  }
  return { bin, json, url, workerURL, occhiURL, scarica, ultimo: null, corpoEsito: null };
})();
window.Joi65 = Joi65;

const J65_INFO = { altezza_m: 1.6923, massa_kg: 59.12, muscoli: 416, articolazioni: 123, segmenti: 103 };
let j65Scheda = null, j65UltimoMovimento = null, j65UltimoEsito = null;

function j65Apri(scheda) {
  document.getElementById('j65Pannello').classList.add('aperto');
  j65Mostra(scheda || j65Scheda || 'aspetto');
}
function j65Chiudi() { document.getElementById('j65Pannello').classList.remove('aperto'); }
function j65Mostra(s) {
  j65Scheda = s;
  document.querySelectorAll('#j65Schede button').forEach(b => b.classList.toggle('sel', b.dataset.s === s));
  document.querySelectorAll('.j65Vista').forEach(v => { v.style.display = v.dataset.s === s ? '' : 'none'; });
  const v = document.querySelector('.j65Vista[data-s="' + s + '"]');
  if ((s === 'aspetto' || s === 'corpo') && !v.querySelector('iframe')) {
    const f = document.createElement('iframe');
    f.title = s === 'aspetto' ? 'Aspetto di Joi' : 'Corpo di Joi';
    f.srcdoc = document.getElementById(s === 'aspetto' ? 'j65_aspetto_html' : 'j65_corpo_html').textContent;
    v.appendChild(f);
  }
  if (s === 'biologia' && !v.dataset.pronta) { v.dataset.pronta = '1'; j65Biologia(v); }
}
// comando dal dialogo: apre la scheda del corpo e avvia il movimento quando il sistema motorio è pronto
function j65Movimento(nome, spinta) {
  j65Apri('corpo');
  const f = document.querySelector('.j65Vista[data-s="corpo"] iframe');
  const prova = (n) => {
    const c = f && f.contentWindow && f.contentWindow.joiCorpo;
    if (c) { spinta ? c.spinta(spinta) : c.avvia(nome); return; }
    if (n < 600) setTimeout(() => prova(n + 1), 100);
  };
  j65UltimoMovimento = nome + (spinta ? ' (spinta ' + spinta + ')' : '');
  prova(0);
}
Joi65.corpoEsito = (nome, e) => {
  j65UltimoEsito = { nome, ...e };
  const NOMI = { squat: 'lo squat', inchino: "l'inchino", braccia_avanti: 'le braccia avanti', braccia_laterali: 'le braccia di lato',
    curl: 'le braccia piegate', saluto: 'il saluto', dondolo: 'il dondolo', torsione: 'la torsione', fermo: 'stare in piedi' };
  const n = nome.split('+').map(x => NOMI[x] || x).join(' e ');
  if (typeof addMsg === 'function') addMsg('sys', 'Corpo: ' + n + (e.caduta ? ' — sono caduta a ' + e.durata.toFixed(1).replace('.', ',') + ' s.' : ' — fatto, sono rimasta in piedi')
    + ' (errore di inseguimento ' + e.errore_rms_gradi.toFixed(1).replace('.', ',') + '°, ' + e.tempo_reale.toFixed(2).replace('.', ',') + '× il tempo reale).');
  if (typeof renderDiag === 'function') try { renderDiag(null); } catch (_) {}
};
function corpoLine() {
  const e = j65UltimoEsito;
  return (j65UltimoMovimento ? 'ultimo comando: ' + j65UltimoMovimento : 'nessun movimento ancora')
    + (e ? ' · esito: ' + (e.caduta ? 'caduta' : 'in piedi') + ', errore ' + e.errore_rms_gradi.toFixed(2) + '°, ' + e.tempo_reale.toFixed(2) + '× tempo reale' : '')
    + ' · corpo: ' + J65_INFO.altezza_m.toFixed(2) + ' m, ' + J65_INFO.massa_kg.toFixed(1) + ' kg, ' + J65_INFO.muscoli + ' muscoli';
}

// ---- il corpo a parole (italiano): movimenti e domande sul corpo ----
const J65_MOV = [
  [/\b(squat|accovacciati|piegati sulle gambe|piega le gambe)\b/i, 'squat', 'Va bene, faccio uno squat.'],
  [/\b(inchinati|fai un inchino|fammi un inchino|un inchino)\b/i, 'inchino', 'Va bene, faccio un inchino.'],
  [/\b(alza|stendi|porta|allunga|metti) le braccia (in )?avanti\b|\bbraccia avanti\b/i, 'braccia_avanti', 'Ecco, porto le braccia avanti.'],
  [/\b(apri|allarga|alza|stendi) le braccia( di lato| lateralmente| ai lati)?\b|\bbraccia (di lato|laterali)\b/i, 'braccia_laterali', 'Ecco, apro le braccia di lato.'],
  [/\bpiega (le braccia|i gomiti)\b|\b(fai un )?curl\b/i, 'curl', 'Ecco, piego le braccia.'],
  [/\b(salutami|saluta) con la mano\b|\bfai ciao con la mano\b|\bagita la mano\b/i, 'saluto', 'Ciao! Ti saluto con la mano.'],
  [/\b(dondola|dondolati|ondeggia)\b/i, 'dondolo', 'Va bene, dondolo un po\'.'],
  [/\b(ruota|gira|girati con) il busto\b|\btorsione del busto\b|\bfai una torsione\b/i, 'torsione', 'Va bene, ruoto il busto.'],
  [/\bstai (in piedi|ferma)\b|\brimani in piedi\b/i, 'fermo', 'Sto in piedi, ferma.'],
];
const J65_SPINTA = /\b(ti (do una )?spin(go|ta)|spingerti|una spinta)\b/i;
const J65_AZIONE = /\b(fai|fammi|mostrami|puoi|potresti|riesci a|prova a|vorrei che|dai|su|adesso|ora)\b|^\s*\w+(ati|iti|ati|ola|ina|ega|alza|apri|piega|ruota|gira|stai|rimani)\b/i;
function joiCorpo65(text) {
  const t = String(text || '').trim();
  if (!t) return null;
  const tl = t.toLowerCase();
  // domande sul corpo di Joi
  if (/\bquanto sei alta\b|\bquanto misuri\b|\bla tua altezza\b/.test(tl))
    return { atto: 'corpo', testo: 'Sono alta 1,69 metri (1,692 nel modello del corpo), con le proporzioni misurate di una donna adulta.' };
  if (/\bquanto pesi\b|\bil tuo peso\b/.test(tl))
    return { atto: 'corpo', testo: 'Il mio corpo simulato pesa 59,1 kg: l\'indice di massa corporea è 20,6.' };
  if (/\bquanti muscoli (hai|ha il tuo corpo)\b/.test(tl))
    return { atto: 'corpo', testo: 'Il mio corpo ha 416 muscoli e 123 articolazioni. Ogni 10 ms un controllore (il maestro CMC) sceglie quanto attivare ciascun muscolo, e i riflessi spinali correggono nel frattempo.' };
  if (/\b(di che colore|come) (sono|hai) (gli |i )?(tuoi )?occhi\b|\bche occhi hai\b/.test(tl))
    return { atto: 'corpo', testo: 'Ho gli occhi marrone scuro, grandi. Il colore viene dal mio genotipo (HERC2 rs12913832 A/A): molta melanina nello stroma dell\'iride.' };
  if (/\b(di che colore|come) (sono|hai) (i )?(tuoi )?capelli\b|\bche capelli hai\b/.test(tl))
    return { atto: 'corpo', testo: 'Ho i capelli castani, ondulati, a caschetto pari con la frangia.' };
  if (/\b(hai un corpo|com'è il tuo corpo|come sei fatta|che aspetto hai|fatti vedere|mostrami il tuo (corpo|viso|aspetto))\b/.test(tl)) {
    j65Apri(/viso|aspetto/.test(tl) ? 'aspetto' : 'corpo');
    return { atto: 'corpo', testo: 'Sì: ho un corpo simulato, alto 1,69 m, con 416 muscoli, e un viso con pelle, occhi e capelli calcolati dalla fisica della luce. Te li mostro nel pannello «Corpo».' };
  }
  // movimenti: serve un verbo o una richiesta (non basta nominare il movimento in una domanda sul mondo)
  if (/\?\s*$/.test(t) && !/\b(puoi|potresti|riesci a|sai)\b/i.test(t)) return null;
  if (J65_SPINTA.test(t)) {
    const lato = /davanti/.test(tl) ? 'da davanti' : /sinistra/.test(tl) ? 'da sinistra' : /destra/.test(tl) ? 'da destra' : 'da dietro';
    j65Movimento('fermo', lato);
    return { atto: 'corpo', testo: 'Pronta: spingimi pure (' + lato + '). Provo a restare in piedi.' };
  }
  for (const [re, nome, frase] of J65_MOV) {
    if (re.test(t) && (J65_AZIONE.test(t) || t.split(/\s+/).length <= 4)) {
      j65Movimento(nome);
      return { atto: 'corpo', testo: frase };
    }
  }
  return null;
}

// ---- scheda Biologia ----
function j65Biologia(v) {
  v.innerHTML = '<p class="j65nota">caricamento…</p>';
  Joi65.json('j65_bio').then(B => {
    const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
    const num = (x, d = 2) => typeof x === 'number' ? x.toFixed(d).replace('.', ',') : Array.isArray(x) ? x.map(y => num(y, d)).join(' / ') : (x && typeof x === 'object') ? Object.entries(x).map(([k, y]) => k + ': ' + num(y, d)).join(', ') : esc(x);
    const tondo = c => `<span class="j65tondo" style="background:rgb(${c.join(',')})"></span>`;
    const O = B.ottica;
    let h = '<h3>Dal genotipo al colore</h3><p class="j65nota">I pigmenti nascono dal genotipo; la luce nella pelle e nell\'iride è calcolata con un Monte Carlo spettrale (31 lunghezze d\'onda, 400–700 nm). I colori qui sotto sono le riflettanze calcolate, viste sotto luce D65.</p>';
    h += '<table class="j65t"><tr><th>gene</th><th>genotipo</th></tr>' + Object.entries(O.genotipo).map(([g, x]) => `<tr><td>${esc(g)}</td><td>${esc(x)}</td></tr>`).join('') + '</table>';
    h += '<table class="j65t"><tr><th>zona</th><th></th><th>CIELAB</th><th>ITA°</th></tr>' + Object.entries(O.pelle).map(([z, x]) =>
      `<tr><td>pelle: ${esc(z)}</td><td>${tondo(x.srgb8)}</td><td>${num(x.Lab, 1)}</td><td>${num(x.ITA, 1)}</td></tr>`).join('');
    h += Object.entries(O.stati_viso).map(([z, x]) => `<tr><td>viso: ${esc(z)}</td><td>${tondo(x.srgb8)}</td><td>${num(x.Lab, 1)}</td><td>${num(x.ITA, 1)}</td></tr>`).join('');
    for (const [k, nome] of [['iride', 'iride (HERC2 A/A, Joi)'], ['iride_AG', 'iride se HERC2 A/G'], ['iride_GG', 'iride se HERC2 G/G'], ['sclera', 'sclera']])
      if (O[k]) h += `<tr><td>${nome}</td><td>${tondo(O[k].srgb8)}</td><td>${num(O[k].Lab, 1)}</td><td></td></tr>`;
    h += '</table>';
    // spettri di riflettanza
    const L = O.lunghezze_onda_nm, S = [['viso', O.pelle.viso.Rd, '#c98f74'], ['labbra', O.pelle.labbra && O.pelle.labbra.Rd, '#b0525a'], ['iride', O.iride.Rd, '#5b3a22'], ['sclera', O.sclera.Rd, '#9aa3ad']].filter(s => s[1]);
    const W = 520, H = 200, x = l => 40 + (l - 400) / 300 * (W - 60), y = r => H - 25 - r * (H - 40) / 0.8;
    h += `<h3>Riflettanza calcolata</h3><svg class="j65svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="spettri di riflettanza">`
      + [0, 0.2, 0.4, 0.6, 0.8].map(r => `<line x1="40" x2="${W - 20}" y1="${y(r)}" y2="${y(r)}" class="g"/><text x="34" y="${y(r) + 4}" text-anchor="end">${num(r, 1)}</text>`).join('')
      + [400, 500, 600, 700].map(l => `<text x="${x(l)}" y="${H - 8}" text-anchor="middle">${l} nm</text>`).join('')
      + S.map(([n, R, c]) => `<polyline fill="none" stroke="${c}" stroke-width="2" points="${R.map((r, i) => x(L[i]).toFixed(1) + ',' + y(r).toFixed(1)).join(' ')}"/><text x="${x(700) + 3}" y="${y(R[R.length - 1]) + 4}" fill="${c}">${n}</text>`).join('')
      + '</svg>';
    // validazioni
    const tabV = (titolo, V) => {
      const ok = V.filter(r => r.superata).length;
      return `<h3>${titolo}: ${ok}/${V.length} superate</h3><table class="j65t"><tr><th>prova</th><th>valore</th><th>atteso</th><th>fonte</th><th></th></tr>`
        + V.map(r => `<tr><td>${esc(r.prova)}${r.tipo ? ' <span class="j65tipo">' + esc(r.tipo) + '</span>' : ''}${r.nota ? '<div class="j65nota">' + esc(r.nota) + '</div>' : ''}</td><td>${num(r.valore, 3)}</td><td>${num(r.atteso, 3)}</td><td>${esc(r.fonte || '')}</td><td>${r.superata ? '✓' : '✗'}</td></tr>`).join('') + '</table>';
    };
    h += '<p class="j65nota">«verifica» = controllo di un calcolo contro un risultato noto o una grandezza usata per tarare; «validazione» = confronto indipendente, con dati che non sono serviti a costruire il modello. Le prove non superate restano scritte qui.</p>';
    h += tabV('Ottica della pelle e dell\'iride', B.validazione_ottica) + tabV('Occhio funzionale', B.validazione_occhio) + tabV('Pelle funzionale', B.validazione_pelle);
    h += '<h3>Molecole della melanogenesi</h3><table class="j65t"><tr><th>molecola</th><th>formula</th><th>massa (Da)</th><th>ruolo</th></tr>'
      + B.molecole.map(m => `<tr><td>${esc(m.nome)}</td><td>${esc(m.formula)}</td><td>${num(m.massa, 2)}</td><td>${esc(m.ruolo)}</td></tr>`).join('') + '</table>';
    const P = B.proporzioni_viso;
    h += '<h3>Proporzioni del viso (misurate sulla mesh)</h3><table class="j65t"><tr><th>rapporto</th><th>misura</th><th>riferimento</th><th>scarto</th></tr>'
      + Object.entries(P.rapporti).map(([k, r]) => `<tr><td>${esc(k)}</td><td>${num(r.misura, 3)}</td><td>${num(r.riferimento, 3)}</td><td>${num(r['scarto_%'], 1)}%</td></tr>`).join('') + '</table>'
      + `<p class="j65nota">${esc(P.riferimenti || '')}</p>`;
    const C = B.confronto_pagina;
    h += `<h3>Scheda Aspetto contro Cycles (stessa scena)</h3><p class="j65nota">ΔE2000 sulla pelle: media ${num(C.dE2000_pelle.media, 2)}, mediana ${num(C.dE2000_pelle.mediana, 2)}, 95° percentile ${num(C.dE2000_pelle.p95, 2)}. CIELAB medio: Cycles ${num(C.Lab_medio_pelle.cycles, 1)}, pagina ${num(C.Lab_medio_pelle.pagina, 1)}. SSIM della luminanza: pelle ${num(C.ssim_luminanza.pelle, 3)}, immagine ${num(C.ssim_luminanza.immagine, 3)}. La pagina resta più scura del 6–10% in modo uniforme; la causa non è dimostrata.</p>`;
    v.innerHTML = h;
  }).catch(e => { v.innerHTML = '<p class="j65nota">dati non leggibili: ' + e.message + '</p>'; });
}

// ---- interfaccia ----
(function j65Interfaccia() {
  const hb = document.querySelector('header .headbtns');
  if (hb) {
    const b = document.createElement('button'); b.id = 'btnCorpo'; b.title = 'Il corpo di Joi'; b.textContent = '🧍 Corpo';
    b.addEventListener('click', () => j65Apri()); hb.appendChild(b);
  }
  const p = document.createElement('div'); p.id = 'j65Pannello';
  p.innerHTML = `<div id="j65Testa"><div id="j65Schede">
      <button data-s="aspetto">Aspetto</button><button data-s="corpo">Corpo in movimento</button>
      <button data-s="biologia">Biologia</button><button data-s="modello">Modello fisico</button></div>
      <button id="j65Chiudi" aria-label="Chiudi">✕</button></div>
    <div class="j65Vista" data-s="aspetto"></div>
    <div class="j65Vista" data-s="corpo"></div>
    <div class="j65Vista j65Testo" data-s="biologia"></div>
    <div class="j65Vista j65Testo" data-s="modello">
      <h3>Il modello fisico completo di Joi</h3>
      <p>Il corpo di Joi in MuJoCo 3.17, così com'è adesso: 103 segmenti, 123 articolazioni, 416 muscoli (MyoSuite MyoBody, tendini ricalibrati),
         altezza 1,692 m, massa 59,12 kg, pelle e capelli come «skin» legate alle ossa.
         La scheda «Corpo in movimento» simula proprio questo modello: carica il corpo compilato completo (joi_cmc.mjb, 134 MB,
         con mesh, texture e skin) nel WebAssembly. Il sorgente (XML, mesh, texture) è qui per il lavoro futuro.</p>
      <p><button data-f="j65_modello_corpo" data-n="joi_corpo_mujoco.tar.gz">Scarica il corpo MuJoCo (XML, mesh, texture, giunti)</button></p>
      <p><button data-f="j65_modello_cmc" data-n="joi_cmc.mjb.gz">Scarica il corpo compilato del test cieco (joi_cmc.mjb)</button></p>
      <p class="j65nota">Il primo si apre con MuJoCo (python -m mujoco.viewer --mjcf joi_corpo.xml dopo averlo estratto); il secondo è il
         modello binario con gli attuatori del maestro CMC (residui e riserve quasi nulli), esattamente quello del test cieco.</p>
    </div>`;
  document.body.appendChild(p);
  p.querySelectorAll('#j65Schede button').forEach(b => b.addEventListener('click', () => j65Mostra(b.dataset.s)));
  p.querySelector('#j65Chiudi').addEventListener('click', j65Chiudi);
  p.querySelectorAll('button[data-f]').forEach(b => b.addEventListener('click', () => Joi65.scarica(b.dataset.f, b.dataset.n)));
})();

// ---------------------------------------------------------------- Joi 6.5: memoria associativa HRR (memoria65.js + joi_hrr in WebAssembly)
// I dati di Joi su di se' entrano nella memoria alla nascita; i fatti dell'utente e ogni turno entrano a ogni messaggio.
const J65_FATTI_JOI = [['altezza', '1,69 m'], ['massa', '59 kg'], ['muscoli', '416'], ['articolazioni', '123'], ['segmenti del corpo', '103'],
  ['occhi', 'marrone scuro'], ['capelli', 'castani, ondulati, a caschetto con la frangia'], ['corpo simulato con', 'MuJoCo 3.17, il maestro CMC e i riflessi spinali']];
let joiMemoria65 = null, j65MemoriaErrore = null, j65MemoriaSalvata = null;
// non blocca l'avvio: il blocco del modulo sta in fondo al documento, si aspetta che sia letto. Fino ad allora il salvataggio
// della pagina conserva lo stato salvato in precedenza (j65MemoriaSalvata) invece di perderlo.
async function joiMemoria65Avvio(salvato) {
  j65MemoriaSalvata = salvato || null;
  try {
    if (!document.getElementById('j65_hrr_js'))
      await new Promise(r => document.readyState !== 'loading' ? r() : document.addEventListener('DOMContentLoaded', r, { once: true }));
    const fabbrica = new Function(j65Testo('j65_hrr_js') + '\nreturn JoiHRRWasm;')();
    const W = await fabbrica();
    const m = new Memoria65.Memoria(W);
    let ok = false;
    if (salvato) { try { ok = m.ripristina(salvato); } catch (e) { console.warn('memoria HRR: salvataggio non leggibile', e); ok = false; } }
    if (ok) joiMemoria65 = m;
    else { const m2 = new Memoria65.Memoria(W); m2.nascita(J65_FATTI_JOI); joiMemoria65 = m2; }
    j65MemoriaSalvata = null;
    if (typeof renderDiag === 'function') renderDiag(null);
  } catch (e) { j65MemoriaErrore = e; joiMemoria65 = null; console.warn('memoria HRR non disponibile', e); }
}
function j65RicordoBrain(text) {
  if (!joiMemoria65) return null;
  try { return joiMemoria65.ricordoPerBrain(text, brain.d); } catch (e) { console.warn('memoria HRR', e); return null; }
}
function joiMemoria65Risposta(text) {
  if (!joiMemoria65) return null;
  try { return joiMemoria65.rispondi(text); } catch (e) { console.warn('memoria HRR', e); return null; }
}
function j65MemoriaDopoTurno(text, fatti, stato) {
  if (!joiMemoria65) return;
  try { joiMemoria65.dopoTurno(text, fatti, typeof dialogo64 !== 'undefined' ? dialogo64 : null, stato); } catch (e) { console.warn('memoria HRR', e); }
}
function memoriaLine() {
  if (!joiMemoria65) return j65MemoriaErrore ? 'non disponibile (' + (j65MemoriaErrore.message || j65MemoriaErrore) + ')' : 'si avvia…';
  const s = joiMemoria65.statistiche(), r = joiMemoria65.ultimoRicordo;
  return s.tracce + ' tracce × 1024 neuroni (' + s.chiuse + ' chiuse) · ' + s.fatti + ' osservazioni, ' + s.episodi + ' turni, ' + s.relazioni + ' fatti'
    + ' · rumore di lettura della traccia attiva ' + Math.sqrt(s.rumoreAttiva).toFixed(3) + ' (si chiude a ' + Math.sqrt(joiMemoria65.cfg.rumoreChiusura).toFixed(2) + ')'
    + ' · r = ' + s.r + ' · ultima scrittura ' + s.ultimaScrittura.fatti + ' fatti in ' + s.ultimaScrittura.ms.toFixed(1) + ' ms'
    + (r ? ' · il messaggio ha richiamato i turni ' + r.turni.join(', ') + ' (familiarità ' + r.familiarita.toFixed(2) + ')' : '');
}
