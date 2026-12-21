# Ripara le traduzioni degeneri (cicli di ripetizione, lunghezza > 3× l'originale + 30): le ritraduce con il divieto di
# ripetere 4-grammi e riscrive il file. Uso: python3 ripara.py it es fr de nl pt
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from traduci import Traduttore
from traduci_corpus import proposizioni, separa_emoji
SFT = os.path.join(os.environ.get('JOI_HANNAH', '/home/user/hannah'), 'sft')
CICLO = re.compile(r'(\b\w+\b)(\W+\1\b){5,}|(.)\3{9,}')

def sospetta(en, t):
    return len(t) > 3 * len(en) + 30 or bool(CICLO.search(t))

def main():
    for L in sys.argv[1:]:
        p = os.path.join(SFT, f'traduzioni_{L}.jsonl')
        righe = {}
        for l in open(p):
            d = json.loads(l); righe[d['en']] = d['t']          # l'ultima vince (i doppioni spariscono)
        mal = [en for en, t in righe.items() if sospetta(en, t)]
        T = Traduttore(L)
        for en in mal:
            pezzi = []
            for q in proposizioni(en):
                tx, em = separa_emoji(q)
                tr = T.traduci([tx], beam=4, no_rip=3)[0] if re.search(r'[A-Za-z0-9]', tx) else tx
                pezzi.append((tr + (' ' + em if em else '')).strip())
            righe[en] = ' '.join(x for x in pezzi if x)
        ancora = sum(sospetta(en, righe[en]) for en in mal)
        tmp = p + '.nuovo'
        with open(tmp, 'w') as f:
            for en, t in righe.items(): f.write(json.dumps({'en': en, 't': t}, ensure_ascii=False) + '\n')
        os.replace(tmp, p)
        print(L, 'riparate', len(mal), 'ancora sospette', ancora, 'righe', len(righe), flush=True)
        for en in mal[:3]: print('   ', en[:60], '->', righe[en][:100])

if __name__ == '__main__':
    main()
