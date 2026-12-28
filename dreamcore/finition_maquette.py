"""Finition provisoire de la maquette (à refaire dans After Effects pour le vrai rendu) :
ombres tirées vers le vert, léger halo, grain, bords un peu tombés. Agrandit x2.

    python finition_maquette.py dossier_images dossier_sortie
"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
rng = np.random.default_rng(3)
for i, f in enumerate(sorted(glob.glob(os.path.join(src, "[0-9]*.png")))):
    im = Image.open(f).convert("RGB")
    a = np.asarray(im, dtype=np.float32) / 255.0
    # halo : les néons et la porte bavent un peu
    flou = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), dtype=np.float32) / 255.0
    a = 1 - (1 - a) * (1 - 0.35 * flou)
    # noirs jamais tout à fait noirs, tirés vers le vert sombre
    luma = a.mean(axis=2, keepdims=True)
    a = a + (1 - luma) ** 3 * np.array([0.012, 0.026, 0.022], dtype=np.float32)
    h, w, _ = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    a *= (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    # grain : luminance + un peu de chroma, change à chaque image
    a += rng.normal(0, 0.022, (h, w, 1)) + rng.normal(0, 0.008, (h, w, 3))
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    out = out.resize((w * 2, h * 2), Image.BICUBIC)
    out.save(os.path.join(dst, f"{i:04d}.png"))
print("finition :", i + 1, "images")
