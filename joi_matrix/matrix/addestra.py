# Joi MATRIX — addestramento supervisionato della rete motoria di Joi dal maestro CMC.
#
#   1. dimostrazioni: il CMC esegue i movimenti di addestramento (e resiste a spinte casuali).
#      Ad ogni passo il maestro etichetta anche 2 stati spinti fuori traiettoria (velocità, posizioni
#      di tronco e braccia, attivazioni): sono gli esempi di "come si corregge", che mancavano.
#      Altre esecuzioni hanno rumore correlato nel tempo e portano il corpo davvero fuori strada;
#   2. clonazione: la rete impara attivazioni = f(propriocezione, intenzione). L'errore si misura
#      sulle accelerazioni articolari che produce (come il costo del CMC), non muscolo per muscolo;
#   3. DAgger (Ross et al. 2011): la rete guida il corpo, il CMC etichetta gli stati che la rete
#      visita davvero, i dati si sommano e la rete si riaddestra (4 giri);
#   4. test cieco: movimenti con parametri mai visti, movimenti composti mai visti e spinte più
#      forti, eseguiti dalla sola rete in anello chiuso.
# Il midollo spinale (riflessi.py) aggiunge i riflessi da stiramento sia al maestro sia alla rete.
#
# uso: OMP_NUM_THREADS=1 python addestra.py corpo/joi_corpo.xml cartella_uscita [processi]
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
RUMORE_OU = (0.012, 0.1)   # rumore correlato (σ, costante di tempo in s) delle esecuzioni "fuori strada"
PERTURBA = 2               # etichette in stati perturbati per ogni passo delle dimostrazioni
# riflessi da stiramento: guadagni moderati con il ritardo spinale di 20 ms (con 50 e 2 il maestro
# stesso diventa instabile; con 3 e 0,1 non lo disturba: 0,34° in piedi)
RIFLESSI = dict(k_l=3.0, k_v=0.1, ritardo=0.02)


def episodi_addestramento():
    ep = []
    for nome, (a, T) in BASE.items():
        for fa in (0.45, 0.65, 1.0):                    # il test usa 0,75 e 0,85: mai visti
            for ft in (1.0, 0.8, 0.7):
                ep.append(dict(nome=nome, p=dict(ampiezza=a * fa, periodo=T * ft)))
    for s in range(12):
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
        lin = h @ p['Wl'] + p['bl'] if 'Wl' in p else 0.0    # collegamento lineare diretto
        k = 0
        while f'W{k}' in p:
            h = h @ p[f'W{k}'] + p[f'b{k}']
            if f'W{k + 1}' in p:
                h = np.maximum(h, 0)
            k += 1
        h = h + lin
        if 'mu_y' in p:                                          # uscita lineare normalizzata
            return np.clip(h * p['sd_y'] + p['mu_y'], 0, 1)
        return 1 / (1 + np.exp(-np.clip(h, -30, 30)))           # versione precedente (sigmoide)


def _lavoro(arg):
    import cmc as C, movimenti as M, dati_cmc as D, riflessi as RF
    xml, ep, pesi, beta, seme = arg[:5]
    opz = arg[5] if len(arg) > 5 else {}
    m = C.modello_cmc(xml, **LIMITI)
    cin = M.Cinematica(m)
    rif = D.riferimento(m, cin, ep['nome'], ep['p'], DURATA, combina=ep.get('combina'))
    rng = np.random.default_rng(seme)
    sp = None
    if 'spinta' in ep:
        r2 = np.random.default_rng(ep['spinta']['seme'])
        sp = D.spinta_casuale(r2, t0=1.0, forza=ep['spinta']['forza'])
    pol = None if pesi is None else Rete(pesi)
    cmc = C.CMC(m)
    rf = RF.Riflessi(m, cmc.muscoli, **RIFLESSI) if RIFLESSI else None
    X, Y, met = D.esegui(m, cmc, rif, DURATA, politica=pol, beta=beta, spinta=sp, rng=rng, riflessi=rf, **opz)
    if met['caduta'] and len(X) > 60:              # gli ultimi 0,3 s prima di una caduta: stati già persi
        tagliati = len(X) - 60
        met['coppie'] = [c for c in met['coppie'] if c[1] < tagliati]
        X, Y = X[:tagliati], Y[:tagliati]
    if sp is not None:
        met['spinta'] = sp.descrizione
    return X, Y, met


