# Joi MATRIX — esporta per il motore in C (nativo e WebAssembly):
#   joi_cmc.mjb        il corpo con gli attuatori del CMC (residui e riserve quasi nulli, come nel test)
#   parametri.bin      indici e pesi del maestro, riflessi
#   episodio_XX.bin    i 17 episodi del test cieco: traiettoria di riferimento (campioni grezzi,
#                      il C interpola come movimenti.Riferimento) e spinta
#   episodi.json       nomi e gruppi
# Formato: sequenza di float64 little-endian (gli interi sono scritti come float64).
#
# uso: python strumenti/esporta_motore_c.py corpo/joi_corpo.xml motore_c/dati
import sys, os, json
import numpy as np
import mujoco

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'matrix'))
import cmc as C, movimenti as M, dati_cmc as D, addestra as A, cmc_veloce as V, motore_joi as J

VERSIONE = 1


def scrivi(f, *parti):
    for p in parti:
        np.asarray(p, dtype='<f8').ravel().tofile(f)


def main():
    xml, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    m = C.modello_cmc(xml, **A.LIMITI)
    mujoco.mj_saveModel(m, os.path.join(out, 'joi_cmc.mjb'), None)
    cm = V.CMCVeloce(m)
    rf = J.RF.Riflessi(m, cm.muscoli, **J.RIFLESSI)
    with open(os.path.join(out, 'parametri.bin'), 'wb') as f:
        scrivi(f, [VERSIONE, m.nq, m.nv, m.nu, m.na])
        for idx in (cm.muscoli, cm.residui, cm.riserve, cm.trk):
            scrivi(f, [len(idx)], idx)
        scrivi(f, [len(cm.W)], cm.W)
        scrivi(f, [cm.kp, cm.kv, cm.dt, cm.w_trk, cm.w_base, cm.w_scarto])
        scrivi(f, [rf.k_l, rf.k_v, rf.n_rit], rf.L0)
        scrivi(f, [m.body('pelvis').id, m.body('torso').id, J.ALTEZZA_CADUTA,
                   int(round(cm.dt / m.opt.timestep)), A.DURATA])
    cin = M.Cinematica(m)
    indice = []
    for i, ep in enumerate(A.episodi_test()):
        rif = D.riferimento(m, cin, ep['nome'], ep['p'], A.DURATA, combina=ep.get('combina'))
        sp = [0, 0, 0, 0, 0, 0]
        if 'spinta' in ep:
            s = D.spinta_casuale(np.random.default_rng(ep['spinta']['seme']), t0=1.0, forza=ep['spinta']['forza'])
            ds = s.descrizione
            ang = np.radians(ds['direzione_gradi'])
            sp = [1, ds['t0'], 0.12, ds['forza_N'] * np.cos(ang), ds['forza_N'] * np.sin(ang), 0.0]
        with open(os.path.join(out, f'episodio_{i:02d}.bin'), 'wb') as f:
            scrivi(f, [len(rif.T), rif.dt], rif.Q, rif.QD, rif.QDD, sp)
        indice.append(dict(i=i, nome=ep['nome'] + ('+' + ep['combina'][0] if ep.get('combina') else ''),
                           gruppo=ep['gruppo'], campioni=len(rif.T)))
    json.dump(indice, open(os.path.join(out, 'episodi.json'), 'w'), indent=1)
    print('esportati', len(indice), 'episodi; nq nv nu', m.nq, m.nv, m.nu,
          'muscoli', len(cm.muscoli), 'trk', len(cm.trk))


if __name__ == '__main__':
    main()
