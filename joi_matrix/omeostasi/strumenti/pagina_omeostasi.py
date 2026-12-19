#!/usr/bin/env python3
# Joi 6.5.3 — una pagina sola, autonoma, con il corpo + il se' + CTCS-HRRL. GPL-3.0.
#
# Serve a due cose: provare l'anello in un vero browser (e' quello che fa prove/pagina.js con
# Chromium), e tenere pronti i blocchi da innestare nella pagina grande di Joi, che usa la stessa
# convenzione di assemble65.py: <script type="application/octet-stream" id="..." data-gz="1">
# con dentro il base64.
#
# Uso: python3 pagina_omeostasi.py <cartella del corpo> <uscita.html>
import sys, os, gzip, base64, json

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)

def leggi(p, binario=False):
    return open(p, 'rb').read() if binario else open(p, encoding='utf-8').read()

def blocco(id_, dati, gz=True):
    if isinstance(dati, str):
        dati = dati.encode('utf-8')
    if gz:
        dati = gzip.compress(dati, 9, mtime=0)
    b = base64.b64encode(dati).decode('ascii')
    print(f'  {id_}: {len(b)/1e6:.2f} MB di base64')
    return ('<script type="application/octet-stream" id="' + id_ + '"' +
            (' data-gz="1"' if gz else '') + '>' + b + '</script>\n')

def main():
    if len(sys.argv) < 3:
        print('uso: pagina_omeostasi.py <cartella del corpo> <uscita.html>'); return 1
    corpo, uscita = sys.argv[1], sys.argv[2]
    costr = os.path.join(corpo, 'costruzione')
    modulo = os.path.join(costr, 'joicorpo_pagina.js')
    if not os.path.exists(modulo):
        print('manca ' + modulo + ': ricostruisci con strumenti/costruisci_corpo.sh'); return 1

    # le risorse: lo stesso archivio di impacchetta_risorse.py, ma come blocco invece che come JS
    sys.path.insert(0, QUI)
    import importlib.util
    spec = importlib.util.spec_from_file_location('imp', os.path.join(QUI, 'impacchetta_risorse.py'))
    # impacchetta_risorse.py e' uno script: ne riusiamo solo la funzione, rifacendo qui l'archivio
    def raccogli(radice, prefisso, salta=()):
        return [(prefisso + '/' + n, leggi(os.path.join(radice, n), True))
                for n in sorted(os.listdir(radice))
                if not os.path.isdir(os.path.join(radice, n)) and n not in salta]
    file = (raccogli(os.path.join(corpo, '556.fmutmp/resources'), '/risorse')
            + raccogli(os.path.join(corpo, 'io'), '/io', salta=('default_conversion.xlsx',)))
    testa = json.dumps([{'n': n, 'l': len(b)} for n, b in file], separators=(',', ':')).encode()
    archivio = len(testa).to_bytes(4, 'little') + testa + b''.join(b for _, b in file)

    print('blocchi…')
    js = '\n'.join(leggi(os.path.join(RADICE, 'js', f))
                   for f in ('corpo.js', 'azioni.js', 'ctcs_hrrl.js', 'se_omeostatico.js'))
    blocchi = (blocco('j653_corpo_js', leggi(modulo, True))
               + blocco('j653_js', js)
               + blocco('j653_worker_js', leggi(os.path.join(RADICE, 'js', 'worker_omeostasi.js')))
               + blocco('j653_risorse', archivio, gz=True)
               + blocco('j653_mappa', leggi(os.path.join(corpo, 'corpo_variabili.json'))))

    pagina = PAGINA.replace('<!--BLOCCHI-->', blocchi)
    open(uscita, 'w', encoding='utf-8').write(pagina)
    print(f'scritto {uscita}: {os.path.getsize(uscita)/1e6:.1f} MB')
    return 0