def matrice_accelerazioni(xml, pesi='uniforme'):
    """A0: dalle attivazioni alle accelerazioni articolari nella posa in piedi. Serve a misurare
    l'errore della rete dove conta. pesi='inerzia' pesa come il costo del CMC (√M_ii): per la rete
    però sbagliare l'accelerazione del polso costava 3600 volte meno che quella del tronco, e la
    rete ne approfittava con un errore costante che faceva derivare il polso e poi tutto il braccio.
    pesi='uniforme': ogni accelerazione angolare conta uguale (conta l'angolo, non la massa)."""
    import mujoco
    import cmc as C
    m = C.modello_cmc(xml, **LIMITI); cm = C.CMC(m)
    d = mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m, d, 0); mujoco.mj_forward(m, d)
    S, _, _ = cm.sensibilita(d); g, _ = cm.muscoli_lineari(d)
    R = np.zeros((m.nu, m.nv))
    mujoco.mju_sparse2dense(R, d.actuator_moment, d.moment_rownnz, d.moment_rowadr, d.moment_colind)
    Mf = np.zeros((m.nv, m.nv)); mujoco.mj_fullM(m, d, Mf)
    wq = np.sqrt(np.diag(Mf))[cm.trk]; wq = np.maximum(wq, 0.1 * np.median(wq))
    if pesi == 'uniforme':
        wq = np.ones(len(cm.trk))
    return ((S @ (R[cm.muscoli].T * g[None, :]))[cm.trk] * wq[:, None]).astype(np.float32)


def unisci(ris):
    """concatena i risultati dei lavori e porta le coppie base/perturbato a indici globali."""
    X, Y, cp, n = [], [], [], 0
    for r in ris:
        X.append(r[0]); Y.append(r[1])
        cp += [(a + n, b + n) for a, b in r[2].pop('coppie', [])]
        n += len(r[0])
    return np.concatenate(X), np.concatenate(Y), np.array(cp, dtype=np.int64).reshape(-1, 2)


