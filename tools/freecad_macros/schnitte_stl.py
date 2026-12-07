# Z-Schnitte durch die Original-STLs -> Konturgroessen je Hoehe (findet Hohlraeume/Taschen).
# Aufruf: freecadcmd.exe schnitte_stl.py
import os, json
import Mesh, FreeCAD

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "00_Original")
OUT = os.path.join(ROOT, "01_Analyse")

res = {}
for name in ("Bottom.stl", "Top.stl", "Inner.stl"):
    m = Mesh.Mesh(os.path.join(SRC, name))
    bb = m.BoundBox
    levels = []
    z = bb.ZMin + 0.1
    while z < bb.ZMax:
        sec = m.crossSections([((0, 0, z), (0, 0, 1))])[0]
        boxes = []
        for poly in sec:
            b = FreeCAD.BoundBox()
            for p in poly:
                b.add(p)
            if b.XLength > 3 or b.YLength > 3:
                boxes.append([round(b.XMin, 1), round(b.YMin, 1), round(b.XLength, 1), round(b.YLength, 1)])
        boxes.sort(key=lambda x: -(x[2] * x[3]))
        levels.append({"z": round(z, 2), "contours_gt3mm": boxes[:8]})
        z += 0.5
    res[name] = {"bbox_z": [round(bb.ZMin, 2), round(bb.ZMax, 2)], "levels": levels}

with open(os.path.join(OUT, "z_schnitte.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
for n, d in res.items():
    print("==", n, d["bbox_z"])
    for l in d["levels"]:
        print("  z=%6.2f" % l["z"], l["contours_gt3mm"][:4])
