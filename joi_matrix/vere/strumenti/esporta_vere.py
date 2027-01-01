# Esporta per la pagina le risposte di persone (testi, vettori delle domande) e il classificatore delle emozioni. GPL-3.0. Uso: python3 esporta_vere.py <modello.npz> <cartella> persone|emozioni
import os, sys, json, gzip, struct, re, multiprocessing as mp
import numpy as np
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [QUI, os.path.join(QUI, '..', '..', 'sapere', 'strumenti'), os.path.join(QUI, '..', '..', 'sft', 'strumenti')]
import addestra_umane as U, addestra_sapere as A, dati_sapere as S
from caratteristiche import caratteristiche, D
from esporta_fatti import scrivi, testa
# alcune risposte dei due dataset sono state scritte con un modello linguistico («come IA, non posso…»): fuori dalla banca
MACCHINA = re.compile(r'\b(?:AI|IA|KI|LLM)\b|(?:modell|model)\w* (?:linguist|langua|taal|de lang|de leng|de ling)|\b(?:chatbot|asistente virtual|assistente virtual|Colombo|Sri Lanka)\b')
SOGLIE = os.path.join(QUI, '..', 'risultati', 'taratura_persone.json')
def persone(a):
    L, mod, cart = a; m = A.Modello.carica(mod); T = S.tavola(L); vuo = S.vuote_domanda(L); v, R = set(), []; via = set(json.load(open(os.path.join(U.V, 'scarti.json')))[L])
    for i, d in enumerate(U.coppie(L)):
        if i in via: continue
        k = ' '.join(U.gettoni(d['q']))
        if k not in v and any(len(w) > 2 and w not in vuo for w in U.gettoni(re.sub(r"\b\w{1,5}['’]", '', d['q']))) and not MACCHINA.search(d['q'] + ' ' + d['r']): v.add(k); R.append(d)
    q = [d['q'] for d in R]; V = np.clip(np.round(m.q([A.csr([caratteristiche(t) for t in q]), A.csr([S.car_concetti(t, T, vuo) for t in q])]) * 127), -127, 127).astype(np.int8); o = {'a': [[d['q'], d['r'], d['f']] for d in R]}
    if os.path.exists(SOGLIE): o['soglia'] = json.load(open(SOGLIE))['soglia']
    h = json.dumps(o, ensure_ascii=False).encode(); p = os.path.join(cart, f'persone_{L}.bin.gz'); scrivi(p, struct.pack('<I', len(h)) + h + V.tobytes()); print(L, len(R), os.path.getsize(p) / 1e6, 'MB', flush=True)
def emozioni(cart):
    from emozioni_dati import CLASSI, G; z = np.load(os.path.join(G, 'emozioni.npz')); W = z['W']; sc = float(np.abs(W).max() / 127); m = {'D': D, 'd': z['A'].shape[0], 'h': z['A'].shape[1], 'classi': CLASSI, 'sc': sc, 'b': z['b'].tolist(), 's': z['s'].tolist(), 'alta': z['alta'].tolist()}
    p = os.path.join(cart, 'emozioni.bin.gz'); scrivi(p, testa(m) + np.clip(np.round(W / sc), -127, 127).astype(np.int8).tobytes() + z['A'].astype('<f4').tobytes() + z['B'].astype('<f4').tobytes()); print('emozioni', os.path.getsize(p) / 1e6, 'MB')
if __name__ == '__main__':
    mod, cart, cosa = sys.argv[1:4]
    if cosa == 'emozioni': emozioni(cart)
    else:
        with mp.get_context('fork').Pool(3) as p: p.map(persone, [(L, mod, cart) for L in S.LINGUE], chunksize=1)
