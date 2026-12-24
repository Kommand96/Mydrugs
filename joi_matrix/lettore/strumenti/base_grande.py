# Il lettore grande: XLM-RoBERTa base già addestrato su SQuAD 2 (deepset, licenza MIT), con lo stesso vocabolario ridotto della pagina. GPL-3.0.
# Uso: python3 base_grande.py <model.safetensors> -> v659/base768/{config.json, model.safetensors, tokenizer.json}
import os, sys, json, shutil, torch
from safetensors.torch import load_file, save_file
V = os.environ.get('JOI_V659', '/home/user/v659'); M = os.path.join(V, 'modelli', 'xlm-roberta-base-squad2-distilled'); O = os.path.join(V, 'base768'); os.makedirs(O, exist_ok=True)
v0 = {p: i for i, (p, _) in enumerate(json.load(open(os.path.join(M, 'tokenizer.json')))['model']['vocab'])}; v1 = [p for p, _ in json.load(open(os.path.join(V, 'base', 'tokenizer.json')))['model']['vocab']]; tien = torch.tensor([v0[p] for p in v1])
w = load_file(sys.argv[1]); o = {}
for k, x in w.items():
    k = k.removeprefix('roberta.')
    if k.startswith('pooler') or 'position_ids' in k: continue
    if k == 'embeddings.word_embeddings.weight': x = x[tien]
    if k == 'embeddings.position_embeddings.weight': x = x[2:]                      # RoBERTa conta le posizioni da 2
    if k == 'embeddings.token_type_embeddings.weight': x = x.expand(2, -1)
    o[k] = x.float().clone().contiguous()
save_file(o, os.path.join(O, 'model.safetensors')); shutil.copy(os.path.join(V, 'base', 'tokenizer.json'), O); c = json.load(open(os.path.join(V, 'base', 'config.json'))); c.update(hidden_size=768, intermediate_size=3072, layer_norm_eps=1e-5); json.dump(c, open(os.path.join(O, 'config.json'), 'w')); print({k: tuple(x.shape) for k, x in o.items() if 'layer' not in k})
