# Riduce il vocabolario di Multilingual-MiniLM ai pezzi che servono nelle sette lingue e semplifica la normalizzazione (NFKC), così la pagina può rifarla identica. GPL-3.0.
# Uso: python3 vocabolario.py -> v659/base/{tokenizer.json, model.safetensors, config.json}
import os, sys, json, gzip, random, pickle, collections, itertools, shutil
from tokenizers import Tokenizer; from safetensors.torch import load_file, save_file; import torch
V = os.environ.get('JOI_V659', '/home/user/v659'); M = os.path.join(V, 'modelli'); LG = ['it', 'en', 'es', 'fr', 'de', 'nl', 'pt']; O = os.path.join(V, 'base'); os.makedirs(O, exist_ok=True)
j = json.load(open(os.path.join(M, 'xlm-roberta-base-squad2-distilled', 'tokenizer.json'))); print({k: (v if len(str(v)) < 300 else str(v)[:200]) for k, v in j.items() if k != 'model'})
j['normalizer'] = {'type': 'NFKC'}; T = Tokenizer.from_str(json.dumps(j)); T.no_truncation(); T.no_padding(); C = collections.Counter(); g = random.Random(3)
def conta(tt, k=1):
    for i in range(0, len(tt), 2000):
        for e in T.encode_batch(tt[i:i + 2000], add_special_tokens=False): C.update(e.ids)
from testi import Testi
S = Testi(); ids = list(S.i); conta([S.leggi(q)[1][:4000] for q in g.sample(ids, 25000)]); print('inglese', len(C), flush=True)
for L in LG:
    t = []
    for l in itertools.islice(gzip.open(f'/home/user/vitae/articoli_{L}.jsonl.gz', 'rt'), 9000): d = json.loads(l); t.append((d['t'] + ' ' + ' '.join(' '.join(s[1]) for s in d['s']))[:3000])
    n = pickle.load(open(f'/home/user/vere/wd/nomi_{L}.pkl', 'rb'))['lab']; t += [x for x in g.sample(list(n.values()), 60000) if x]; t += [json.loads(l)['q'] for l in open(os.path.join(V, f'squad_{L}.jsonl'))] if os.path.exists(os.path.join(V, f'squad_{L}.jsonl')) else []; conta(t); print(L, len(C), flush=True)
for x in pickle.load(open(os.path.join(V, 'gruppi.pkl'), 'rb')): pass
conta([q for x in pickle.load(open(os.path.join(V, 'gruppi.pkl'), 'rb')) for q in x['q'].values() if q])
v = j['model']['vocab']; tien = [i for i in range(len(v)) if i < 4 or C[i] >= 4 or len(v[i][0]) == 1 and C[i]]; mask = next(x for x in j['added_tokens'] if x['content'] == '<mask>'); print('pezzi', len(v), '->', len(tien))
j['model']['vocab'] = [v[i] for i in tien]; j['added_tokens'] = [x for x in j['added_tokens'] if x['id'] < 4]; j['post_processor'] = None; j['truncation'] = j['padding'] = None; json.dump(j, open(os.path.join(O, 'tokenizer.json'), 'w'), ensure_ascii=False)
w = load_file(os.path.join(M, 'Multilingual-MiniLM-L12-H384', 'model.safetensors')); k = next(k for k in w if k.endswith('word_embeddings.weight')); w[k] = w[k][torch.tensor(tien)].clone(); save_file({a: b.contiguous() for a, b in w.items() if 'pooler' not in a}, os.path.join(O, 'model.safetensors'))
c = json.load(open(os.path.join(M, 'Multilingual-MiniLM-L12-H384', 'config.json'))); c.update(vocab_size=len(tien), hidden_dropout_prob=0.0, attention_probs_dropout_prob=0.0, pad_token_id=1); json.dump(c, open(os.path.join(O, 'config.json'), 'w'))
T2 = Tokenizer.from_file(os.path.join(O, 'tokenizer.json'))
for s in ("Chi ha scritto «Il nome della rosa»?", 'Wie groß ist die Zugspitze?', 'Der Größte: ½ 10 000 €'): print(T2.encode(s, add_special_tokens=False).tokens)
