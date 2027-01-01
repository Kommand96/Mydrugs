# Joi MATRIX — fili (capelli, sopracciglia, ciglia) dalla scena Blender per la pagina WebGL2.
#
# Apre joi_aspetto.blend (scritto da aspetto_blender.py), legge le curve 'Capelli', 'Sopracciglia'
# e 'Ciglia' (posizioni e raggio per punto) e le scrive in pagina/dati/fili.bin (uint16 quantizzati
# nel riquadro di ogni oggetto) con l'indice in pagina/dati/fili.json.
# Per ogni materiale misura in Cycles il colore medio sotto un cielo bianco uniforme (lo stesso
# metodo di colore_medio_capelli in aspetto_blender.py): la pagina tara su questo valore la
# riflessione diffusa del suo modello dei fili (Kajiya-Kay), che non è il modello di Cycles.
# Uso: python esporta_fili.py joi_aspetto.blend PAGINA_DIR   (con il modulo bpy)
import sys, os, json, math
import numpy as np
import bpy

BLEND, PAG = sys.argv[1], sys.argv[2]
DATI = os.path.join(PAG, 'dati'); os.makedirs(DATI, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)


# direzioni verso il sole per la taratura (fili lungo y, vista da +z): zenit 20/45/70°, azimut
# di traverso (x) e lungo il filo (+y, -y)
SOLI = [(math.sin(math.radians(t)) * math.cos(math.radians(f)), math.sin(math.radians(t)) * math.sin(math.radians(f)),
         math.cos(math.radians(t))) for t in (20, 45, 70) for f in (0, 90, 270)]
# modello della pagina (Kajiya-Kay con lobo R e lobo TRT spostati): L = kd*sin(T,L) + ks1*kk1 + ks2*kk2
SP1, SP2 = -0.05, 0.10


def kk(T, L, V, sh, p):
    a = np.arcsin(np.clip(np.dot(T, L), -1, 1)) + np.arcsin(np.clip(np.dot(T, V), -1, 1)) - 2 * sh
    return max(np.cos(a / 2), 0.0) ** p


def adatta(misure):
    """minimi quadrati non negativi per (kd_rgb, ks1, ks2_rgb), esponenti scelti su una griglia."""
    from scipy.optimize import nnls
    T, V = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    M = np.array(misure)                                  # (direzioni, 3)
    migliore = None
    for p1 in (20, 40, 80, 160):
        for p2 in (5, 10, 20, 40):
            righe, b = [], []
            for d, m in zip(SOLI, M):
                L = np.array(d) / np.linalg.norm(d)
                st = math.sqrt(max(0.0, 1 - np.dot(T, L) ** 2)); k1, k2 = kk(T, L, V, SP1, p1), kk(T, L, V, SP2, p2)
                for c in range(3):
                    r = np.zeros(7); r[c] = st; r[3] = k1; r[4 + c] = k2
                    righe.append(r); b.append(m[c])
            A, b = np.array(righe), np.array(b)
            x, res = nnls(A / b[:, None], np.ones(len(b)))        # errore relativo
            err = np.abs(A @ x / b - 1)
            if migliore is None or err.mean() < migliore[0]:
                migliore = (err.mean(), err.max(), p1, p2, x)
    e, emax, p1, p2, x = migliore
    return dict(kd=x[:3].tolist(), ks1=float(x[3]), ks2=x[4:].tolist(), p1=p1, p2=p2, sp1=SP1, sp2=SP2,
                errore_relativo_medio=float(e), errore_relativo_max=float(emax))


