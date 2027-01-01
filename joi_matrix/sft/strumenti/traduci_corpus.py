# Traduce tutte le frasi uniche di conversazioni.jsonl in una lingua (riprendibile).
# Uso: python3 traduci_corpus.py it [es fr de nl pt]
# Frasi divise in proposizioni (Marian tende a saltare la prima frase quando ne riceve due);
# le emoji vengono tolte prima e rimesse in coda alla proposizione tradotta.
import json, os, re, sys, time, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from traduci import Traduttore

H = os.environ.get('JOI_HANNAH', '/home/user/hannah')
SFT = os.path.join(H, 'sft')
FRASE = re.compile(r'(?<!\bMr\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bSt\.)(?<!\bvs\.)(?<!\bMrs\.)(?<=[.!?…])\s+(?=[A-Z0-9"“(¡¿])|(?<=[.!?…])\s+(?=[^\w\s])')

def e_emoji(ch):
    cp = ord(ch)
    return (unicodedata.category(ch) == 'So' or 0x1F000 <= cp <= 0x1FAFF or cp in (0x200D, 0xFE0F, 0xFE0E)
            or 0x2600 <= cp <= 0x27BF or 0x1F3FB <= cp <= 0x1F3FF)

def separa_emoji(s):
    em = ''.join(ch for ch in s if e_emoji(ch))
    tx = ''.join(ch for ch in s if not e_emoji(ch))
    return re.sub(r'\s+', ' ', tx).strip(), em

ACCENTI_IT = {"e'": 'è', "E'": 'È', "cosi'": 'così', "perche'": 'perché', "piu'": 'più', "gia'": 'già', "puo'": 'può',
              "pero'": 'però', "c'e'": "c'è", "cioe'": 'cioè', "citta'": 'città', "sara'": 'sarà', "verita'": 'verità',
              "finche'": 'finché', "poiche'": 'poiché', "affinche'": 'affinché', "nessun'": "nessun'"}
NON_ACCENTO = {"po'", "mo'", "va'", "fa'", "sta'", "da'", "di'"}
GRAVE = {'a': 'à', 'e': 'è', 'i': 'ì', 'o': 'ò', 'u': 'ù', 'A': 'À', 'E': 'È', 'I': 'Ì', 'O': 'Ò', 'U': 'Ù'}
def ritocca(lingua, s):
    """OPUS-MT italiano scrive spesso gli accenti finali come apostrofo (Si', Saro', perche'): li rimette. Idempotente."""
    if lingua != 'it': return s
    def acc(m):
        w = m.group(0); low = w.lower()
        if low in NON_ACCENTO: return w
        r = ACCENTI_IT.get(low)
        if r is None: r = w[:-2] + GRAVE[w[-2]]
        elif w[0].isupper(): r = r[0].upper() + r[1:]
        return r
    s = re.sub(r"(?<![\w'])(?:[Cc]'[eE]'|[A-Za-zàèéìòù]*[aeiouAEIOU]')(?=[\s.,!?;:)\"»]|$)", acc, s)
    s = re.sub(r"(?<=\w')([eE])'(?=[\s.,!?;:)\"»]|$)", lambda m: GRAVE[m.group(1)], s)   # dov'e' -> dov'è
    return re.sub(r"(?<![\w'])([eE]) '(?=\w)", lambda m: GRAVE[m.group(1)] + ' ', s)              # «E 'comprensibile» -> «È comprensibile»

def proposizioni(s):
    return [p for p in FRASE.split(s) if p.strip()]

def main():
    frasi = []
    visti = set()
    # JOI_CONV: file di conversazioni da tradurre (default il primo blocco; il secondo è conversazioni_extra_tradotte.jsonl)
    for nome in os.environ.get('JOI_CONV', 'conversazioni.jsonl').split(','):
        for l in open(os.path.join(SFT, nome)):
            for _, t in json.loads(l)['turni']:
                if t not in visti: visti.add(t); frasi.append(t)
    for lingua in sys.argv[1:]:
        dest = os.path.join(SFT, f'traduzioni_{lingua}.jsonl')
        fatte = set()
        if os.path.exists(dest):
            for l in open(dest): fatte.add(json.loads(l)['en'])
        resto = [f for f in frasi if f not in fatte]
        print(lingua, 'da tradurre', len(resto), 'già fatte', len(fatte), flush=True)
        T = Traduttore(lingua)
        t0 = time.time(); n = 0
        out = open(dest, 'a')
        BLOCCO = 2000
        for b in range(0, len(resto), BLOCCO):
            blocco = resto[b:b + BLOCCO]
            pezzi = []   # (indice frase, testo senza emoji, emoji)
            for i, f in enumerate(blocco):
                for p in proposizioni(f):
                    tx, em = separa_emoji(p)
                    pezzi.append((i, tx, em))
            da = [(k, tx) for k, (_, tx, _) in enumerate(pezzi) if re.search(r'[A-Za-z0-9]', tx)]
            ordine = sorted(da, key=lambda x: len(x[1]))
            trad = T.traduci([tx for _, tx in ordine])
            res = {k: tr for (k, _), tr in zip(ordine, trad)}
            unite = [[] for _ in blocco]
            for k, (i, tx, em) in enumerate(pezzi):
                tr = ritocca(lingua, res.get(k, tx))
                unite[i].append((tr + (' ' + em if em else '')).strip())
            for f, u in zip(blocco, unite):
                out.write(json.dumps({'en': f, 't': ' '.join(x for x in u if x)}, ensure_ascii=False) + '\n')
            out.flush(); n += len(blocco)
            el = time.time() - t0
            print(f'{lingua} {n}/{len(resto)}  {n/el:.1f} frasi/s  restano {(len(resto)-n)/(n/el)/60:.1f} min', flush=True)
        out.close()

if __name__ == '__main__':
    main()
