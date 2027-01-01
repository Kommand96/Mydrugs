"""Joi 6.5 — il sé come modello di predizione, analizzato e valutato con gnomon-forecast.

È l'adattatore di riferimento: fino al commit 70b8412 girava dentro la pagina con Pyodide (CPython 3.13 in WebAssembly);
ora la pagina usa gnomon65.js, la stessa cosa riscritta in JavaScript, e questo file serve alla prova di parità
(prove/parita_gnomon65.js), che lo esegue con il gnomon vero nel Python di sistema e confronta ogni numero.
Licenze: questo file GPL-3.0; gnomon-forecast 1.4.0 Apache-2.0 (TensorLink-AI); CPython PSF; SQLite di pubblico dominio.

A ogni risposta Joi fa una previsione su ciò che la sua risposta provocherà al turno dopo: un punto per ogni serie (esito,
eco, coinvolgimento, sorpresa). La previsione la calcola il «sé» di Joi, cioè una lettura lineare dello stato del suo
Brain, nella pagina (previsione65.js). Questo modulo:
  1. registra la previsione di Joi come esecuzione del fornitore «joi_se» nel registro di gnomon (TemporalLedger, SQLite
     a sola aggiunta) e, sulla stessa richiesta, quelle di due riferimenti di gnomon (ultimo valore, media storica);
  2. quando arriva il messaggio dopo, aggiunge il valore reale (append_actual), valuta ogni esecuzione (evaluate: errore
     assoluto) e confronta le tre esecuzioni sulla stessa origine (compare);
  3. restituisce alla pagina il risultato: errori, abilità di Joi rispetto al riferimento migliore, totali.
Il tempo del registro è un orologio logico: la previsione n vale per l'istante T0 + n secondi (fuso UTC), così ogni
valore reale cade esattamente sull'istante previsto.
"""
import json
import math
import os
from datetime import datetime, timedelta, timezone

from gnomon import ForecastRequest, ForecastResult, InferenceEngine, TemporalLedger
from gnomon.models import predict as gnomon_riferimento

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
RIFERIMENTI = ('last_value', 'historical_mean')
STORIA_MAX = 32
REGISTRO_MAX = 6_000_000      # oltre questa dimensione (byte) il registro ricomincia in un file nuovo; i totali restano


def istante(n):
    return (T0 + timedelta(seconds=int(n))).isoformat()


