"""Rend des images du couloir. La caméra suit les marqueurs de la timeline.

    python rendre.py -- --blend couloir.blend --images 1,60,120 --dossier apercus --larg 360 --ech 12
    python rendre.py -- --blend couloir.blend --debut 1 --fin 24 --pas 2 --dossier maquette
Sur le PC (Blender 5.2.4) : blender -b couloir.blend -P rendre.py -- --gpu --larg 1080 --ech 64 --debut 1 --fin 240
"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
def opt(n, d=None):
    return a[a.index(n) + 1] if n in a else d
if opt("--blend"):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(opt("--blend")))
sc = bpy.context.scene
larg = int(opt("--larg", 360))
sc.render.resolution_x, sc.render.resolution_y = larg, larg * 16 // 9
sc.render.resolution_percentage = 100
sc.cycles.samples = int(opt("--ech", 12))
if opt("--expo"):
    sc.view_settings.exposure = float(opt("--expo"))
if "--gpu" in a:
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = 'CUDA'; p.get_devices()
    for d in p.devices:
        d.use = True
    sc.cycles.device = 'GPU'
else:
    sc.render.threads_mode = 'FIXED'; sc.render.threads = os.cpu_count()
if opt("--images"):
    images = [int(x) for x in opt("--images").split(",")]
else:
    images = list(range(int(opt("--debut", 1)), int(opt("--fin", 240)) + 1, int(opt("--pas", 1))))
dossier = os.path.abspath(opt("--dossier", "rendu")); os.makedirs(dossier, exist_ok=True)
sc.render.image_settings.file_format = 'PNG'
marq = sorted(sc.timeline_markers, key=lambda m: m.frame)
for f in images:
    chemin = os.path.join(dossier, f"{f:04d}.png")
    if os.path.exists(chemin):
        continue
    sc.frame_set(f)
    cams = [m.camera for m in marq if m.frame <= f and m.camera]
    if cams:
        sc.camera = cams[-1]
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    print("IMG", f, flush=True)
