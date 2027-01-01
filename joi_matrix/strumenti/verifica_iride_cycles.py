# Joi MATRIX — verifica: riflettanza dell'iride resa da Cycles (dietro la cornea) contro l'albedo
# Monte Carlo dell'iride (biologia/risultati/ottica.json).
# L'occhio anatomico (blender_occhio.py) sta sotto un cielo bianco uniforme (radianza 1), camera
# ortografica lungo l'asse ottico; in sRGB lineare il valore di un pixel di una superficie
# lambertiana vale la sua riflettanza. Si media sull'anello dell'iride (esclusi pupilla e limbo) e
# si confronta con l'albedo MC; si misura anche una lastra con lo stesso materiale senza cornea.
# Uso: python verifica_iride_cycles.py OTTICA_JSON USCITA_JSON CARTELLA_TMP [campioni]
import sys, os, json, math
import numpy as np
import bpy, bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_occhio as bo

OT = json.load(open(sys.argv[1])); USCITA = sys.argv[2]; TMP = sys.argv[3]
CAMP = int(sys.argv[4]) if len(sys.argv) > 4 else 256
alb = np.array(OT['iride']['albedo_srgb_lineare'])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
s.render.engine = 'CYCLES'; s.cycles.samples = CAMP; s.cycles.use_denoising = False
s.cycles.max_bounces = 32; s.cycles.transmission_bounces = 32
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = 0
s.render.image_settings.file_format = 'OPEN_EXR'
N = 400; s.render.resolution_x = s.render.resolution_y = N
w = bpy.data.worlds.new('bianco'); s.world = w
w.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
rp = 1.4
img, H, info = bo.texture_iride(alb, rp)
scl = bo.texture_sclera(OT['sclera']['albedo_srgb_lineare'])
ms, mi, mc, mf = bo.materiali(bpy, TMP, img, scl, H)
v = bo.crea(bpy, bmesh, 'Occhio', (0, 0, 0), 0.001, ms, mi, mc, mf, (H, bo.R_LIMBO + 0.05), rp)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 0.014; cd.clip_start = 0.001
c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c
c.location = (0, 0, 0.05)


def rendi(nome):
    s.render.filepath = os.path.join(TMP, nome + '.exr'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(s.render.filepath)
    px = np.array(im.pixels[:]).reshape(N, N, 4)[..., :3]; bpy.data.images.remove(im)
    return px


u = (np.arange(N) + 0.5) / N * 14 - 7
X, Y = np.meshgrid(u, u); R = np.hypot(X, Y)
anello = (R > rp + 0.6) & (R < bo.R_LIMBO - 0.8)
# 1. occhio completo (cornea davanti): l'immagine dell'iride è ingrandita dalla cornea, quindi
#    l'anello si sceglie con un margine; la media pesata per area è comunque una stima
con = rendi('iride_con_cornea')
# 2. senza cornea: stessa iride, nuda
bpy.data.objects['Occhio_cornea'].hide_render = True
senza = rendi('iride_senza_cornea')
# riferimento della texture sullo stesso anello (geometria a misura del modello)
ris = dict(albedo_mc=alb.tolist(), media_texture_anello_intero=info['media_verificata'],
           con_cornea=con[anello].mean(0).tolist(), senza_cornea=senza[anello].mean(0).tolist(),
           rapporto_con=(con[anello].mean(0) / alb).tolist(), rapporto_senza=(senza[anello].mean(0) / alb).tolist(),
           nota=('cielo bianco uniforme; anello r tra pupilla+0,6 mm e limbo-0,8 mm sull\'immagine; '
                 'la media della texture su questo anello differisce un poco da quella sull\'anello intero'))
img_r = np.hypot(*np.meshgrid(np.linspace(-bo.R_LIMBO - 0.05, bo.R_LIMBO + 0.05, img.shape[0]), np.linspace(-bo.R_LIMBO - 0.05, bo.R_LIMBO + 0.05, img.shape[0])))
ris['media_texture_stesso_anello'] = img[(img_r > rp + 0.6) & (img_r < bo.R_LIMBO - 0.8)].mean(0).tolist()
json.dump(ris, open(USCITA, 'w'), indent=1)
print(json.dumps(ris, indent=1))