class Previsore:
    def __init__(self, cartella='/joi'):
        self.cartella = cartella
        os.makedirs(cartella, exist_ok=True)
        self.n_registro = 0
        self.orologio = 0
        self.storie = {}       # serie -> valori reali passati
        self.attese = {}       # serie -> {'istante': str, 'esecuzioni': {fornitore: id}, 'punti': {fornitore: x}}
        self.totali = {}       # serie -> {'n': int, 'err': {fornitore: somma degli errori assoluti}}
        self._punti = {}
        self._apri()

    # ------------------------------------------------------------------ registro e motore di gnomon
    def _percorso(self):
        return os.path.join(self.cartella, 'registro_previsioni_%d.sqlite' % self.n_registro)

    def _apri(self):
        self.L = TemporalLedger(self._percorso())
        self.E = InferenceEngine(ledger=self.L)
        self.E.register('joi_se', self._joi, revision='se-lineare-1')
        for nome in RIFERIMENTI:
            self.E.register(nome, self._riferimento(nome), revision='gnomon-1.4.0', deterministic=True)

    def _joi(self, req):
        return ForecastResult((float(self._punti[req.series_id]),), metadata={'modello': 'il sé di Joi (lettura dello stato del Brain)'},
                              timestamps=req.future_timestamps, series_id=req.series_id, unit=req.unit)

    @staticmethod
    def _riferimento(nome):
        def f(req):
            return ForecastResult(tuple(float(v) for v in gnomon_riferimento(nome, list(req.history), req.horizon, req.season)),
                                  timestamps=req.future_timestamps, series_id=req.series_id, unit=req.unit)
        return f

    def _forse_ruota(self):
        try:
            grande = os.path.getsize(self._percorso()) > REGISTRO_MAX
        except OSError:
            grande = False
        if grande and not self.attese:
            os.remove(self._percorso())
            self.n_registro += 1
            self._apri()

    # ------------------------------------------------------------------ 1. previsione
    def prevedi(self, js):
        """js: {"punti": {serie: x}, "neutri": {serie: x}} -> {serie: {fornitore: punto}}"""
        d = json.loads(js)
        self._forse_ruota()
        self.orologio += 1
        quando = istante(self.orologio)
        out = {}
        self.attese = {}
        for serie, punto in d['punti'].items():
            if not math.isfinite(punto):
                continue
            sid = 'joi/' + serie
            storia = self.storie.get(serie) or [float(d.get('neutri', {}).get(serie, 0.0))]
            req = ForecastRequest(tuple(storia[-STORIA_MAX:]), 1, future_timestamps=(quando,), series_id=sid)
            self._punti[sid] = punto
            esecuzioni, punti = {}, {}
            for fornitore in ('joi_se',) + RIFERIMENTI:
                ex = self.E.forecast(fornitore, req)
                esecuzioni[fornitore] = ex.execution_id
                punti[fornitore] = ex.result.point[0]
            self.attese[serie] = {'istante': quando, 'esecuzioni': esecuzioni, 'punti': punti}
            out[serie] = punti
        return json.dumps({'istante': quando, 'previsioni': out})

    # ------------------------------------------------------------------ 2. valutazione con i valori reali
    def osserva(self, js):
        """js: {"reali": {serie: y}, "scale": {serie: ampiezza}} -> per serie: reale, punti, errori di gnomon, vantaggio, abilità"""
        d = json.loads(js)
        scale = d.get('scale', {})
        out = {}
        for serie, y in d['reali'].items():
            att = self.attese.pop(serie, None)
            if not math.isfinite(y):
                continue
            if att is not None:
                sid = 'joi/' + serie
                self.L.append_actual(series_id=sid, valid_time=att['istante'], value=float(y), source_available_at=att['istante'],
                                     source_ref='turno successivo della conversazione')
                valutazioni = {f: self.L.evaluate(eid) for f, eid in att['esecuzioni'].items()}
                confronto = self.L.compare(list(att['esecuzioni'].values()))
                err = {m['provider']: m['mae'] for m in confronto['models']}
                tot = self.totali.setdefault(serie, {'n': 0, 'err': {f: 0.0 for f in err}})
                tot['n'] += 1
                for f, e in err.items():
                    tot['err'][f] = tot['err'].get(f, 0.0) + e
                # il riferimento con l'errore cumulato più basso (fino a questo turno compreso)
                rif = min(RIFERIMENTI, key=lambda f: tot['err'][f])
                somma_rif = tot['err'][rif]
                out[serie] = {
                    'reale': y, 'punti': att['punti'], 'errori': err,
                    'stato_valutazione': valutazioni['joi_se']['status'],
                    # vantaggio nel turno, in unità della scala della serie: (errore del riferimento - errore del sé) / scala;
                    # la sua media è la differenza fra gli errori assoluti medi (la metrica di gnomon), > 0 se il sé sbaglia meno
                    'riferimento': rif,
                    'vantaggio': max(-1.0, min(1.0, (err[rif] - err['joi_se']) / float(scale.get(serie, 1.0) or 1.0))),
                    # abilità cumulata (skill score sull'errore assoluto medio): 1 - MAE(Joi) / MAE(riferimento migliore)
                    'abilita_cumulata': 1 - tot['err']['joi_se'] / somma_rif if somma_rif > 0 else 0.0,
                    'n': tot['n'],
                }
            self.storie.setdefault(serie, []).append(float(y))
            self.storie[serie] = self.storie[serie][-STORIA_MAX:]
        return json.dumps(out)

    # ------------------------------------------------------------------ analisi, salvataggio
    def riassunto(self):
        r = {}
        for serie, tot in self.totali.items():
            n = max(tot['n'], 1)
            mae = {f: e / n for f, e in tot['err'].items()}
            rif = min(mae[f] for f in RIFERIMENTI if f in mae)
            r[serie] = {'n': tot['n'], 'mae': mae, 'abilita': 1 - mae['joi_se'] / rif if rif > 0 else 0.0}
        return json.dumps({'serie': r, 'orologio': self.orologio, 'registro': self.n_registro,
                           'byte_registro': os.path.getsize(self._percorso()) if os.path.exists(self._percorso()) else 0})

    def esporta(self):
        with open(self._percorso(), 'rb') as f:
            db = f.read()
        stato = {'n_registro': self.n_registro, 'orologio': self.orologio, 'storie': self.storie, 'attese': self.attese,
                 'totali': self.totali, 'punti': self._punti}
        return json.dumps(stato), db

    def importa(self, stato_js, db):
        s = json.loads(stato_js)
        self.n_registro = s['n_registro']
        if db is not None and hasattr(db, 'to_bytes'):     # Uint8Array dalla pagina (Pyodide)
            db = db.to_bytes()
        if db:
            with open(self._percorso(), 'wb') as f:
                f.write(bytes(db))
        self._apri()
        self.orologio, self.storie, self.attese, self.totali = s['orologio'], s['storie'], s['attese'], s['totali']
        self._punti = s.get('punti', {})


PREVISORE = None


def avvia():
    global PREVISORE
    PREVISORE = Previsore()
    return PREVISORE
