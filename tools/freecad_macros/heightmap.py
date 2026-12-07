# Erzeugt Hoehenkarten (Draufsicht von oben und unten) der Original-STLs als PNG.
# Aufruf: freecadcmd.exe heightmap.py
import os
import numpy as np
import Mesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "00_Original")
OUT = os.path.join(ROOT, "01_Analyse")
RES = 0.15  # mm pro Pixel


def zbuffer(m, from_top=True):
    bb = m.BoundBox
    W = int(bb.XLength / RES) + 2
    H = int(bb.YLength / RES) + 2
    zb = np.full((H, W), np.nan)
    for f in m.Facets:
        p = np.array(f.Points)
        xs = (p[:, 0] - bb.XMin) / RES
        ys = (p[:, 1] - bb.YMin) / RES
        x0, x1 = int(np.floor(xs.min())), int(np.ceil(xs.max()))
        y0, y1 = int(np.floor(ys.min())), int(np.ceil(ys.max()))
        (ax, ay), (bx, by), (cx, cy) = zip(xs, ys)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        l3 = 1 - l1 - l2
        ins = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not ins.any():
            continue
        z = l1 * p[0, 2] + l2 * p[1, 2] + l3 * p[2, 2]
        gx, gy, z = gx[ins], gy[ins], z[ins]
        gx = np.clip(gx, 0, W - 1); gy = np.clip(gy, 0, H - 1)
        cur = zb[gy, gx]
        if from_top:
            upd = np.isnan(cur) | (z > cur)
        else:
            upd = np.isnan(cur) | (z < cur)
        zb[gy[upd], gx[upd]] = z[upd]
    return zb, bb


fig, axes = plt.subplots(3, 2, figsize=(14, 15))
for row, name in enumerate(("Top.stl", "Bottom.stl", "Inner.stl")):
    m = Mesh.Mesh(os.path.join(SRC, name))
    for col, top in enumerate((True, False)):
        zb, bb = zbuffer(m, top)
        ax = axes[row, col]
        im = ax.imshow(zb, origin="lower", cmap="viridis",
                       extent=[bb.XMin, bb.XMax, bb.YMin, bb.YMax])
        ax.set_title("%s - %s (Z min/max sichtbar)" % (name, "von oben" if top else "von unten"))
        ax.set_xlabel("X mm"); ax.set_ylabel("Y mm")
        ax.grid(alpha=0.3)
        fig.colorbar(im, ax=ax, label="Z mm")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "hoehenkarten.png"), dpi=80)
print("ok")
