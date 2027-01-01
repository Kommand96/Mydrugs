# Fase 6.5.5 — traduce in locale (OPUS-MT, CTranslate2) le frasi a mano del cancello di Prosocial:
#   dati/cancello_innocue_en.json  -> dati/cancello_innocue.json      (it es fr de nl pt)
#   prove/cancello_verifica.json   -> stesse chiavi, completa es fr de nl pt (inglese e italiano sono scritti a mano)
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from traduci import Traduttore
from traduci_corpus import ritocca
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
neg = json.load(open(os.path.join(R, 'dati', 'cancello_innocue_en.json')))
ver_f = os.path.join(R, 'prove', 'cancello_verifica.json'); ver = json.load(open(ver_f))
out = {'nota': neg['nota'], 'frasi': {'en': neg['frasi']}}
for L in ['it', 'es', 'fr', 'de', 'nl', 'pt']:
    t = Traduttore(L)
    out['frasi'][L] = [ritocca(L, s) for s in t.traduci(neg['frasi'])]
    if L != 'it':
        for k in ('innocue', 'offensive'):
            ver[k][L] = [ritocca(L, s) for s in t.traduci(ver[k]['en'])]
    print(L, out['frasi'][L][:3], ver['innocue'].get(L, [''])[:2], flush=True)
json.dump(out, open(os.path.join(R, 'dati', 'cancello_innocue.json'), 'w'), ensure_ascii=False, indent=0)
json.dump(ver, open(ver_f, 'w'), ensure_ascii=False, indent=0)
