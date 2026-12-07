# Analysiert die Original-STLs: Bounding Box, Volumen, Dreiecke, Wandstaerken-Schnitte.
# Aufruf: "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" analyse_stl.py
import os, json
import Mesh

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "00_Original")
OUT = os.path.join(ROOT, "01_Analyse")

result = {}
for name in sorted(os.listdir(SRC)):
    if not name.lower().endswith(".stl"):
        continue
    m = Mesh.Mesh(os.path.join(SRC, name))
    bb = m.BoundBox
    info = {
        "triangles": m.CountFacets,
        "points": m.CountPoints,
        "solid_closed": m.isSolid(),
        "non_manifolds": m.hasNonManifolds(),
        "volume_mm3": round(m.Volume, 1),
        "bbox_min": [round(bb.XMin, 2), round(bb.YMin, 2), round(bb.ZMin, 2)],
        "bbox_max": [round(bb.XMax, 2), round(bb.YMax, 2), round(bb.ZMax, 2)],
        "size_xyz_mm": [round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)],
    }
    # Querschnitte in Z-Mitte: wie viele Konturen (Hohlraum vorhanden?)
    zmid = (bb.ZMin + bb.ZMax) / 2
    try:
        sec = m.crossSections([((0, 0, zmid), (0, 0, 1))])
        info["section_zmid_contours"] = len(sec[0])
    except Exception as e:
        info["section_zmid_contours"] = str(e)
    result[name] = info

path = os.path.join(OUT, "stl_analyse.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
