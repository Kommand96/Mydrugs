# Componenti di terze parti del sé predittore (Joi 6.5)

| File | Origine | Licenza |
|---|---|---|
| `gnomon_forecast-1.4.0-py3-none-any.whl` | PyPI, gnomon-forecast 1.4.0 (TensorLink-AI, https://github.com/TensorLink-AI/Gnomon), copiata senza modifiche | Apache-2.0 (`LICENSE_gnomon_Apache-2.0.txt`, anche dentro la wheel) |

La pagina **non** incorpora più la wheel: la parte di gnomon che usa il sé predittore (modelli `last_value` e
`historical_mean`, `point_error_metrics`, il registro a sola aggiunta con valutazione e confronto) è riscritta in
JavaScript in `joi65/gnomon65.js` (GPL-3.0, opera derivata da codice Apache-2.0: compatibile). La wheel resta qui per la
prova di parità `joi65/prove/parita_gnomon65.js`, che passa le stesse sequenze al gnomon vero (Python nativo, con
`joi65/previsione65.py`) e al JavaScript e controlla che ogni numero sia identico.

Fino al commit 70b8412 la pagina eseguiva il gnomon vero dentro Pyodide 0.29.3 (MPL-2.0, CPython 3.13 in WebAssembly):
quei file (`vendor/pyodide-0.29.3/`) sono nella storia del repository.
