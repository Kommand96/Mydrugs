# Joi MATRIX — verifica del subsurface di Cycles contro il Monte Carlo della pelle.
#
# Prova del bordo d'ombra: una lastra spessa (40 x 40 x 20 mm) con il materiale della pelle,
# illuminata da un sole perpendicolare; un piano invisibile alla camera fa ombra su x < 0 con un
# bordo netto. Lungo x la luce che riesce dalla parte in ombra è la funzione di bordo (ESF): da qui
# la distanza media |x| della LSF entro 5 mm, la stessa grandezza calcolata dal Monte Carlo
# (biologia/profilo_sss.py). Il valore lontano dal bordo, diviso per quello di un piano bianco
# lambertiano nella stessa luce, è la riflettanza diffusa di Cycles.
# Si calibrano raggio (per canale) e colore di base di Cycles finché combaciano col Monte Carlo,
# poi un'ultima resa con i valori finali fa da verifica. Scrive biologia/risultati/sss_cycles.json.
# Uso: python verifica_sss_cycles.py PROFILO_JSON USCITA_JSON [campioni] [iterazioni]
import sys, os, json, math
import numpy as np
import bpy

PROF, USCITA = sys.argv[1], sys.argv[2]
CAMPIONI = int(sys.argv[3]) if len(sys.argv) > 3 else 512
ITER = int(sys.argv[4]) if len(sys.argv) > 4 else 3
MC = json.load(open(PROF))
X_MAX = 5.0          # mm, come in profilo_sss.py
LARGO = 16.0         # mm di finestra lungo x
NX, NY = 800, 24


def scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.cycles.samples = CAMPIONI; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False
    s.cycles.max_bounces = 64; s.cycles.diffuse_bounces = 8
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.view_settings.exposure = 0.0; s.view_settings.gamma = 1.0
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'
    s.render.resolution_x, s.render.resolution_y = NX, NY
    s.unit_settings.scale_length = 1.0
    w = bpy.data.worlds.new('nero'); s.world = w
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0
    # lastra: unità = metri
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.01))
    lastra = bpy.context.active_object; lastra.scale = (0.04, 0.04, 0.02)
    # piano d'ombra (invisibile alla camera) sopra x < 0
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.05, 0, 0.00005))
    ombra = bpy.context.active_object; ombra.scale = (0.1, 0.1, 1)
    ombra.visible_camera = False; ombra.visible_glossy = False; ombra.visible_diffuse = False
    ombra.visible_transmission = False
    m = bpy.data.materials.new('nero_opaco')
    bs = m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value = (0, 0, 0, 1)
    ombra.data.materials.append(m)
    sole = bpy.data.lights.new('sole', 'SUN'); sole.energy = 1.0; sole.angle = 0.0
    so = bpy.data.objects.new('sole', sole); s.collection.objects.link(so)
    so.rotation_euler = (0, 0, 0)                               # verso -z
    cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = LARGO / 1000
    cam_d.clip_start = 0.001; cam_d.clip_end = 1.0
    cam = bpy.data.objects.new('cam', cam_d); s.collection.objects.link(cam); s.camera = cam
    cam.location = (0, 0, 0.05); cam.rotation_euler = (0, 0, 0)
    return s, lastra


def materiale(lastra, base, raggio_mm, bianco=False):
    m = bpy.data.materials.new('pelle_prova')
    nt = m.node_tree
    bs = nt.nodes.get('Principled BSDF')
    if bianco:
        bs.inputs['Base Color'].default_value = (1, 1, 1, 1)
        bs.inputs['Roughness'].default_value = 1.0
        bs.inputs['Specular IOR Level'].default_value = 0.0
    else:
        bs.subsurface_method = 'RANDOM_WALK_SKIN'
        bs.inputs['Base Color'].default_value = tuple(base) + (1.0,)
        bs.inputs['Subsurface Weight'].default_value = 1.0
        bs.inputs['Subsurface Radius'].default_value = tuple(raggio_mm)
        bs.inputs['Subsurface Scale'].default_value = 0.001
        bs.inputs['Subsurface IOR'].default_value = 1.4
        bs.inputs['Subsurface Anisotropy'].default_value = 0.8
        bs.inputs['Roughness'].default_value = 0.5
        bs.inputs['Specular IOR Level'].default_value = 0.0     # solo la parte diffusa (come Rd del MC)
    lastra.data.materials.clear(); lastra.data.materials.append(m)


def rendi(s, nome):
    s.render.filepath = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'{nome}.exr')
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(s.render.filepath)
    px = np.array(im.pixels[:], dtype=np.float64).reshape(NY, NX, 4)[..., :3]
    bpy.data.images.remove(im)
    return px.mean(0)                                           # media sulle righe: (NX, 3)


def media_x(I, x):
    """E|x| della LSF entro ±X_MAX senza derivare: integrazione per parti sull'ESF."""
    out = []
    for c in range(3):
        f = I[:, c]
        # valori al bordo della finestra mediati su ±0,5 mm (riducono il rumore del campionamento)
        Ip = f[np.abs(x - X_MAX) < 0.5].mean(); Im = f[np.abs(x + X_MAX) < 0.5].mean()
        dx = x[1] - x[0]
        pos = f[(x > 0) & (x < X_MAX)].sum() * dx; neg = f[(x < 0) & (x > -X_MAX)].sum() * dx
        out.append((X_MAX * Ip - pos - X_MAX * Im + neg) / (Ip - Im))
    return np.array(out)


x = -LARGO / 2 + (np.arange(NX) + 0.5) * LARGO / NX
risultati = {}
for reg in ('viso', 'labbra'):
    alb = np.array(MC[reg]['albedo_srgb_lineare']); ex_mc = np.array(MC[reg]['media_x_lsf_mm'])
    base = alb.copy(); raggio = ex_mc * math.pi / 2                 # E|r| ≈ π/2 · E|x| come partenza
    s, lastra = scena()
    materiale(lastra, None, None, bianco=True)
    bianco = rendi(s, 'bianco')[x > 6].mean(0)
    storia = []
    for it in range(ITER + 1):
        materiale(lastra, base, raggio)
        I = rendi(s, f'{reg}_{it}')
        rd = I[x > 7].mean(0) / bianco
        ex = media_x(I, x)
        storia.append(dict(base=base.tolist(), raggio_mm=raggio.tolist(), Rd_cycles=rd.tolist(), media_x_cycles_mm=ex.tolist(),
                           scarto_Rd_pct=(100 * (rd / alb - 1)).tolist(), scarto_x_pct=(100 * (ex / ex_mc - 1)).tolist()))
        print(reg, it, 'Rd', rd.round(4), 'vs', alb.round(4), '| E|x|', ex.round(4), 'vs', ex_mc.round(4), flush=True)
        if it < ITER:
            raggio = raggio * ex_mc / ex
            base = np.clip(base * alb / rd, 0, 1)
    risultati[reg] = dict(albedo_mc=alb.tolist(), media_x_mc_mm=ex_mc.tolist(), bianco_lambert=bianco.tolist(),
                          storia=storia, finale=storia[-1],
                          nota=('calibrazione di base e raggio sulle prime rese; l\'ultima resa usa i valori '
                                'finali ed è la verifica'))
json.dump(dict(regioni=risultati, metodo='RANDOM_WALK_SKIN, IOR 1.4, anisotropia 0.8', campioni=CAMPIONI,
               finestra_mm=LARGO, pixel_mm=LARGO / NX), open(USCITA, 'w'), indent=1)
