/* Joi 6.9.7 — gli occhi in un Web Worker (dopo joiocchi697.js, nello stesso Blob). GPL-3.0.
 * Riceve le 8 immagini della stanza (2 occhi × 4 campi) e la posa della testa; restituisce dove guardano gli occhi, che cosa hanno visto e lo stato della corteccia visiva. */
'use strict';
let M = null, O = 0, N = 128, L = 4, imm = 0, pD = 0, pV = 0, forte = null, tempo = 0, lavoro = 0, fotogrammi = 0;
const d64 = (p, n) => Array.from(M.HEAPF64.subarray(p >> 3, (p >> 3) + n));
function prepara() { return d64(M._oc_prepara(O), 28); }
onmessage = async ev => {
  const m = ev.data;
  try {
    if (m.cmd === 'carica') {
      M = await JoiOcchi697({ wasmBinary: m.wasm }); O = M._oc_crea(m.seme || 1); imm = M._oc_immagini(O); pD = M._malloc(8 * 32); pV = M._malloc(8 * 10 * 32);
      if (m.pesi) { const w = new Float32Array(m.pesi), p = M._malloc(w.byteLength); M.HEAPF32.set(w, p >> 2); M._oc_pesi(O, p, w.length); M._free(p); }
      if (m.testa) testa(m.testa); postMessage({ tipo: 'pronto', campi: d64(M._oc_campi(), L), prepara: prepara() });
    } else if (m.cmd === 'passo') {
      const t0 = performance.now(); if (m.im) { const A = m.im, W = N * L; imm = M._oc_immagini(O); for (let e = 0; e < 2; e++) for (let l = 0; l < L; l++) for (let y = 0; y < N; y++) { const s = 4 * ((e * N + y) * W + l * N); M.HEAPF32.set(A.subarray(s, s + 4 * N), (imm >> 2) + 4 * ((e * L + l) * N * N + y * N)); } }
      if (m.corpo) M._oc_corpo(O, m.corpo.sonno, m.corpo.attivazione, m.corpo.noradrenalina, m.corpo.cammina ? 1 : 0);
      M._oc_passo(O, m.dt, m.im ? 1 : 0); tempo += m.dt; if (m.testa) testa(m.testa);
      const n = M._oc_oggetti(O, pV), v = d64(pV, 10 * n), cose = []; for (let i = 0; i < n; i++) cose.push(v.slice(10 * i, 10 * i + 10));
      const r = { tipo: 'visto', prepara: prepara(), stato: d64(M._oc_stato(O), 36), cose, t: tempo, ms: 0 }; if (m.corteccia) { const p = M._oc_corteccia(O) >> 2; r.corteccia = M.HEAPF32.slice(p, p + 16 * 24 * 11); }
      if (m.ritaglio) { const p = M._oc_ritaglio(O, 0) >> 2; r.ritaglio = M.HEAPF32.slice(p, p + 3462); }
      const im = m.im; r.ms = performance.now() - t0; lavoro += r.ms; fotogrammi++; r.medio = lavoro / fotogrammi; r.resa = im; postMessage(r, im ? [im.buffer] : []);
    } else if (m.cmd === 'ritaglia') {      // per l'addestramento: ciò che la rete vedrebbe con questa distanza
      const A = m.im, W = N * L; imm = M._oc_immagini(O); for (let l = 0; l < L; l++) for (let y = 0; y < N; y++) { const s = 4 * ((N + y) * W + l * N); M.HEAPF32.set(A.subarray(s, s + 4 * N), (imm >> 2) + 4 * ((L + l) * N * N + y * N)); }
      M._oc_ritaglia(O, m.D, m.altezza, m.dz); const p = M._oc_ritaglio(O, 0) >> 2; postMessage({ tipo: 'prova', v: M.HEAPF32.slice(p, p + 3462), resa: A }, [A.buffer]);
    } else if (m.cmd === 'guarda') { M.HEAPF64.set(m.punto, pD >> 3); M._oc_guarda(O, pD, m.forza, m.secondi);
    } else if (m.cmd === 'ferma') { M._oc_ferma(O, m.si ? 1 : 0);
    } else if (m.cmd === 'dimentica') { M._oc_dimentica(O);
    } else if (m.cmd === 'prova') { const s = pV; let v; if (m.che === 'pupilla') v = M._oc_prova_pupilla(...m.a); else if (m.che === 'risposta') v = M._oc_prova_risposta(O, ...m.a); else { M._oc_prova_buio(...m.a, s); v = d64(s, 2); } postMessage({ tipo: 'prova', v }); }
  } catch (e) { postMessage({ tipo: 'errore', messaggio: String(e && e.stack || e) }); }
};
function testa(q) { M.HEAPF64.set([...q.R, ...q.p], pD >> 3); M._oc_testa(O, pD, pD + 72); }
