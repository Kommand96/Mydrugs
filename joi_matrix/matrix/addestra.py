# Joi MATRIX — addestramento supervisionato della rete motoria di Joi dal maestro CMC.
#
#   1. dimostrazioni: il CMC esegue i movimenti di addestramento (e resiste a spinte casuali);
#   2. clonazione del comportamento: una rete impara eccitazioni = f(propriocezione, intenzione);
#   3. DAgger (Ross et al. 2011): la rete guida il corpo, il CMC etichetta gli stati che la rete
#      visita davvero, i dati si sommano e la rete si riaddestra (3 giri);
#   4. test cieco: movimenti con parametri mai visti, movimenti composti mai visti e spinte più
#      forti, eseguiti dalla sola rete in anello chiuso. Si dichiarano anche i residui usati.
#
# uso: python addestra.py corpo/joi_corpo.xml cartella_uscita [processi]
import sys, os, json, time
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('OMP_NUM_THREADS', '1')

BASE = {'squat': (0.8, 3.0), 'inchino': (0.6, 3.0), 'braccia_avanti': (1.4, 3.0),
        'braccia_laterali': (1.4, 3.0), 'curl': (1.6, 2.0), 'saluto': (0.4, 0.8),
        'dondolo': (0.05, 2.5), 'torsione': (0.4, 3.0)}
DURATA = 4.0


def episodi_addestramento():
    ep = []
    for nome, (a, T) in BASE.items():
        for fa in (0.5, 1.0):
            for ft in (1.0, 0.7):
                ep.append(dict(nome=nome, p=dict(ampiezza=a * fa, periodo=T * ft)))
    for s in range(8):
        ep.append(dict(nome='fermo', p=dict(ampiezza=0, periodo=1), spinta=dict(seme=s, forza=(40, 90))))
    return ep


def episodi_test():
    """test cieco: nessuno di questi episodi è mai visto in addestramento."""
    ep = []
    for nome, (a, T) in BASE.items():                           # parametri intermedi mai visti
        ep.append(dict(nome=nome, p=dict(ampiezza=a * 0.75, periodo=T * 0.85), gruppo='parametri nuovi'))
    for n1, n2 in (('squat', 'braccia_avanti'), ('inchino', 'curl'), ('dondolo', 'saluto')):
        a1, T1 = BASE[n1]; a2, T2 = BASE[n2]                    # movimenti composti mai visti
        ep.append(dict(nome=n1, p=dict(ampiezza=a1 * 0.75, periodo=T1),
                       combina=(n2, dict(ampiezza=a2 * 0.75, periodo=T2)), gruppo='composti'))
    for s in range(100, 106):                                   # spinte più forti, direzioni nuove
        ep.append(dict(nome='fermo', p=dict(ampiezza=0, periodo=1), spinta=dict(seme=s, forza=(60, 110)),
                       gruppo='spinte'))
    return ep


# --- rete (MLP) in numpy per l'esecuzione, in torch per l'addestramento ------------------------
class Rete:
    def __init__(self, pesi):
        self.p = pesi

    def __call__(self, x):
        p = self.p
        h = (x - p['mu']) / p['sd']
        k = 0
        while f'W{k}' in p:
            h = h @ p[f'W{k}'] + p[f'b{k}']
            if f'W{k + 1}' in p:
                h = np.maximum(h, 0)
            k += 1
        nm = int(p['n_muscoli'])
        out = np.empty_like(h)
        out[:nm] = 1 / (1 + np.exp(-np.clip(h[:nm], -30, 30)))                   # eccitazioni in [0, 1]
        out[nm:] = np.tanh(h[nm:])                               # residui e riserve in [-1, 1]
        if p.get('solo_muscoli', 0):
            out[nm:] = 0.0
        return out


def _lavoro(arg):
    import mujoco
    import cmc as C, movimenti as M, dati_cmc as D
    xml, ep, pesi, beta, seme = arg
    m = C.modello_cmc(xml)
    cin = M.Cinematica(m)
    rif = D.riferimento(m, cin, ep['nome'], ep['p'], DURATA, combina=ep.get('combina'))
    rng = np.random.default_rng(seme)
    sp = None
    if 'spinta' in ep:
        r2 = np.random.default_rng(ep['spinta']['seme'])
        sp = D.spinta_casuale(r2, t0=1.0, forza=ep['spinta']['forza'])
    pol = None if pesi is None else Rete(pesi)
    X, Y, met = D.esegui(m, C.CMC(m), rif, DURATA, politica=pol, beta=beta, spinta=sp, rng=rng)
    if sp is not None:
        met['spinta'] = sp.descrizione
    return X, Y, met


