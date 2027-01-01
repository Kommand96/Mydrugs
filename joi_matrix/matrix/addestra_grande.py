# Joi MATRIX — addestramento della rete motoria su larga scala (stesso metodo di addestra.py:
# maestro CMC, clonazione, DAgger, etichette in stati perturbati, test cieco), con più dati e calcolo.
#
# Differenze pratiche:
#   - i dati stanno su disco a 16 bit, a frammenti (uno per episodio), e in memoria a 16 bit: un
#     milione di campioni occupa ~2,7 GB invece di ~11 GB;
#   - si può riprendere: i giri già fatti (frammenti e reti) vengono saltati;
#   - dopo ogni giro DAgger la rete si rifinisce partendo dalla precedente; alla fine un
#     addestramento lungo da zero su tutto.
#
# uso: OMP_NUM_THREADS=1 python addestra_grande.py corpo/joi_corpo.xml cartella [processi] [dati_iniziali.npz]
import sys, os, json, time, glob
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('OMP_NUM_THREADS', '1')
import addestra as AD

BETA = (0.5, 0.3, 0.15, 0.0, 0.0, 0.0)
PERTURBA_NUOVI = 3
PERTURBA_DAGGER = 2
EPOCHE_RIFINITURA = 10
EPOCHE_FINALI = 50


def episodi_extra():
    """altri episodi di addestramento (mai uguali al test: ampiezza 0,75 e periodo 0,85)."""
    ep = []
    for nome, (a, T) in AD.BASE.items():
        for fa in (0.55, 0.85):
            for ft in (0.9, 0.75):
                ep.append(dict(nome=nome, p=dict(ampiezza=a * fa, periodo=T * ft)))
    for s in range(200, 212):
        ep.append(dict(nome='fermo', p=dict(ampiezza=0, periodo=1), spinta=dict(seme=s, forza=(30, 100))))
    return ep


def salva_frammento(cartella, nome, X, Y, met):
    np.savez(os.path.join(cartella, nome + '.npz'), X=X.astype(np.float16), Y=Y.astype(np.float16))
    with open(os.path.join(cartella, nome + '.json'), 'w') as f:
        json.dump({k: v for k, v in met.items() if k != 'coppie'}, f, default=float)


def lavoro_su_disco(arg):
    cartella, nome = arg[0], arg[1]
    if os.path.exists(os.path.join(cartella, nome + '.json')):
        return nome, json.load(open(os.path.join(cartella, nome + '.json')))
    X, Y, met = AD._lavoro(arg[2:])
    met.pop('coppie', None)
    if len(X):
        salva_frammento(cartella, nome, X, Y, met)
    else:
        json.dump(met, open(os.path.join(cartella, nome + '.json'), 'w'), default=float)
    return nome, met


def carica_tutto(cartella):
    file = sorted(glob.glob(os.path.join(cartella, '*.npz')))
    n = 0; forme = []
    for f in file:
        with np.load(f) as z:
            forme.append(len(z['Y'])); n += len(z['Y'])
    with np.load(file[0]) as z:
        dx, dy = z['X'].shape[1], z['Y'].shape[1]
    X = np.empty((n, dx), np.float16); Y = np.empty((n, dy), np.float16)
    i = 0
    for f, k in zip(file, forme):
        with np.load(f) as z:
            X[i:i + k] = z['X']; Y[i:i + k] = z['Y']; i += k
    return X, Y


def statistiche(X, blocco=65536):
    s = np.zeros(X.shape[1]); s2 = np.zeros(X.shape[1])
    for i in range(0, len(X), blocco):
        b = X[i:i + blocco].astype(np.float64); s += b.sum(0); s2 += (b * b).sum(0)
    mu = s / len(X); sd = np.sqrt(np.maximum(s2 / len(X) - mu * mu, 0))
    return mu.astype(np.float32), (sd + 1e-3).astype(np.float32)