PAGINA = r'''<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<title>Joi 6.5.3 — l'omeostasi: Physiomodel, il sé e CTCS-HRRL in una pagina sola</title>
<!--
  GPL-3.0. Physiomodel 1.0.0 (Physiomodel License 1.0, = GPL-3.0 per chi non è partner
  commerciale dell'autore) compilato in WebAssembly; Physiolibrary 2.3.2 BSD 3-Clause;
  CTCS-HRRL riscritto dall'articolo IEEE TNNLS (CC BY 4.0). Nessuna risorsa da reti esterne.
-->
<style>
 body{background:#11131a;color:#dfe3ee;font:14px/1.5 system-ui,sans-serif;margin:0;padding:18px}
 h1{font-size:19px;margin:0 0 4px} .nota{color:#8a93a8;font-size:12px;margin-bottom:14px}
 button{background:#232838;color:#dfe3ee;border:1px solid #39405a;border-radius:6px;padding:6px 14px;margin-right:8px;cursor:pointer}
 button:disabled{opacity:.4;cursor:default}
 table{border-collapse:collapse;margin-top:12px;font-variant-numeric:tabular-nums}
 th,td{padding:3px 10px;text-align:right;border-bottom:1px solid #222736} th{color:#8a93a8;font-weight:500}
 td:first-child,th:first-child{text-align:left}
 .riga{display:flex;gap:28px;flex-wrap:wrap;align-items:flex-start}
 #log{white-space:pre-wrap;font:12px/1.45 ui-monospace,monospace;color:#9fb0cc;max-height:340px;overflow:auto;
      background:#0c0e14;border:1px solid #222736;border-radius:6px;padding:10px;margin-top:12px}
 .grande{font-size:26px;font-variant-numeric:tabular-nums} .eti{color:#8a93a8;font-size:12px}
 .fuori{color:#ffb26b}
</style></head><body>
<h1>🫀 Joi 6.5.3 — l'omeostasi</h1>
<div class="nota">Physiomodel intero (tutti i sistemi d'organi, da HumMod) in WebAssembly, in un Web Worker,
a tempo reale: 1 s di pagina = 1 s di fisiologia. Il sé legge e prevede, CTCS-HRRL sceglie il comportamento.</div>
<div>
 <button id="bAvvia">avvia il corpo</button>
 <button id="bParti" disabled>parti (tempo reale)</button>
 <button id="bFerma" disabled>ferma</button>
 <button id="bSalta" disabled>+1 ora subito</button>
</div>
<div class="riga" style="margin-top:14px">
 <div><div class="eti">tempo fisiologico</div><div class="grande" id="vT">—</div></div>
 <div><div class="eti">comportamento</div><div class="grande" id="vAz">—</div></div>
 <div><div class="eti">pulsione</div><div class="grande" id="vSp">—</div></div>
 <div><div class="eti">J (costo da qui in poi)</div><div class="grande" id="vJ">—</div></div>
</div>
<div class="riga">
 <table id="tab"><thead><tr><th>variabile</th><th>valore</th><th>set point</th><th>scarto z</th><th>peso</th><th>errore del sé</th></tr></thead><tbody></tbody></table>
 <table id="tabAz"><thead><tr><th>comportamento</th><th>scelte</th></tr></thead><tbody></tbody></table>
</div>
<div id="log"></div>
<!--BLOCCHI-->
<script>
'use strict';
const el = (id) => document.getElementById(id);
function bin(id) { const n = el(id); return Uint8Array.from(atob(n.textContent.trim()), c => c.charCodeAt(0)); }
async function testo(id) {
  const b = bin(id);
  if (!el(id).dataset.gz) return new TextDecoder().decode(b);
  const f = new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new TextDecoder().decode(await new Response(f).arrayBuffer());
}
function riga(s) { const d = el('log'); d.textContent += s + '\n'; d.scrollTop = d.scrollHeight; }

let w = null, nomi = [], variabili = [], conti = [], ultimo = null;
window.joiStato = { pronto: false, errore: null, decisioni: 0, t: 0 };

el('bAvvia').onclick = async () => {
  el('bAvvia').disabled = true;
  riga('scompatto il modulo…');
  const parti = await Promise.all([testo('j653_corpo_js'), testo('j653_js'), testo('j653_worker_js')]);
  const url = URL.createObjectURL(new Blob([parti.join('\n')], { type: 'text/javascript' }));
  w = new Worker(url);
  w.onmessage = (e) => aggiorna(e.data);
  const mappa = JSON.parse(await testo('j653_mappa'));
  riga('avvio il corpo (riscaldamento di dieci minuti)…');
  w.postMessage({ tipo: 'avvia', mappa, risorseB64: el('j653_risorse').textContent.trim(),
                  passo: 1, decisione: 10, eps: 0.30 });
};
el('bParti').onclick = () => { w.postMessage({ tipo: 'parti' }); el('bParti').disabled = true; el('bFerma').disabled = false; };
el('bFerma').onclick = () => { w.postMessage({ tipo: 'ferma' }); el('bParti').disabled = false; el('bFerma').disabled = true; };
el('bSalta').onclick = () => { w.postMessage({ tipo: 'avanza', secondi: 3600 }); };

function aggiorna(m) {
  if (m.tipo === 'errore') { window.joiStato.errore = m.messaggio; riga('ERRORE: ' + m.messaggio); return; }
  if (m.tipo === 'pronto') {
    nomi = m.comportamenti; variabili = m.variabili; conti = nomi.map(() => 0);
    window.joiStato.pronto = true;
    riga('pronto. variabili: ' + variabili.join(', '));
    if (m.mancanti && m.mancanti.length) riga('non esposte dal corpo: ' + m.mancanti.join(', '));
    riga('regolazioni del sé: ' + m.regolazioni.join(', '));
    riga('comportamenti: ' + nomi.join(', '));
    el('tabAz').querySelector('tbody').innerHTML = nomi.map((n, i) => `<tr><td>${n}</td><td id="c${i}">0</td></tr>`).join('');
    el('bParti').disabled = false; el('bSalta').disabled = false;
  }
  if (m.tipo === 'decisione') {
    conti[m.indiceAzione]++; el('c' + m.indiceAzione).textContent = conti[m.indiceAzione];
    window.joiStato.decisioni++;
    ultimo = m;
  }
  window.joiStato.t = m.t;
  el('vT').textContent = (m.t / 60).toFixed(1) + ' min';
  el('vAz').textContent = m.azione || '—';
  el('vSp').textContent = m.spinta == null ? '—' : m.spinta.toFixed(3);
  el('vJ').textContent = m.J == null ? '—' : m.J.toFixed(2);
  if (m.z && ultimo) {
    el('tab').querySelector('tbody').innerHTML = variabili.map((n, i) => {
      const fuori = Math.abs(m.z[i]) > 1 ? ' class="fuori"' : '';
      return `<tr><td>${n}</td><td>${m.grezzi[i].toPrecision(6)}</td><td>${(ultimo.setPoint ? ultimo.setPoint[i] : 0).toPrecision(6)}</td>` +
             `<td${fuori}>${m.z[i].toFixed(3)}</td><td>${(ultimo.peso ? ultimo.peso[i] : 0).toFixed(2)}</td>` +
             `<td>${(ultimo.erroreSeMedio ? ultimo.erroreSeMedio[i] : 0).toFixed(4)}</td></tr>`;
    }).join('');
  }
  if (m.tipo === 'decisione' && window.joiStato.decisioni % 6 === 1)
    riga(`t=${(m.t / 60).toFixed(1)} min  ${m.scelta}${m.esplora ? ' (a caso)' : ''}  pulsione=${m.spinta.toFixed(3)}  J=${m.J.toFixed(2)}`);
  if (m.tipo === 'avanzato') riga(`avanzato a t=${(m.t / 60).toFixed(1)} min`);
}
</script></body></html>
'''

sys.exit(main())