def addestra_rete(X, Y, n_muscoli, epoche=40, nascosti=(512, 512, 512), seme=0):
    import torch
    torch.manual_seed(seme); torch.set_num_threads(4)
    mu = X.mean(0); sd = X.std(0) + 1e-3
    Xt = torch.tensor((X - mu) / sd); Yt = torch.tensor(Y)
    dims = [X.shape[1], *nascosti, Y.shape[1]]
    strati = []
    for i in range(len(dims) - 1):
        strati.append(torch.nn.Linear(dims[i], dims[i + 1]))
        if i < len(dims) - 2:
            strati.append(torch.nn.ReLU())
    net = torch.nn.Sequential(*strati)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epoche)
    n = len(Xt)
    for ep in range(epoche):
        perm = torch.randperm(n)
        for i in range(0, n, 256):
            b = perm[i:i + 256]
            h = net(Xt[b])
            out = torch.cat([torch.sigmoid(h[:, :n_muscoli]), torch.tanh(h[:, n_muscoli:])], 1)
            # i muscoli contano come in CMC; residui e riserve un po' di più (sono pochi)
            loss = ((out - Yt[b]) ** 2)[:, :n_muscoli].mean() + 0.5 * ((out - Yt[b]) ** 2)[:, n_muscoli:].mean()
            opt.zero_grad(); loss.backward(); opt.step()
        sched.step()
    with torch.no_grad():
        h = net(Xt)
        out = torch.cat([torch.sigmoid(h[:, :n_muscoli]), torch.tanh(h[:, n_muscoli:])], 1)
        err = float(((out - Yt) ** 2).mean())
    pesi = dict(mu=mu, sd=sd, n_muscoli=np.array(n_muscoli))
    k = 0
    for s in net:
        if isinstance(s, torch.nn.Linear):
            pesi[f'W{k}'] = s.weight.detach().numpy().T.copy(); pesi[f'b{k}'] = s.bias.detach().numpy().copy(); k += 1
    return pesi, err


def riassunto(met):
    ok = [x for x in met if not x['caduta']]
    return dict(episodi=len(met), cadute=sum(x['caduta'] for x in met),
                errore_rms_gradi=round(float(np.mean([x['errore_rms_gradi'] for x in ok])), 2) if ok else None,
                residuo_F_pct_peso=round(float(np.mean([x['residuo_F_medio_pct_peso'] for x in ok])), 2) if ok else None,
                residuo_M_Nm=round(float(np.mean([x['residuo_M_medio_Nm'] for x in ok])), 2) if ok else None)


def main():
    xml, out = sys.argv[1], sys.argv[2]
    proc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    os.makedirs(out, exist_ok=True)
    import cmc as C
    m = C.modello_cmc(xml)
    nm = len(C.CMC(m).muscoli)
    tr, te = episodi_addestramento(), episodi_test()
    rapporto = dict(episodi_addestramento=len(tr), episodi_test=len(te), durata_episodio_s=DURATA)
    t0 = time.time()
    with Pool(proc) as pool:
        # 1. dimostrazioni del maestro
        ris = pool.map(_lavoro, [(xml, e, None, 1.0, i) for i, e in enumerate(tr)])
        X = np.concatenate([r[0] for r in ris]); Y = np.concatenate([r[1] for r in ris])
        rapporto['maestro_addestramento'] = riassunto([r[2] for r in ris])
        print('dimostrazioni', X.shape, rapporto['maestro_addestramento'], f'{time.time() - t0:.0f}s', flush=True)
        ris_te = pool.map(_lavoro, [(xml, e, None, 1.0, i) for i, e in enumerate(te)])
        rapporto['maestro_test'] = riassunto([r[2] for r in ris_te])
        print('maestro sul test', rapporto['maestro_test'], flush=True)
        # 2. clonazione del comportamento
        pesi, err = addestra_rete(X, Y, nm)
        rapporto['giri'] = [dict(giro=0, campioni=len(X), errore_addestramento=err)]
        # 3. DAgger
        for giro, beta in enumerate((0.5, 0.2, 0.0), 1):
            ris = pool.map(_lavoro, [(xml, e, pesi, beta, 1000 * giro + i) for i, e in enumerate(tr)])
            X = np.concatenate([X] + [r[0] for r in ris]); Y = np.concatenate([Y] + [r[1] for r in ris])
            prova = riassunto([r[2] for r in ris])
            pesi, err = addestra_rete(X, Y, nm, seme=giro)
            rapporto['giri'].append(dict(giro=giro, beta=beta, campioni=len(X), errore_addestramento=err,
                                         prova_in_anello_su_addestramento=prova))
            print('DAgger', giro, len(X), prova, f'{time.time() - t0:.0f}s', flush=True)
        # 4. test cieco: la rete da sola
        for nome_v, extra in (('rete', {}), ('rete_solo_muscoli', dict(solo_muscoli=np.array(1)))):
            pv = {**pesi, **extra}
            ris = pool.map(_lavoro, [(xml, e, pv, 0.0, 5000 + i) for i, e in enumerate(te)])
            met = [r[2] for r in ris]
            gruppi = {}
            for e, mt in zip(te, met):
                gruppi.setdefault(e['gruppo'], []).append(mt)
            rapporto[f'test_{nome_v}'] = dict(totale=riassunto(met), **{g: riassunto(v) for g, v in gruppi.items()},
                                              dettaglio=[dict(nome=e['nome'] + ('+' + e['combina'][0] if 'combina' in e else ''),
                                                              **mt) for e, mt in zip(te, met)])
            print('TEST', nome_v, rapporto[f'test_{nome_v}']['totale'], flush=True)
    rapporto['tempo_s'] = round(time.time() - t0)
    np.savez_compressed(os.path.join(out, 'rete_motoria_joi.npz'), **pesi)
    json.dump(rapporto, open(os.path.join(out, 'rapporto_addestramento.json'), 'w'), indent=1, ensure_ascii=False,
              default=float)
    print(json.dumps({k: v for k, v in rapporto.items() if not k.startswith('test_')}, indent=1, default=float))


if __name__ == '__main__':
    main()