def addestra(X, Y, A0, Xv, Yv, cpv, epoche, seme=0, pesi_iniziali=None, lr=1e-3, nascosti=(1024, 1024, 512), lam=0.1):
    """come addestra.addestra_rete (MLP + collegamento lineare, uscita normalizzata, errore sulle
    accelerazioni articolari), ma con dati a 16 bit normalizzati a blocchi e partenza opzionale da
    una rete già addestrata."""
    import torch
    torch.manual_seed(seme); torch.set_num_threads(4)
    if pesi_iniziali is not None:
        mu, sd, mu_y, sd_y = (pesi_iniziali[k] for k in ('mu', 'sd', 'mu_y', 'sd_y'))
    else:
        mu, sd = statistiche(X); mu_y, sd_y = statistiche(Y)
    T = A0.T @ A0; T = T / (np.trace(T) / len(T)); T_t = torch.tensor(T, dtype=torch.float32)
    sdy_t = torch.tensor(sd_y); muy_t = torch.tensor(mu_y)
    dims = [X.shape[1], *nascosti, Y.shape[1]]
    strati = []
    for i in range(len(dims) - 1):
        strati.append(torch.nn.Linear(dims[i], dims[i + 1]))
        if i < len(dims) - 2:
            strati.append(torch.nn.ReLU())
    net = torch.nn.Sequential(*strati); lin = torch.nn.Linear(X.shape[1], Y.shape[1])
    if pesi_iniziali is not None:
        k = 0
        for s_ in net:
            if isinstance(s_, torch.nn.Linear):
                s_.weight.data = torch.tensor(pesi_iniziali[f'W{k}'].T.copy()); s_.bias.data = torch.tensor(pesi_iniziali[f'b{k}'].copy()); k += 1
        lin.weight.data = torch.tensor(pesi_iniziali['Wl'].T.copy()); lin.bias.data = torch.tensor(pesi_iniziali['bl'].copy())
    else:
        torch.nn.init.zeros_(lin.weight); torch.nn.init.zeros_(lin.bias)
    par = list(net.parameters()) + list(lin.parameters())
    opt = torch.optim.AdamW(par, lr=lr, weight_decay=1e-5)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epoche)
    mu_t = torch.tensor(mu); sd_t = torch.tensor(sd)
    n = len(X); B = 1024
    for ep in range(epoche):
        perm = np.random.default_rng(seme * 1000 + ep).permutation(n)
        for i in range(0, n, B):
            b = np.sort(perm[i:i + B])
            xb = (torch.from_numpy(X[b].astype(np.float32)) - mu_t) / sd_t
            yb = (torch.from_numpy(Y[b].astype(np.float32)) - muy_t) / sdy_t
            D_ = (net(xb) + lin(xb) - yb) * sdy_t
            loss = lam * (D_ ** 2).mean() + ((D_ @ T_t) * D_).sum(1).mean() / D_.shape[1]
            opt.zero_grad(); loss.backward(); opt.step()
        sched.step()
    pesi = dict(mu=mu, sd=sd, mu_y=mu_y, sd_y=sd_y, n_muscoli=np.array(Y.shape[1]),
                Wl=lin.weight.detach().numpy().T.copy(), bl=lin.bias.detach().numpy().copy())
    k = 0
    for s_ in net:
        if isinstance(s_, torch.nn.Linear):
            pesi[f'W{k}'] = s_.weight.detach().numpy().T.copy(); pesi[f'b{k}'] = s_.bias.detach().numpy().copy(); k += 1
    return pesi, misura(pesi, A0, Xv, Yv, cpv)


def misura(pesi, A0, Xv, Yv, cp):
    r = AD.Rete(pesi)
    out = np.stack([r(x) for x in Xv.astype(np.float32)])
    Yv = Yv.astype(np.float32)
    e = ((out - Yv) ** 2).sum(); v = ((Yv - Yv.mean(0)) ** 2).sum()
    dS = (out[cp[:, 1]] - out[cp[:, 0]]) @ A0.T; dT = (Yv[cp[:, 1]] - Yv[cp[:, 0]]) @ A0.T
    cos = (dS * dT).sum(1) / (np.linalg.norm(dS, axis=1) * np.linalg.norm(dT, axis=1) + 1e-9)
    return dict(r2=round(float(1 - e / v), 4), errore_medio_attivazione=round(float(np.abs(out - Yv).mean()), 4),
                errore_accelerazione_pesato=round(float(np.linalg.norm((out - Yv) @ A0.T, axis=1).mean()), 2),
                correzione_coseno=round(float(cos.mean()), 3),
                correzione_ampiezza=round(float((np.linalg.norm(dS, axis=1) / (np.linalg.norm(dT, axis=1) + 1e-9)).mean()), 3))