def colore_medio(mat, raggio, sole=None):
    """fili paralleli orizzontali (lungo y), camera ortografica dall'alto; cielo bianco di radianza 1
    oppure (sole = direzione) cielo nero e sole di irradianza 1 W/m² in quella direzione."""
    sc = bpy.data.scenes.new('campione')
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.resolution_x = sc.render.resolution_y = 64
    sc.render.image_settings.file_format = 'OPEN_EXR'
    w = bpy.data.worlds.new('bianco'); sc.world = w
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0 if sole else 1.0
    if sole is not None:
        from mathutils import Vector
        ld = bpy.data.lights.new('sole', 'SUN'); ld.energy = 1.0; ld.angle = 0.02
        lo = bpy.data.objects.new('sole', ld); sc.collection.objects.link(lo)
        lo.rotation_euler = Vector(sole).normalized().to_track_quat('Z', 'Y').to_euler()
    rng = np.random.default_rng(3)
    n = 4000
    pos = np.zeros((n, 8, 3)); xs = rng.uniform(-0.01, 0.01, n); zs = rng.uniform(-0.002, 0.0, n)
    for k in range(8):
        pos[:, k] = np.c_[xs, np.full(n, -0.02 + 0.04 * k / 7), zs]
    hc = bpy.data.hair_curves.new('campione'); hc.add_curves([8] * n)
    hc.position_data.foreach_set('vector', pos.astype(np.float32).reshape(-1))
    a = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(n * 8, raggio, np.float32))
    hc.materials.append(mat)
    ob = bpy.data.objects.new('campione', hc); sc.collection.objects.link(ob)
    cd = bpy.data.cameras.new('cc'); cd.type = 'ORTHO'; cd.ortho_scale = 0.012; cd.clip_start = 0.001
    co = bpy.data.objects.new('cc', cd); sc.collection.objects.link(co); sc.camera = co
    co.location = (0, 0, 0.05)
    sc.render.filepath = os.path.join(DATI, '_campione.exr')
    bpy.ops.render.render(write_still=True, scene=sc.name)
    im = bpy.data.images.load(sc.render.filepath)
    px = np.array(im.pixels[:]).reshape(-1, 4)[:, :3].mean(0)
    bpy.data.images.remove(im); bpy.data.scenes.remove(sc)
    os.remove(os.path.join(DATI, '_campione.exr'))
    return px


indice, blocchi, off = {}, [], 0
for nome in ('Capelli', 'Sopracciglia', 'Ciglia'):
    ob = bpy.data.objects[nome]
    hc = ob.data
    n = len(hc.curves); npt = len(hc.points)
    m = npt // n
    P = np.zeros(npt * 3, np.float32); hc.position_data.foreach_get('vector', P)
    P = P.reshape(n, m, 3)
    # posizione nel mondo (la scena senza posa ha la matrice identità; con una posa la si applica)
    M = np.array(ob.matrix_world)
    P = P @ M[:3, :3].T + M[:3, 3]
    R = np.zeros(npt, np.float32); hc.attributes['radius'].data.foreach_get('value', R)
    R = R.reshape(n, m) * float(np.cbrt(abs(np.linalg.det(M[:3, :3]))))
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    q = np.round((P - lo) / (hi - lo) * 65535).astype('<u2')
    rmax = float(R.max())
    qr = np.round(R / rmax * 65535).astype('<u2')
    mat = hc.materials[0]
    h = [nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_HAIR_PRINCIPLED'][0]
    col = colore_medio(mat, float(np.median(R)))
    sole = [colore_medio(mat, float(np.median(R)), sole=d).tolist() for d in SOLI]
    modello = adatta(sole)
    indice[nome] = dict(curve=n, punti_per_curva=m, offset_pos=off, offset_raggio=off + q.nbytes,
                        min=lo.tolist(), max=hi.tolist(), raggio_max_m=rmax,
                        raggio_mediano_m=float(np.median(R)),
                        melanina=h.inputs['Melanin'].default_value, rossore=h.inputs['Melanin Redness'].default_value,
                        rugosita=h.inputs['Roughness'].default_value, colore_casuale=h.inputs['Random Color'].default_value,
                        colore_medio_cielo_bianco=col.tolist(),
                        radianza_sole=dict(direzioni=SOLI, vista=(0, 0, 1), tangente=(0, 1, 0), valori=sole),
                        modello_pagina=modello)
    blocchi += [q.tobytes(), qr.tobytes()]
    off += q.nbytes + qr.nbytes
    print(nome, n, 'curve x', m, 'punti; raggio mediano', round(float(np.median(R)) * 1e6, 1), 'µm; colore', col.round(4), flush=True)
    print('  modello pagina', json.dumps(modello), flush=True)
    # allineamento a 4 byte
    pad = (-off) % 4
    if pad:
        blocchi.append(b'\0' * pad); off += pad

open(os.path.join(DATI, 'fili.bin'), 'wb').write(b''.join(blocchi))
json.dump(indice, open(os.path.join(DATI, 'fili.json'), 'w'), indent=1)
print('fili.bin', off, 'byte')
