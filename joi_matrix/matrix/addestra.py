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

# movimenti del tronco più lenti che con i residui: il maestro a soli muscoli non insegue
# dondolo a 2,5 s, inchino profondo a 2,1 s e torsione a 2,1 s (cade in 2-4 s)
BASE = {'squat': (0.8, 3.0), 'inchino': (0.4, 5.0), 'braccia_avanti': (1.4, 3.0),
        'braccia_laterali': (1.4, 3.0), 'curl': (1.6, 2.0), 'saluto': (0.4, 0.8),
        'dondolo': (0.03, 5.0), 'torsione': (0.35, 4.0)}
DURATA = 4.0
# maestro a soli muscoli: residui e riserve praticamente nulli (0,01 N e 0,01 N·m). Con 1 N e
# 0,5 N·m il maestro si appoggiava alle riserve di dita e polsi (i muscoli lì danno 0,4-3 N·m) e un
# allievo perfetto, che copia le sue attivazioni senza riserve, cadeva nello squat
LIMITI = dict(forza_residua=0.01, coppia_residua=0.01, coppia_riserva=0.01)
RUMORE_DART = 0.005   # 0,02 faceva cadere il maestro: l'attivazione media in piedi è il 3%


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
        if 'mu_y' in p:                                          # uscita lineare normalizzata
            return np.clip(h * p['sd_y'] + p['mu_y'], 0, 1)
        return 1 / (1 + np.exp(-np.clip(h, -30, 30)))           # versione precedente (sigmoide)


def _lavoro(arg):
    import mujoco
    import cmc as C, movimenti as M, dati_cmc as D
    xml, ep, pesi, beta, seme = arg[:5]
    rumore = arg[5] if len(arg) > 5 else 0.0
    m = C.modello_cmc(xml, **LIMITI)
    cin = M.Cinematica(m)
    rif = D.riferimento(m, cin, ep['nome'], ep['p'], DURATA, combina=ep.get('combina'))
    rng = np.random.default_rng(seme)
    sp = None
    if 'spinta' in ep:
        r2 = np.random.default_rng(ep['spinta']['seme'])
        sp = D.spinta_casuale(r2, t0=1.0, forza=ep['spinta']['forza'])
    pol = None if pesi is None else Rete(pesi)
    X, Y, met = D.esegui(m, C.CMC(m), rif, DURATA, politica=pol, beta=beta, spinta=sp, rng=rng, rumore=rumore)
    if sp is not None:
        met['spinta'] = sp.descrizione
    return X, Y, met


