# Dati aggiuntivi SOLO inglesi e SOLO di addestramento (nessuna traduzione): conversazioni non già prese,
# con id nella parte 'train' della stessa divisione SHA-1 (nessuna fuga verso validazione/test).
import json, os, random, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estrai as X

QUOTA = {'persona_chat': 7000, 'soda': 40000, 'chronicles': 25000, 'prosocial': 30000}

def main():
    gia = set(json.loads(l)['id'] for l in open(os.path.join(X.OUT, 'conversazioni.jsonl')))
    rnd = random.Random(6552)
    out = open(os.path.join(X.OUT, 'conversazioni_extra_en.jsonl'), 'w')
    stat = collections.Counter()
    prob = {k: min(1.0, QUOTA[k] / (X.TOTALE[k] - X.QUOTA[k])) for k in X.TOTALE}
    idx = collections.Counter()
    with open(os.path.join(X.H, 'hannah_sft_phase2.jsonl')) as f:
        for line in f:
            d = json.loads(line); fonte = d.get('source')
            if fonte not in prob: continue
            i = idx[fonte]; idx[fonte] += 1
            cid = f'{fonte}:{i}'
            if cid in gia or X.split_di(cid) != 'train' or rnd.random() >= prob[fonte]: continue
            turni = []
            for r, t in X.TURNO.findall(d['text']):
                t = X.pulisci(t, fonte)
                if not X.valido(t): turni = None; break
                turni.append(['u' if r == 'USR' else 'a', t])
            if not turni or len(turni) < 2: continue
            out.write(json.dumps({'id': cid, 'fonte': fonte, 'split': 'train', 'turni': turni}, ensure_ascii=False) + '\n')
            stat[fonte] += 1
    dial = collections.OrderedDict()
    for sp in ('train', 'valid', 'test'):
        for line in open(os.path.join(X.H, 'prosocial', sp + '.json')):
            d = json.loads(line); dial.setdefault(f'{sp}{d["dialogue_id"]}', []).append(d)
    chiavi = list(dial); rnd.shuffle(chiavi)
    for k in chiavi:
        cid = f'prosocial:{k}'
        if stat['prosocial'] >= QUOTA['prosocial']: break
        if cid in gia or X.split_di(cid) != 'train': continue
        righe = sorted(dial[k], key=lambda d: d['response_id'])
        turni = []
        for d in righe: turni += [['u', X.pulisci(d['context'], 'p')], ['a', X.pulisci(d['response'], 'p')]]
        if not all(X.valido(t) for _, t in turni): continue
        out.write(json.dumps({'id': cid, 'fonte': 'prosocial', 'split': 'train', 'turni': turni}, ensure_ascii=False) + '\n')
        stat['prosocial'] += 1
    out.close(); print(dict(stat))
    json.dump({'extra_en': stat, 'quote': QUOTA}, open(os.path.join(X.OUT, 'estrazione_extra.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