def main():
    xml, out = sys.argv[1], sys.argv[2]
    proc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    iniziali = sys.argv[4] if len(sys.argv) > 4 else None
    fr = os.path.join(out, 'frammenti'); os.makedirs(fr, exist_ok=True)
    rap_f = os.path.join(out, 'rapporto_grande.json')
    rap = json.load(open(rap_f)) if os.path.exists(rap_f) else dict(giri=[])
    salva = lambda: json.dump(rap, open(rap_f, 'w'), indent=1, ensure_ascii=False, default=float)
    A0 = AD.matrice_accelerazioni(xml, 'inerzia')
    t0 = time.time()
    # dati di partenza (es. quelli dell'addestramento precedente, stesso maestro e stessi riflessi)
    if iniziali and not os.path.exists(os.path.join(fr, '000_iniziali.json')):
        z = np.load(iniziali)
        for i in range(0, len(z['X']), 50000):
            salva_frammento(fr, f'000_iniziali_{i // 50000:02d}', z['X'][i:i + 50000], z['Y'][i:i + 50000], {})
        json.dump(dict(campioni=int(len(z['X']))), open(os.path.join(fr, '000_iniziali.json'), 'w'))
        del z
    v = np.load(os.path.join(os.path.dirname(iniziali) if iniziali else out, 'dati_test_maestro.npz'))
    Xv, Yv, cpv = v['X'], v['Y'], v['coppie']
    tr = AD.episodi_addestramento() + episodi_extra(); ex = episodi_extra(); te = AD.episodi_test()
    nome_ep = lambda e: e['nome'] + ('+' + e['combina'][0] if 'combina' in e else '')
    with Pool(proc) as pool:
        # 1. nuove dimostrazioni: episodi extra, con 3 stati perturbati per passo, e fuori strada
        lav = [(fr, f'010_dimo_{i:03d}', xml, e, None, 1.0, 20000 + i, dict(perturba=PERTURBA_NUOVI)) for i, e in enumerate(ex)]
        lav += [(fr, f'011_fuori_{i:03d}', xml, e, None, 1.0, 21000 + i, dict(rumore=AD.RUMORE_OU[0], rumore_tau=AD.RUMORE_OU[1]))
                for i, e in enumerate(ex)]
        met = dict(pool.imap_unordered(lavoro_su_disco, lav))
        rap['nuove_dimostrazioni'] = AD.riassunto([v_ for k_, v_ in met.items() if '_dimo_' in k_])
        rap['nuove_fuori_strada'] = AD.riassunto([v_ for k_, v_ in met.items() if '_fuori_' in k_])
        print('nuove dimostrazioni', rap['nuove_dimostrazioni'], f'{time.time() - t0:.0f}s', flush=True)
        # 2. clonazione su tutto
        rete_f = lambda g: os.path.join(out, f'rete_grande_giro{g}.npz')
        if not os.path.exists(rete_f(0)):
            X, Y = carica_tutto(fr)
            pesi, mis = addestra(X, Y, A0, Xv, Yv, cpv, epoche=30)
            del X, Y
            np.savez_compressed(rete_f(0), **pesi)
            rap['giri'] = [dict(giro=0, misure=mis)]; salva()
            print('clonazione', mis, f'{time.time() - t0:.0f}s', flush=True)
        pesi = dict(np.load(rete_f(0)))
        # 3. DAgger
        for giro, beta in enumerate(BETA, 1):
            if os.path.exists(rete_f(giro)):
                pesi = dict(np.load(rete_f(giro))); continue
            lav = [(fr, f'1{giro:02d}_dagger_{i:03d}', xml, e, pesi, beta, 100000 * giro + i, dict(perturba=PERTURBA_DAGGER))
                   for i, e in enumerate(tr)]
            met = [v_ for _, v_ in pool.imap_unordered(lavoro_su_disco, lav)]
            prova = AD.riassunto(met)
            prova['durata_media_s'] = round(float(np.mean([m_['durata'] for m_ in met])), 2)
            X, Y = carica_tutto(fr)
            pesi, mis = addestra(X, Y, A0, Xv, Yv, cpv, epoche=EPOCHE_RIFINITURA, seme=giro, pesi_iniziali=pesi, lr=3e-4)
            n = len(X); del X, Y
            np.savez_compressed(rete_f(giro), **pesi)
            rap['giri'].append(dict(giro=giro, beta=beta, campioni=n, misure=mis, prova_in_anello=prova)); salva()
            print('DAgger', giro, n, prova, mis, f'{time.time() - t0:.0f}s', flush=True)
        # 4. addestramento finale lungo, da zero, su tutto
        fin = os.path.join(out, 'rete_motoria_joi.npz')
        if not os.path.exists(fin):
            X, Y = carica_tutto(fr)
            pesi, mis = addestra(X, Y, A0, Xv, Yv, cpv, epoche=EPOCHE_FINALI, seme=99)
            rap['finale'] = dict(campioni=len(X), misure=mis); del X, Y
            np.savez_compressed(fin, **pesi); salva()
            print('finale', rap['finale'], f'{time.time() - t0:.0f}s', flush=True)
        pesi = dict(np.load(fin))
        # 5. test cieco: la rete da sola (e l'ultima rete DAgger per confronto)
        for nome_r, p_ in (('finale', pesi), ('dagger', dict(np.load(rete_f(len(BETA)))))):
            ris = pool.map(AD._lavoro, [(xml, e, p_, 0.0, 5000 + i, dict(raccogli=False)) for i, e in enumerate(te)])
            met = [r[2] for r in ris]
            for mt in met:
                mt.pop('coppie', None)
            gruppi = {}
            for e, mt in zip(te, met):
                gruppi.setdefault(e['gruppo'], []).append(mt)
            rap[f'test_{nome_r}'] = dict(totale=AD.riassunto(met), **{g: AD.riassunto(v_) for g, v_ in gruppi.items()},
                                         dettaglio=[dict(nome=nome_ep(e), **mt) for e, mt in zip(te, met)])
            print('TEST', nome_r, rap[f'test_{nome_r}']['totale'],
                  [round(m_['durata'], 2) for m_ in met], flush=True)
            salva()
    rap['tempo_s'] = round(time.time() - t0); salva()


if __name__ == '__main__':
    main()
