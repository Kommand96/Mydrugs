# Joi MATRIX — test cieco del sistema motorio integrato (maestro dentro Joi).
#
# Gli stessi 17 episodi mai visti del test della rete (addestra.episodi_test): 8 movimenti con
# parametri nuovi, 3 movimenti composti, 6 spinte da 60-110 N. Soli muscoli e riflessi.
#
# uso: OMP_NUM_THREADS=1 python prova_integrata.py corpo/joi_corpo.xml rete.npz uscita.json [processi] [config,...]
import sys, os, json, time
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('OMP_NUM_THREADS', '1')

DURATA = 4.0
CONFIG = {
    'maestro_veloce_100Hz': dict(ogni=1, rete=False),
    'maestro_veloce_100Hz_4iter': dict(ogni=1, rete=False, iter=4),
    'maestro_veloce_100Hz_6iter': dict(ogni=1, rete=False, iter=6),
    'maestro_50Hz_rete': dict(ogni=2, rete=True),
    'maestro_50Hz_ripeti': dict(ogni=2, rete=False),
    'maestro_33Hz_rete': dict(ogni=3, rete=True),
    'maestro_33Hz_ripeti': dict(ogni=3, rete=False),
    'parallelo_predizione_esatta': dict(parallelo=0.002),
    'parallelo_predizione_5ms': dict(parallelo=0.005),
}


def _uno(arg):
    import cmc as C, movimenti as M, dati_cmc as D, addestra as A, motore_joi as J
    xml, rete_f, nome_cfg, i = arg
    cfg = CONFIG[nome_cfg]
    ep = A.episodi_test()[i]
    sp = None
    if 'spinta' in ep:
        sp = D.spinta_casuale(np.random.default_rng(ep['spinta']['seme']), t0=1.0, forza=ep['spinta']['forza'])
    if 'parallelo' in cfg:
        r = J.prova_in_parallelo(xml, A.LIMITI, ep, DURATA, sp, passo_predizione=cfg['parallelo'], processo=False)
    else:
        m = C.modello_cmc(xml, **A.LIMITI)
        rif = D.riferimento(m, M.Cinematica(m), ep['nome'], ep['p'], DURATA, combina=ep.get('combina'))
        pesi = dict(np.load(rete_f)) if cfg['rete'] else None
        s = J.SistemaMotorio(m, pesi, ogni=cfg['ogni'], iterazioni_max=cfg.get('iter', 30))
        r = J.prova(m, s, rif, DURATA, sp)
        st = s.cmc.statistiche
        r['iterazioni_medie'] = st['iterazioni'] / max(1, st['passi'])
    nome = ep['nome'] + ('+' + ep['combina'][0] if ep.get('combina') else '')
    return nome_cfg, i, dict(nome=nome, gruppo=ep['gruppo'], **r)


def main():
    xml, rete_f, uscita = sys.argv[1:4]
    proc = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    scelte = sys.argv[5].split(',') if len(sys.argv) > 5 else list(CONFIG)
    import addestra as A
    n = len(A.episodi_test())
    rapporto = json.load(open(uscita)) if os.path.exists(uscita) else {}
    lavori = [(xml, rete_f, c, i) for c in scelte for i in range(n)
              if not (c in rapporto and str(i) in rapporto[c].get('episodi', {}))]
    t0 = time.time()
    with Pool(proc) as pool:
        for c, i, r in pool.imap_unordered(_uno, lavori):
            rapporto.setdefault(c, dict(episodi={}))['episodi'][str(i)] = r
            json.dump(rapporto, open(uscita, 'w'), indent=1)
            print(f"{c:30s} {i:2d} {r['nome']:24s} {'CADE' if r['caduta'] else 'ok  '} "
                  f"{r['durata']:.2f}s {r['errore_rms_gradi']:.2f}° {time.time() - t0:.0f}s", flush=True)
    for c in scelte:
        ep = rapporto[c]['episodi']
        tot = dict(episodi=len(ep), cadute=sum(e['caduta'] for e in ep.values()),
                   errore_mediano_gradi=float(np.median([e['errore_rms_gradi'] for e in ep.values()])),
                   durata_media_s=float(np.mean([e['durata'] for e in ep.values()])))
        for g in ('parametri nuovi', 'composti', 'spinte'):
            sel = [e for e in ep.values() if e['gruppo'] == g]
            tot[g] = f"{sum(e['caduta'] for e in sel)}/{len(sel)} cadute"
        rapporto[c]['totale'] = tot
        print(c, tot)
    json.dump(rapporto, open(uscita, 'w'), indent=1)


if __name__ == '__main__':
    main()