def addestra_rete(X, Y, n_muscoli, epoche=40, nascosti=(1024, 1024, 512), seme=0, Xv=None, Yv=None,
                  A0=None, coppie_v=None, lam=0.1):
    """MLP con collegamento lineare diretto (la correzione degli errori è quasi lineare) e uscita
    lineare sulle attivazioni normalizzate per muscolo (con una sigmoide le attivazioni piccole, il
    caso più comune, avevano gradiente ~100 volte minore).
    Errore: Δaᵀ T Δa + λ·|Δa|², con T = A0ᵀA0 normalizzata. Conta l'effetto sulle accelerazioni
    articolari, cioè quello che il corpo sente; il termine λ tiene a bada lo spazio nullo (le
    co-contrazioni che non muovono nulla)."""
    import torch
    torch.manual_seed(seme); torch.set_num_threads(4)
    mu = X.mean(0); sd = X.std(0) + 1e-3
    mu_y = Y.mean(0); sd_y = Y.std(0) + 1e-3
    Xt = torch.tensor((X - mu) / sd, dtype=torch.float32); Yt = torch.tensor((Y - mu_y) / sd_y, dtype=torch.float32)
    sdy_t = torch.tensor(sd_y, dtype=torch.float32)
    if A0 is not None:
        T = A0.T @ A0; T = T / (np.trace(T) / len(T))
        T_t = torch.tensor(T, dtype=torch.float32)
    dims = [X.shape[1], *nascosti, Y.shape[1]]
    strati = []
    for i in range(len(dims) - 1):
        strati.append(torch.nn.Linear(dims[i], dims[i + 1]))
        if i < len(dims) - 2:
            strati.append(torch.nn.ReLU())
    net = torch.nn.Sequential(*strati)
    lin = torch.nn.Linear(X.shape[1], Y.shape[1])
    torch.nn.init.zeros_(lin.weight); torch.nn.init.zeros_(lin.bias)
    par = list(net.parameters()) + list(lin.parameters())
    opt = torch.optim.AdamW(par, lr=1e-3, weight_decay=1e-5)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epoche)
    n = len(Xt)
    for ep in range(epoche):
        perm = torch.randperm(n)
        for i in range(0, n, 512):
            b = perm[i:i + 512]
            xb = Xt[b]
            D_ = (net(xb) + lin(xb) - Yt[b]) * sdy_t            # errore in unità di attivazione
            loss = (D_ ** 2).mean() * (lam if A0 is not None else 1.0)
            if A0 is not None:
                loss = loss + ((D_ @ T_t) * D_).sum(1).mean() / D_.shape[1]
            opt.zero_grad(); loss.backward(); opt.step()
        sched.step()

    def predici(Xa):
        out = []
        with torch.no_grad():
            for i in range(0, len(Xa), 8192):
                xb = torch.tensor((Xa[i:i + 8192] - mu) / sd, dtype=torch.float32)
                out.append((net(xb) + lin(xb)).numpy())
        return np.clip(np.concatenate(out) * sd_y + mu_y, 0, 1)

    def misura(Xa, Ya, cp=None):
        out = predici(Xa)
        e = ((out - Ya) ** 2).sum(); v = ((Ya - Ya.mean(0)) ** 2).sum()
        r = dict(r2=round(float(1 - e / max(v, 1e-12)), 4),
                 errore_medio_attivazione=round(float(np.abs(out - Ya).mean()), 4))
        if A0 is not None:
            r['errore_accelerazione_pesato'] = round(float(np.linalg.norm((out - Ya) @ A0.T, axis=1).mean()), 2)
        if A0 is not None and cp is not None and len(cp):
            # la correzione: risposta della rete a uno stato perturbato contro quella del maestro
            dS = (out[cp[:, 1]] - out[cp[:, 0]]) @ A0.T; dT = (Ya[cp[:, 1]] - Ya[cp[:, 0]]) @ A0.T
            cos = (dS * dT).sum(1) / (np.linalg.norm(dS, axis=1) * np.linalg.norm(dT, axis=1) + 1e-9)
            r['correzione_coseno'] = round(float(cos.mean()), 3)
            r['correzione_ampiezza'] = round(float((np.linalg.norm(dS, axis=1) / (np.linalg.norm(dT, axis=1) + 1e-9)).mean()), 3)
        return r
    idx = np.random.default_rng(0).choice(len(X), min(len(X), 50000), replace=False)
    err = dict(addestramento=misura(X[idx], Y[idx]))
    if Xv is not None:
        err['convalida'] = misura(Xv, Yv, coppie_v)
    pesi = dict(mu=mu, sd=sd, mu_y=mu_y, sd_y=sd_y, n_muscoli=np.array(n_muscoli),
                Wl=lin.weight.detach().numpy().T.copy(), bl=lin.bias.detach().numpy().copy())
    k = 0
    for s_ in net:
        if isinstance(s_, torch.nn.Linear):
            pesi[f'W{k}'] = s_.weight.detach().numpy().T.copy(); pesi[f'b{k}'] = s_.bias.detach().numpy().copy(); k += 1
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
    A0 = matrice_accelerazioni(xml)
    tr, te = episodi_addestramento(), episodi_test()
    rapporto = dict(episodi_addestramento=len(tr), episodi_test=len(te), durata_episodio_s=DURATA,
                    limiti_maestro=LIMITI, rumore_dart=RUMORE_DART, rumore_ou=RUMORE_OU, perturbazioni=PERTURBA,
                    riflessi=RIFLESSI, peso_sforzo_muscolare=float(C.CMC(m).W[0]))
    nome_ep = lambda e: e['nome'] + ('+' + e['combina'][0] if 'combina' in e else '')
    t0 = time.time()
    salva = lambda: json.dump(rapporto, open(os.path.join(out, 'rapporto_parziale.json'), 'w'), indent=1,
                              ensure_ascii=False, default=float)
    with Pool(proc) as pool:
        # 1. dimostrazioni del maestro: pulite con stati perturbati, poi "fuori strada" (rumore correlato)
        ris = pool.map(_lavoro, [(xml, e, None, 1.0, i, dict(perturba=PERTURBA)) for i, e in enumerate(tr)]
                       + [(xml, e, None, 1.0, 500 + i, dict(rumore=RUMORE_OU[0], rumore_tau=RUMORE_OU[1]))
                          for i, e in enumerate(tr)])
        rapporto['maestro_addestramento'] = riassunto([r[2] for r in ris[:len(tr)]])
        rapporto['maestro_fuori_strada'] = riassunto([r[2] for r in ris[len(tr):]])
        X, Y, _ = unisci(ris)
        np.savez_compressed(os.path.join(out, 'dati_dimostrazioni.npz'), X=X, Y=Y)
        print('dimostrazioni', X.shape, rapporto['maestro_addestramento'], rapporto['maestro_fuori_strada'],
              f'{time.time() - t0:.0f}s', flush=True)
        ris_te = pool.map(_lavoro, [(xml, e, None, 1.0, i, dict(perturba=1)) for i, e in enumerate(te)])
        rapporto['maestro_test'] = riassunto([r[2] for r in ris_te])
        Xv, Yv, cpv = unisci(ris_te)
        rapporto['maestro_test_dettaglio'] = [dict(nome=nome_ep(e), **r[2]) for e, r in zip(te, ris_te)]
        np.savez_compressed(os.path.join(out, 'dati_test_maestro.npz'), X=Xv, Y=Yv, coppie=cpv)
        print('maestro sul test', rapporto['maestro_test'], flush=True)
        # 2. clonazione del comportamento
        pesi, err = addestra_rete(X, Y, nm, Xv=Xv, Yv=Yv, A0=A0, coppie_v=cpv)
        rapporto['giri'] = [dict(giro=0, campioni=len(X), misure=err)]
        print('clonazione', err, f'{time.time() - t0:.0f}s', flush=True); salva()
        # 3. DAgger (anche qui il maestro etichetta uno stato perturbato per passo)
        for giro, beta in enumerate((0.5, 0.25, 0.0, 0.0), 1):
            ris = pool.map(_lavoro, [(xml, e, pesi, beta, 1000 * giro + i, dict(perturba=1)) for i, e in enumerate(tr)])
            prova = riassunto([r[2] for r in ris])
            Xn, Yn, _ = unisci(ris)
            X = np.concatenate([X, Xn]); Y = np.concatenate([Y, Yn]); del Xn, Yn
            np.savez_compressed(os.path.join(out, 'dati_dagger.npz'), X=X, Y=Y)
            pesi, err = addestra_rete(X, Y, nm, seme=giro, Xv=Xv, Yv=Yv, A0=A0, coppie_v=cpv)
            np.savez_compressed(os.path.join(out, f'rete_giro{giro}.npz'), **pesi)
            rapporto['giri'].append(dict(giro=giro, beta=beta, campioni=len(X), misure=err,
                                         prova_in_anello_su_addestramento=prova))
            print('DAgger', giro, len(X), prova, err, f'{time.time() - t0:.0f}s', flush=True); salva()
        # 4. test cieco: la rete da sola
        ris = pool.map(_lavoro, [(xml, e, pesi, 0.0, 5000 + i, dict(raccogli=False)) for i, e in enumerate(te)])
        met = [r[2] for r in ris]
        for mt in met:
            mt.pop('coppie', None)
        gruppi = {}
        for e, mt in zip(te, met):
            gruppi.setdefault(e['gruppo'], []).append(mt)
        rapporto['test_rete'] = dict(totale=riassunto(met), **{g: riassunto(v) for g, v in gruppi.items()},
                                     dettaglio=[dict(nome=nome_ep(e), **mt) for e, mt in zip(te, met)])
        print('TEST rete', rapporto['test_rete']['totale'], flush=True)
    rapporto['tempo_s'] = round(time.time() - t0)
    np.savez_compressed(os.path.join(out, 'rete_motoria_joi.npz'), **pesi)
    json.dump(rapporto, open(os.path.join(out, 'rapporto_addestramento.json'), 'w'), indent=1, ensure_ascii=False,
              default=float)
    print(json.dumps({k: v for k, v in rapporto.items() if not k.startswith('test_')}, indent=1, default=float))


if __name__ == '__main__':
    main()
