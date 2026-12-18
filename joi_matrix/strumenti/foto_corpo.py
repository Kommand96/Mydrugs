# Foto del corpo di Joi (render software). Uso: python foto_corpo.py corpo/joi_corpo.xml out.png [qpos.npy]
import sys, os
os.environ.setdefault('MUJOCO_GL', 'osmesa')
import numpy as np, mujoco
from PIL import Image

m = mujoco.MjModel.from_xml_path(sys.argv[1]); d = mujoco.MjData(m)
if len(sys.argv) > 3:
    d.qpos[:] = np.load(sys.argv[3])
elif m.nkey:
    d.qpos[:] = m.key_qpos[0]
mujoco.mj_forward(m, d)
W, H = 480, 720
r = mujoco.Renderer(m, H, W)
viste = []
for nome, az, ossa in (('fronte', 90, False), ('lato', 180, False), ('ossa', 90, True)):
    opt = mujoco.MjvOption()
    for g in range(6):
        opt.geomgroup[g] = 1 if ossa else 0
    opt.geomgroup[0] = 1                  # pavimento
    opt.flags[mujoco.mjtVisFlag.mjVIS_SKIN] = 0 if ossa else 1
    opt.flags[mujoco.mjtVisFlag.mjVIS_TENDON] = 1 if ossa else 0
    for g in range(6): opt.sitegroup[g] = 0
    cam = mujoco.MjvCamera(); cam.lookat[:] = [d.subtree_com[0][0], d.subtree_com[0][1], 0.82]
    cam.distance, cam.azimuth, cam.elevation = 2.6, az, -5
    r.update_scene(d, cam, opt)
    viste.append(r.render())
Image.fromarray(np.concatenate(viste, 1)).save(sys.argv[2])
print('salvato', sys.argv[2])