def addestra_rete(X, Y, n_muscoli, epoche=60, nascosti=(1024, 1024, 512), seme=0, Xv=None, Yv=None, forza=None):
    """uscita lineare sulle attivazioni normalizzate per muscolo (media e deviazione del maestro).
    Con una sigmoide le attivazioni piccole (1-3%, il caso più comune) avevano gradiente ~100 volte
    minore e la rete le sbagliava. L'errore è pesato con la forza massima del muscolo: sbagliare
    l'1% su un muscolo da 3000 N conta più che su uno da 20 N."""
    import torch
    torch.manual_seed(seme); torch.set_num_threads(4)
    mu = X.mean(0); sd = X.std(0) + 1e-3
    mu_y = Y.mean(0); sd_y = Y.std(0) + 1e-3
    w = np.ones(Y.shape[1]) if forza is None else forza / forza.mean()
    w_t = torch.tensor((w * sd_y) ** 2 / np.mean((w * sd_y) ** 2), dtype=torch.float32)
    Xt = torch.tensor((X - mu) / sd); Yt = torch.tensor((Y - mu_y) / sd_y, dtype=torch.float32)
    dims = [X.shape[1], *nascosti, Y.shape[1]]
    strati = []
    for i in range(len(dims) - 1):
        strati.append(torch.nn.Linear(dims[i], dims[i + 1]))
        if i < len(dims) - 2:
            strati.append(torch.nn.ReLU())
    net = torch.nn.Sequential(*strati)
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1e-5)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epoche)
    n = len(Xt)
    for ep in range(epoche):
        perm = torch.randperm(n)
        for i in range(0, n, 256):
            b = perm[i:i + 256]
            loss = (((net(Xt[b]) - Yt[b]) ** 2) * w_t).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        sched.step()
    def r2(Xa, Ya):
        with torch.no_grad():
            h = net(torch.tensor((Xa - mu) / sd)).numpy()
            out = np.clip(h * sd_y + mu_y, 0, 1)
        e = ((out - Ya) ** 2).sum(); v = ((Ya - Ya.mean(0)) ** 2).sum()
        return dict(r2=round(float(1 - e / max(v, 1e-12)), 4),
                    errore_medio_attivazione=round(float(np.abs(out - Ya).mean()), 4))
    err = dict(addestramento=r2(X, Y))
    if Xv is not None:
        err['convalida'] = r2(Xv, Yv)
    pesi = dict(mu=mu, sd=sd, mu_y=mu_y, sd_y=sd_y, n_muscoli=np.array(n_muscoli))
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
    m = C.modello_cmc(xml, **LIMITI)
    nm = len(C.CMC(m).muscoli)
    forza = np.abs(m.actuator_gainprm[C.CMC(m).muscoli, 2])   # forza massima di ogni muscolo
    rapporto_limiti = LIMITI
    tr, te = episodi_addestramento(), episodi_test()
    rapporto = dict(episodi_addestramento=len(tr), episodi_test=len(te), durata_episodio_s=DURATA,
                    limiti_maestro=LIMITI, rumore_dart=RUMORE_DART,
                    peso_sforzo_muscolare=float(C.CMC(m).W[0]))
    t0 = time.time()
    with Pool(proc) as pool:
        # 1. dimostrazioni del maestro
        ris = pool.map(_lavoro, [(xml, e, None, 1.0, i) for i, e in enumerate(tr)]
                       + [(xml, e, None, 1.0, 500 + i, RUMORE_DART) for i, e in enumerate(tr)])
        X = np.concatenate([r[0] for r in ris]); Y = np.concatenate([r[1] for r in ris])
        np.savez_compressed(os.path.join(out, 'dati_dimostrazioni.npz'), X=X, Y=Y)
        rapporto['maestro_addestramento'] = riassunto([r[2] for r in ris])
        print('dimostrazioni', X.shape, rapporto['maestro_addestramento'], f'{time.time() - t0:.0f}s', flush=True)
        ris_te = pool.map(_lavoro, [(xml, e, None, 1.0, i) for i, e in enumerate(te)])
        rapporto['maestro_test'] = riassunto([r[2] for r in ris_te])
        rapporto['maestro_test_dettaglio'] = [dict(nome=e['nome'] + ('+' + e['combina'][0] if 'combina' in e else ''), **r[2]) for e, r in zip(te, ris_te)]
        Xv = np.concatenate([r[0] for r in ris_te]); Yv = np.concatenate([r[1] for r in ris_te])
        np.savez_compressed(os.path.join(out, 'dati_test_maestro.npz'), X=Xv, Y=Yv)
        print('maestro sul test', rapporto['maestro_test'], flush=True)
        # 2. clonazione del comportamento
        pesi, err = addestra_rete(X, Y, nm, Xv=Xv, Yv=Yv, forza=forza)
        rapporto['giri'] = [dict(giro=0, campioni=len(X), r2=err)]
        print('clonazione', err, flush=True)
        # 3. DAgger
        for giro, beta in enumerate((0.5, 0.25, 0.0, 0.0), 1):
            ris = pool.map(_lavoro, [(xml, e, pesi, beta, 1000 * giro + i) for i, e in enumerate(tr)])
            X = np.concatenate([X] + [r[0] for r in ris]); Y = np.concatenate([Y] + [r[1] for r in ris])
            prova = riassunto([r[2] for r in ris])
            np.savez_compressed(os.path.join(out, 'dati_dagger.npz'), X=X, Y=Y)
            pesi, err = addestra_rete(X, Y, nm, seme=giro, Xv=Xv, Yv=Yv, forza=forza)
            np.savez_compressed(os.path.join(out, f'rete_giro{giro}.npz'), **pesi)
            rapporto['giri'].append(dict(giro=giro, beta=beta, campioni=len(X), r2=err,
                                         prova_in_anello_su_addestramento=prova))
            print('DAgger', giro, len(X), prova, err, f'{time.time() - t0:.0f}s', flush=True)
            json.dump(rapporto, open(os.path.join(out, 'rapporto_parziale.json'), 'w'), indent=1, default=float)
        # 4. test cieco: la rete da sola
        for nome_v, extra in (('rete', {}),):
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
