# Joi MATRIX — dati del corpo per la pagina HTML (Joi 6.5).
# La simulazione nella pagina usa il corpo completo, joi_cmc.mjb (lo stesso del test cieco, compilato da
# corpo/joi_corpo.xml con mesh, texture e skin, più gli attuatori del maestro CMC). Da quel modello si ricava:
#   pelle_pagina.json   le due «skin» di MuJoCo (corpo e capelli): vertici, facce, coordinate texture, ossa
#                       (corpo, posa di legame) e pesi, per deformarle nella pagina come mjv_updateActiveSkin;
#                       i nomi dei corpi e degli attuatori.
#   posa_qpos0.json     xpos e xquat in qpos0, per verificare la deformazione nella pagina.
# uso: python strumenti/esporta_pagina_corpo.py motore_c/dati/joi_cmc.mjb uscita
import sys, os, json
import mujoco


def main():
    mjb, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    m = mujoco.MjModel.from_binary_path(mjb)
    pelli = []
    for s in range(m.nskin):
        va, vn = m.skin_vertadr[s], m.skin_vertnum[s]
        fa, fn = m.skin_faceadr[s], m.skin_facenum[s]
        ba, bn = m.skin_boneadr[s], m.skin_bonenum[s]
        ta = m.skin_texcoordadr[s]
        ossa = []
        for b in range(ba, ba + bn):
            a0, n0 = m.skin_bonevertadr[b], m.skin_bonevertnum[b]
            ossa.append(dict(corpo=int(m.skin_bonebodyid[b]), pos=m.skin_bonebindpos[b].round(7).tolist(),
                             quat=m.skin_bonebindquat[b].round(8).tolist(),
                             vert=m.skin_bonevertid[a0:a0 + n0].tolist(),
                             peso=m.skin_bonevertweight[a0:a0 + n0].round(6).tolist()))
        pelli.append(dict(nome=m.skin(s).name, gonfia=float(m.skin_inflate[s]),
                          vert=m.skin_vert[va:va + vn].ravel().round(6).tolist(),
                          uv=(m.skin_texcoord[ta:ta + vn].ravel().round(6).tolist() if ta >= 0 else []),
                          facce=m.skin_face[fa:fa + fn].ravel().tolist(), ossa=ossa))
    json.dump(dict(pelli=pelli, corpi=[m.body(i).name for i in range(m.nbody)],
                   attuatori=[m.actuator(i).name for i in range(m.nu)]),
              open(os.path.join(out, 'pelle_pagina.json'), 'w'), separators=(',', ':'))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    json.dump(dict(xpos=d.xpos.round(7).tolist(), xquat=d.xquat.round(8).tolist()),
              open(os.path.join(out, 'posa_qpos0.json'), 'w'))
    print('pelli:', [(p['nome'], len(p['vert']) // 3, len(p['facce']) // 3, len(p['ossa'])) for p in pelli])


if __name__ == '__main__':
    main()
