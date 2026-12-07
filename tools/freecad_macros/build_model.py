# -*- coding: utf-8 -*-
"""
Halo-Cortana-AI-Chip - Elektronik-Umbau
=======================================
Parametrisches Build-Skript fuer FreeCAD 26.x.

Erzeugt:
  02_FreeCAD/Cortana_Elektronik.FCStd     Baugruppe: Original-Schalen (Mesh), Traeger,
                                          Platzhalter fuer Elektronik, Negativ-Koerper
  05_Export_Druck/Traeger.stl / .step     neuer Elektronik-Traeger (ersetzt Inner.stl)
  05_Export_Druck/Negativ_Top.stl         Negativ-Teil fuer Top.stl     (USB-C + XIAO-Freiraum)
  05_Export_Druck/Negativ_Bottom.stl      Negativ-Teil fuer Bottom.stl
  05_Export_Druck/Negativ_*_Pogo.stl      OPTIONAL: Tasche fuer Magnet-Pogo-Buchse rechts
  05_Export_Druck/Mittelrahmen.stl        nur wenn SPACER_H > 0
  01_Analyse/layout.png                   Draufsicht des Layouts

Ausfuehren:
  - FreeCAD GUI: Makro -> Makros... -> diese Datei waehlen -> Ausfuehren
  - Kommandozeile: "C:\\Program Files\\FreeCAD 26.3\\bin\\freecadcmd.exe" build_model.py

Koordinaten ("Baugruppe"): Ursprung = Mitte des Sichtfensters, Trennebene der
Schalen bei z = 0 (bzw. +-SPACER_H/2), Top-Schale oben (+Z), USB-C zeigt nach -X.

Warum Negativ-Teile statt direkter Booleans?
  Die Original-STLs bestehen aus ~1900 ueberlappenden, nicht geschlossenen Teilkoerpern.
  FreeCAD/OCC und manifold liefern darauf keine sauberen Booleans. Slicer (Bambu Studio,
  OrcaSlicer, PrusaSlicer) koennen "Negativ-Teile" dagegen robust abziehen.
"""
import os, math
import FreeCAD as App
import Part, Mesh

V = App.Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "00_Original")
OUT_CAD = os.path.join(ROOT, "02_FreeCAD")
OUT_EXP = os.path.join(ROOT, "05_Export_Druck")
OUT_ANA = os.path.join(ROOT, "01_Analyse")

# =====================================================================
# PARAMETER (mm)  - nach dem Kauf der Teile NACHMESSEN und hier anpassen!
# =====================================================================
P = dict(
    # --- Gehaeuse -----------------------------------------------------
    SPACER_H=0.0,          # Mittelrahmen zwischen den Schalen (0 = Originaldicke 12 mm; 3 = 15 mm)
    POCKET_DEPTH=2.6,      # Taschentiefe je Schale (gemessen: 2.6 links, bis 2.95 rechts)
    LIP_H=0.7,             # Fensterring-Lippe ragt so weit in den Hohlraum (gemessen)
    CLEAR=0.25,            # Spiel Traeger <-> Schalentasche (seitlich)
    CLEAR_Z=0.1,           # Spiel Traeger <-> Taschenboden (je Seite)
    WINDOW_HOLE_D=27.6,    # Loch im Traeger fuer Fensterlippen (Lippe aussen Ø27)

    # --- Mikrocontroller: Seeed XIAO ESP32-C6 / -S3 (gleiche Grundflaeche) --
    XIAO_L=21.0, XIAO_W=17.8, XIAO_PCB_T=1.0,
    XIAO_H_TOTAL=3.6,      # PCB + hoechstes Bauteil (USB-C 3.26) - nachmessen!
    XIAO_X0=-35.0,         # linke Platinenkante (USB-C-Seite)
    XIAO_FLOOR=0.6,        # Abstand Taschenboden -> Platinenunterseite (Kabel an BAT-Pads)
    XIAO_TOL=0.35,
    USB_W=8.94, USB_H=3.26, USB_L=7.35, USB_OVERHANG=0.6,

    # USB-C Gehaeuseoeffnung
    USB_SLOT_W=9.8, USB_SLOT_H=4.0,            # Durchbruch fuer den Stecker-Metallkragen
    USB_CB_W=12.5, USB_CB_H=6.5, USB_CB_DEPTH=1.6,  # Senkung fuer Stecker-Umspritzung

    # --- Akku (LiPo) ---------------------------------------------------
    BAT_L=20.0, BAT_W=10.0, BAT_T=4.0,  # z.B. "401020" ~50-60 mAh (bei SPACER_H=3: 401030 / 601030)
    BAT_X0=14.5, BAT_Y0=-4.0,           # linke untere Ecke der Tasche
    BAT_TOL=0.6,

    # --- Induktiv-Empfaenger: Elektronikplatine ------------------------
    # RX_X / RX_Y / RX_T / RX_X0 / RX_Y0 / RX_STACK: siehe VARIANTE unten
    # (Platine des Qi-/Induktions-Empfaengers, RX_STACK=True -> liegt auf dem Akku)

    # --- Induktiv-Empfaenger: Spule im Sichtfenster ---------------------
    COIL_OD=27.0, COIL_ID=8.0, COIL_T=0.8,  # Empfaengerspule (liegt auf der unteren Fensterlippe)
    FERRITE_T=0.3,
    NFC_ENABLE=True, NFC_T=0.3,             # optional: NFC-Antenne (Top-Seite, ueber Ferrit)

    # --- Kabelkanaele im Traeger ------------------------------------------
    CH_W=1.6, CH_D=1.4,

    # --- Optional: Magnet-Pogo-Buchse am rechten Ende ---------------------
    POGO_W=10.5, POGO_H=4.6, POGO_DEPTH=4.5,  # Tasche fuer 2-4-pol. Magnet-Pogo-Buchse (Y x Z x X)
    POGO_CH=2.4,                               # Kabelkanal Pogo -> Hohlraum

    # Magnetbohrungen der Original-Schalen (gemessen)
    MAG_D=8.4, MAG_POS=[(-29.0, 18.5), (-29.0, -18.5), (27.0, 18.5), (27.0, -18.5)],
)

# =====================================================================
# VARIANTE:  "A" = Originaldicke 12 mm (kleiner Akku ~40-50 mAh, RX neben Akku)
#            "B" = +3 mm Mittelrahmen, 15 mm (Akku 401025 ~80-100 mAh, RX auf Akku gestapelt)
# Kommandozeile: Umgebungsvariable CORTANA_VARIANTE=A|B
# =====================================================================
#            "O" = ORIGINALGETREU (Standard): 12 mm, Taschenboden der rechten Zone je Schale
#                  um 0.6 mm vertieft (Restwand >= 0.8 mm, gemessen) -> Akku 301025 + RX gestapelt
VARIANTE = os.environ.get("CORTANA_VARIANTE", "O").upper()
# Rechte Zone (zwischen Fenster und Magnetbohrungen): X 14.4..25.0, nutzbar Y ~ -13..+13
P.update(DEEPEN=0.0, DEEP_ZONE=(14.0, 25.3, -13.3, 13.3))
if VARIANTE == "O":
    P.update(SPACER_H=0.0, DEEPEN=0.6,
             BAT_L=25.0, BAT_W=10.0, BAT_T=3.0, BAT_X0=14.4, BAT_Y0=-12.8,  # "301025"
             RX_STACK=True, RX_X=10.0, RX_Y=14.0, RX_T=2.5, RX_X0=14.4, RX_Y0=-7.0,
             BAT_FLOOR=0.4)
elif VARIANTE == "A":
    P.update(SPACER_H=0.0,
             BAT_L=15.0, BAT_W=10.0, BAT_T=4.0, BAT_X0=14.4, BAT_Y0=-2.4,   # "401015"
             RX_STACK=False, RX_X=10.0, RX_Y=9.2, RX_T=2.5, RX_X0=14.4, RX_Y0=-12.8)
else:
    P.update(SPACER_H=3.0,
             BAT_L=25.0, BAT_W=10.0, BAT_T=4.0, BAT_X0=14.4, BAT_Y0=-12.8,  # "401025"
             RX_STACK=True, RX_X=10.0, RX_Y=14.0, RX_T=2.5, RX_X0=14.4, RX_Y0=-7.0)
print("Variante", VARIANTE)

S = P["SPACER_H"]
OUT_EXP = os.path.join(OUT_EXP, "Variante_" + VARIANTE)
ZC = S / 2.0 + P["POCKET_DEPTH"]    # halbe Hohlraumhoehe
Z_MATE = S / 2.0                    # Trennebene der Top-Schale


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def stadium_x(x0, x1, w, h, zc, yc=0.0):
    """Langloch entlang X (Querschnitt Y*Z = w*h, Enden in Z gerundet)."""
    r = min(w, h) / 2.0
    b = box(x0, x1, yc - w / 2 + r, yc + w / 2 - r, zc - h / 2, zc + h / 2) if w > h else box(x0, x1, yc - w / 2, yc + w / 2, zc - h / 2 + r, zc + h / 2 - r)
    shp = b
    if w > h:
        for yy in (yc - w / 2 + r, yc + w / 2 - r):
            shp = shp.fuse(Part.makeCylinder(r, x1 - x0, V(x0, yy, zc), V(1, 0, 0)))
    else:
        for zz in (zc - h / 2 + r, zc + h / 2 - r):
            shp = shp.fuse(Part.makeCylinder(r, x1 - x0, V(x0, yc, zz), V(1, 0, 0)))
    return shp.removeSplitter()


def rdp(pts, eps):
    """Douglas-Peucker-Vereinfachung einer Punktliste (2D, Vektoren)."""
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    ab = b - a
    L = ab.Length or 1e-9
    dmax, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        d = abs(ab.x * (a.y - pts[i].y) - ab.y * (a.x - pts[i].x)) / L
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return rdp(pts[: idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [a, b]


def area(poly):
    return 0.5 * sum(poly[i].x * poly[i + 1].y - poly[i + 1].x * poly[i].y for i in range(len(poly) - 1))


def contour_face(mesh, z_local, pick):
    """Schnittkontur der Schale bei z_local -> ebene Flaeche (Top-Koordinaten)."""
    secs = mesh.crossSections([((0, 0, z_local), (0, 0, 1))])[0]
    cands = []
    for poly in secs:
        pts = [V(p.x, p.y, 0) for p in poly]
        if len(pts) < 4:
            continue
        if (pts[0] - pts[-1]).Length > 1e-3:
            pts.append(pts[0])
        bb = App.BoundBox()
        for p in pts:
            bb.add(p)
        cands.append((bb, pts))
    bb, pts = pick(cands)
    # geschlossen vereinfachen: in zwei Haelften teilen
    half = len(pts) // 2
    simp = rdp(pts[: half + 1], 0.03)[:-1] + rdp(pts[half:], 0.03)
    if area(simp) < 0:
        simp.reverse()
    return Part.Face(Part.makePolygon(simp)), bb


# ---------------------------------------------------------------------
# 1) Original-Netze laden, Konturen bestimmen
# ---------------------------------------------------------------------
mesh_top = Mesh.Mesh(os.path.join(SRC, "Top.stl"))
mesh_bot = Mesh.Mesh(os.path.join(SRC, "Bottom.stl"))

# Taschenkontur (Top-lokal z=0.0 => 1 mm ueber Trennflaeche): Kontur ~60.4 x 34.4
pocket_face, pocket_bb = contour_face(
    mesh_top, 0.0, lambda c: min(c, key=lambda t: abs(t[0].XLength - 60.4) + abs(t[0].YLength - 34.4)))
# Aussenkontur an der Trennflaeche (fuer Mittelrahmen)
outer_face, outer_bb = contour_face(mesh_top, -0.95, lambda c: max(c, key=lambda t: t[0].XLength * t[0].YLength))
print("Tasche  :", pocket_bb)
print("Aussen  :", outer_bb)

# ---------------------------------------------------------------------
# 2) Elektronik-Traeger (ersetzt Inner.stl)
# ---------------------------------------------------------------------
tz0, tz1 = -ZC + P["CLEAR_Z"], ZC - P["CLEAR_Z"]
tface = pocket_face.makeOffset2D(-P["CLEAR"], join=0)
traeger = tface.extrude(V(0, 0, tz1 - tz0)).translated(V(0, 0, tz0))
DP = P["DEEPEN"]
dzx0, dzx1, dzy0, dzy1 = P["DEEP_ZONE"]
if DP > 0:
    # Traeger in der vertieften rechten Zone entsprechend hoeher
    hi = box(dzx0, dzx1, dzy0, dzy1, -ZC - DP + P["CLEAR_Z"], ZC + DP - P["CLEAR_Z"]).common(
        tface.extrude(V(0, 0, 40)).translated(V(0, 0, -20)))
    traeger = traeger.fuse(hi).removeSplitter()
bat_z0 = -ZC - DP + P["CLEAR_Z"] + P.get("BAT_FLOOR", 0.5)

cuts = []
# Fensterloch (Spule/Ferrit/NFC liegen hier, gehalten von den Fensterlippen)
cuts.append(Part.makeCylinder(P["WINDOW_HOLE_D"] / 2, 2 * ZC + 2, V(0, 0, -ZC - 1)))
# XIAO-Tasche (nach links offen)
xt = P["XIAO_TOL"]
xiao_z0 = -ZC + P["XIAO_FLOOR"]
cuts.append(box(P["XIAO_X0"] - 3, P["XIAO_X0"] + P["XIAO_L"] + xt,
                -P["XIAO_W"] / 2 - xt, P["XIAO_W"] / 2 + xt, xiao_z0, ZC + 1))
# Akku-Tasche (0.5 mm Boden)
bt = P["BAT_TOL"]
cuts.append(box(P["BAT_X0"], P["BAT_X0"] + P["BAT_W"] + bt + 3,
                P["BAT_Y0"], P["BAT_Y0"] + P["BAT_L"] + bt, bat_z0, ZC + DP + 1))
# RX-Platine
if not P["RX_STACK"]:
    cuts.append(box(P["RX_X0"], P["RX_X0"] + P["RX_X"] + 3,
                    P["RX_Y0"], P["RX_Y0"] + P["RX_Y"], tz0 + 0.5, ZC + 1))
# Kabelkanaele (Oberseite):  XIAO -> oberes Band -> Akku ;  Spule -> RX
cw, cd = P["CH_W"], P["CH_D"]
xr = P["XIAO_X0"] + P["XIAO_L"]
cuts.append(box(xr - 1.5, xr + cw - 1.5, 6.0, 16.0, tz1 - cd, ZC + 1))
cuts.append(box(xr - 1.5, P["BAT_X0"] + 2, 14.4, 14.4 + cw, tz1 - cd, ZC + 1))
cuts.append(box(xr - 1.5, xr + cw - 1.5, -16.0, -6.0, tz1 - cd, ZC + 1))     # XIAO -> RX (unteres Band)
cuts.append(box(xr - 1.5, P["RX_X0"] + 2, -14.4 - cw, -14.4, tz1 - cd, ZC + 1))
cuts.append(box(10.0, P["RX_X0"] + 1, -1.0 - cw / 2, -1.0 + cw / 2, tz0 + 0.5, ZC + 1))  # Spulen-Litze
# Pogo-Kabelkanal nach rechts (immer vorhanden, stoert nicht)
cuts.append(box(P["BAT_X0"] + P["BAT_W"], 40, -P["POGO_CH"] / 2, P["POGO_CH"] / 2, tz1 - cd, ZC + 1))

for c in cuts:
    traeger = traeger.cut(c)
traeger = traeger.removeSplitter()
print("Traeger gueltig:", traeger.isValid(), " Volumen %.0f mm3" % traeger.Volume)

# ---------------------------------------------------------------------
# 3) Negativ-Koerper fuer die Schalen (Baugruppen-Koordinaten)
# ---------------------------------------------------------------------
usb_zc = xiao_z0 + P["XIAO_PCB_T"] + P["USB_H"] / 2
neg = []
# USB-C Durchbruch + Senkung
neg.append(stadium_x(-41.0, P["XIAO_X0"] + 0.5, P["USB_SLOT_W"], P["USB_SLOT_H"], usb_zc))
cb = box(-41.0, -37.5 + P["USB_CB_DEPTH"], -P["USB_CB_W"] / 2, P["USB_CB_W"] / 2,
         usb_zc - P["USB_CB_H"] / 2, usb_zc + P["USB_CB_H"] / 2)
cb = cb.makeFillet(1.5, [e for e in cb.Edges if abs(e.tangentAt(e.FirstParameter).x) > 0.99])
neg.append(cb)
# XIAO-Freiraum: Taschen-Schraegen links wegnehmen (nur in Taschenhoehe)
neg.append(box(P["XIAO_X0"] - 0.3, P["XIAO_X0"] + P["XIAO_L"] + 0.3,
               -P["XIAO_W"] / 2 - 0.6, P["XIAO_W"] / 2 + 0.6, -ZC, ZC))
# Vertiefung der rechten Zone (Taschenboden je Schale um DEEPEN tiefer, Restwand >= 0.8 mm)
if DP > 0:
    neg.append(box(dzx0, dzx1, dzy0, dzy1, -ZC - DP, ZC + DP))
neg_main = neg[0]
for n in neg[1:]:
    neg_main = neg_main.fuse(n)
neg_main = neg_main.removeSplitter()

# optional: Magnet-Pogo-Buchse rechts (Mitte der Stirnseite)
pogo = box(37.5 - P["POGO_DEPTH"], 41.0, -P["POGO_W"] / 2, P["POGO_W"] / 2, -P["POGO_H"] / 2, P["POGO_H"] / 2)
pogo = pogo.fuse(box(24.0, 37.6 - P["POGO_DEPTH"] + 0.5, -P["POGO_CH"] / 2, P["POGO_CH"] / 2,
                     -P["POGO_CH"] / 2, P["POGO_CH"] / 2)).removeSplitter()

# Placements Schale lokal -> Baugruppe
PL_TOP = App.Placement(V(0, 0, 1 + Z_MATE), App.Rotation())
PL_BOT = App.Placement(V(0, 60, -1 - Z_MATE), App.Rotation(V(1, 0, 0), 180))


def to_local(shape_asm, top=True):
    """Anteil des Negativ-Koerpers fuer eine Schale, in deren STL-Koordinaten."""
    if top:
        half = box(-60, 60, -60, 60, Z_MATE - 0.5, 30)
        pl = PL_TOP
    else:
        half = box(-60, 60, -60, 60, -30, -Z_MATE + 0.5)
        pl = PL_BOT
    s = shape_asm.common(half).copy()
    s.transformShape(pl.inverse().toMatrix())   # starre Transformation (Rotation+Verschiebung)
    return s


neg_top, neg_bot = to_local(neg_main, True), to_local(neg_main, False)
pogo_top, pogo_bot = to_local(pogo, True), to_local(pogo, False)

# ---------------------------------------------------------------------
# 4) Optional: Mittelrahmen
# ---------------------------------------------------------------------
spacer = None
if S > 0:
    spacer = outer_face.extrude(V(0, 0, S)).translated(V(0, 0, -S / 2))
    spacer = spacer.cut(pocket_face.extrude(V(0, 0, S + 2)).translated(V(0, 0, -S / 2 - 1)))
    for (mx, my) in P["MAG_POS"]:
        spacer = spacer.cut(Part.makeCylinder(P["MAG_D"] / 2, S + 2, V(mx, my, -S / 2 - 1)))
    spacer = spacer.cut(neg_main).removeSplitter()

# ---------------------------------------------------------------------
# 5) Platzhalter Elektronik (Baugruppe)
# ---------------------------------------------------------------------
x0 = P["XIAO_X0"]
xiao = box(x0, x0 + P["XIAO_L"], -P["XIAO_W"] / 2, P["XIAO_W"] / 2, xiao_z0, xiao_z0 + P["XIAO_PCB_T"])
xiao_parts = box(x0 + 7, x0 + P["XIAO_L"] - 1, -7, 7, xiao_z0 + P["XIAO_PCB_T"], xiao_z0 + P["XIAO_H_TOTAL"] - 1.0)
usbc = box(x0 - P["USB_OVERHANG"], x0 - P["USB_OVERHANG"] + P["USB_L"], -P["USB_W"] / 2, P["USB_W"] / 2,
           xiao_z0 + P["XIAO_PCB_T"], xiao_z0 + P["XIAO_PCB_T"] + P["USB_H"])
bat = box(P["BAT_X0"] + bt / 2, P["BAT_X0"] + bt / 2 + P["BAT_W"], P["BAT_Y0"] + bt / 2,
          P["BAT_Y0"] + bt / 2 + P["BAT_L"], bat_z0, bat_z0 + P["BAT_T"])
rx_z0 = (bat_z0 + P["BAT_T"] + 0.2) if P["RX_STACK"] else (tz0 + 0.5)
rx = box(P["RX_X0"] + 0.3, P["RX_X0"] + 0.3 + P["RX_X"], P["RX_Y0"] + 0.3, P["RX_Y0"] + P["RX_Y"] - 0.3,
         rx_z0, rx_z0 + P["RX_T"])
coil_z0 = -ZC + P["LIP_H"]
coil = Part.makeCylinder(P["COIL_OD"] / 2, P["COIL_T"], V(0, 0, coil_z0)).cut(
    Part.makeCylinder(P["COIL_ID"] / 2, P["COIL_T"] + 1, V(0, 0, coil_z0 - 0.5)))
ferrite = Part.makeCylinder(P["COIL_OD"] / 2, P["FERRITE_T"], V(0, 0, coil_z0 + P["COIL_T"]))
nfc = None
if P["NFC_ENABLE"]:
    nfc = Part.makeCylinder(P["COIL_OD"] / 2, P["NFC_T"], V(0, 0, ZC - P["LIP_H"] - P["NFC_T"]))
# Distanzring zwischen Ferrit und NFC (fixiert den Stapel zwischen den Lippen)
ring_z0 = coil_z0 + P["COIL_T"] + P["FERRITE_T"]
ring_z1 = (ZC - P["LIP_H"] - (P["NFC_T"] if nfc else 0))
dist_ring = Part.makeCylinder(P["COIL_OD"] / 2, ring_z1 - ring_z0, V(0, 0, ring_z0)).cut(
    Part.makeCylinder(P["COIL_OD"] / 2 - 1.2, 20, V(0, 0, -10)))

# Kollisionspruefung
checks = {"XIAO-Bauteile": xiao_parts, "USB-C": usbc, "Akku": bat, "RX-Platine": rx, "Spule": coil}
assert rx.common(bat).Volume < 1e-6, "RX-Platine kollidiert mit Akku"
report = []
for k, s in checks.items():
    vol = s.common(traeger).Volume
    zt = s.BoundBox.ZMax
    lim = ZC + DP if s.BoundBox.XMin >= dzx0 - 0.5 else ZC
    report.append("%-14s Ueberlappung mit Traeger: %6.2f mm3 | Oberkante z=%.2f (Hohlraum dort bis +%.2f) %s"
                  % (k, vol, zt, lim, "OK" if zt <= lim + 1e-6 else "!! ZU HOCH"))
print("\n".join(report))

# ---------------------------------------------------------------------
# 6) Dokument aufbauen
# ---------------------------------------------------------------------
os.makedirs(OUT_CAD, exist_ok=True)
os.makedirs(OUT_EXP, exist_ok=True)
docname = "Cortana_Elektronik_Variante_" + VARIANTE
if docname in App.listDocuments():
    App.closeDocument(docname)
doc = App.newDocument(docname)

sheet = doc.addObject("Spreadsheet::Sheet", "Parameter")
sheet.set("A1", "Parameter (nur Doku - Aenderungen im Skript build_model.py vornehmen und neu ausfuehren)")
r = 2
for k, v in P.items():
    sheet.set("A%d" % r, k)
    sheet.set("B%d" % r, "'" + str(v))
    r += 1


def add_part(name, shape, group, color=None, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    group.addObject(o)
    if App.GuiUp and color:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    return o


def add_mesh(name, path, pl, group, color=None, transp=0):
    o = doc.addObject("Mesh::Feature", name)
    o.Mesh = Mesh.Mesh(path)
    o.Placement = pl
    group.addObject(o)
    if App.GuiUp and color:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    return o


g_orig = doc.addObject("App::DocumentObjectGroup", "Original_Schalen")
g_new = doc.addObject("App::DocumentObjectGroup", "Neue_Druckteile")
g_neg = doc.addObject("App::DocumentObjectGroup", "Negativ_Koerper")
g_el = doc.addObject("App::DocumentObjectGroup", "Elektronik_Platzhalter")

add_mesh("Top_Original", os.path.join(SRC, "Top.stl"), PL_TOP, g_orig, (0.75, 0.75, 0.8), 70)
add_mesh("Bottom_Original", os.path.join(SRC, "Bottom.stl"), PL_BOT, g_orig, (0.75, 0.75, 0.8), 70)
add_part("Traeger", traeger, g_new, (0.15, 0.3, 0.6))
if spacer:
    add_part("Mittelrahmen", spacer, g_new, (0.3, 0.3, 0.3))
add_part("Negativ_Baugruppe", neg_main, g_neg, (1, 0, 0), 40)
add_part("Negativ_Pogo_Baugruppe", pogo, g_neg, (1, 0.5, 0), 40)
add_part("XIAO_PCB", xiao, g_el, (0.1, 0.5, 0.1))
add_part("XIAO_Bauteile", xiao_parts, g_el, (0.6, 0.6, 0.6))
add_part("USB_C", usbc, g_el, (0.8, 0.8, 0.85))
add_part("Akku", bat, g_el, (0.9, 0.7, 0.1))
add_part("RX_Platine", rx, g_el, (0.1, 0.4, 0.1))
add_part("Spule", coil, g_el, (0.85, 0.45, 0.2))
add_part("Ferrit", ferrite, g_el, (0.15, 0.15, 0.15))
add_part("Distanzring", dist_ring, g_new, (0.2, 0.6, 0.9))
if nfc:
    add_part("NFC_Antenne", nfc, g_el, (0.7, 0.6, 0.2))
doc.recompute()
fc_path = os.path.join(OUT_CAD, docname + ".FCStd")
doc.saveAs(fc_path)

# ---------------------------------------------------------------------
# 7) Export
# ---------------------------------------------------------------------
def export_stl(shape, name, on_bed=True):
    s = shape.copy()
    if on_bed:
        s.translate(V(0, 0, -s.BoundBox.ZMin))
    m = Mesh.Mesh()
    m.addFacets(s.tessellate(0.02))
    m.write(os.path.join(OUT_EXP, name))


export_stl(traeger, "Traeger.stl")
traeger.exportStep(os.path.join(OUT_EXP, "Traeger.step"))
export_stl(dist_ring, "Distanzring_Fenster.stl")
# Negativ-Teile NICHT aufs Bett verschieben: muessen exakt in STL-Koordinaten der Schale liegen!
export_stl(neg_top, "Negativ_Top.stl", on_bed=False)
export_stl(neg_bot, "Negativ_Bottom.stl", on_bed=False)
export_stl(pogo_top, "OPTIONAL_Negativ_Top_Pogo.stl", on_bed=False)
export_stl(pogo_bot, "OPTIONAL_Negativ_Bottom_Pogo.stl", on_bed=False)
if spacer:
    export_stl(spacer, "Mittelrahmen.stl")
    export_stl(spacer.cut(pogo).removeSplitter(), "OPTIONAL_Mittelrahmen_mit_Pogo.stl")

with open(os.path.join(OUT_ANA, "build_report_%s.txt" % VARIANTE), "w", encoding="utf-8") as f:
    f.write("Hohlraum: %.2f mm hoch (z %.2f .. %.2f)\n" % (2 * ZC, -ZC, ZC))
    f.write("USB-C Mitte z=%.2f (Baugruppe)\n" % usb_zc)
    f.write("Traeger: %.1f x %.1f x %.2f mm, gueltig=%s\n" % (
        traeger.BoundBox.XLength, traeger.BoundBox.YLength, traeger.BoundBox.ZLength, traeger.isValid()))
    f.write("\n".join(report) + "\n")
print("USB-C Mitte z=%.2f" % usb_zc)

# ---------------------------------------------------------------------
# 8) Layout-Grafik (Draufsicht)
# ---------------------------------------------------------------------
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Polygon as MPoly

    fig, ax = plt.subplots(figsize=(12, 8))
    secs = mesh_top.crossSections([((0, 0, -0.95), (0, 0, 1))])[0]
    for poly in secs:
        ax.plot([p.x for p in poly], [p.y for p in poly], color="0.6", lw=0.6)
    for w in tface.Wires:
        pts = w.discretize(Deflection=0.05)
        ax.add_patch(MPoly([(p.x, p.y) for p in pts], closed=True, fc="#c8d6ef", ec="#2b4c8c", lw=1.2, label="Traeger"))

    def rect(sh, c, lbl):
        b = sh.BoundBox
        ax.add_patch(Rectangle((b.XMin, b.YMin), b.XLength, b.YLength, fc=c, ec="k", alpha=0.75, label=lbl))

    rect(xiao, "#3a9b3a", "XIAO ESP32 (21x17.8)")
    rect(usbc, "#bbbbbb", "USB-C")
    rect(bat, "#e5b31c", "LiPo %gx%gx%g" % (P["BAT_T"], P["BAT_W"], P["BAT_L"]))
    rect(rx, "#2d6b2d", "Induktiv-RX-Platine")
    ax.add_patch(Circle((0, 0), P["COIL_OD"] / 2, fc="#d9822b", ec="k", alpha=0.6, label="RX-Spule Ø%g im Fenster" % P["COIL_OD"]))
    ax.add_patch(Circle((0, 0), 12.5, fill=False, ec="k", ls="--", label="Sichtfenster Ø25"))
    for (mx, my) in P["MAG_POS"]:
        ax.add_patch(Circle((mx, my), 4.2, fc="#888888", ec="k", alpha=0.7))
    b = neg_main.BoundBox
    ax.add_patch(Rectangle((-41, -P["USB_CB_W"] / 2), 41 - 37.5 + P["USB_CB_DEPTH"], P["USB_CB_W"], fc="red", alpha=0.4, label="USB-C Durchbruch"))
    ax.add_patch(Rectangle((37.5 - P["POGO_DEPTH"], -P["POGO_W"] / 2), P["POGO_DEPTH"], P["POGO_W"], fc="orange", alpha=0.5, label="Pogo (optional)"))
    ax.set_aspect("equal"); ax.set_xlim(-42, 42); ax.set_ylim(-28, 28); ax.grid(alpha=0.3)
    h, l = ax.get_legend_handles_labels()
    ax.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, fontsize=9)
    ax.set_title("Variante %s - Draufsicht (mm) - Gesamtdicke %.0f mm, Hohlraum %.1f mm%s%s" % (VARIANTE, 12 + S, 2 * ZC,
             (", rechte Zone %.1f mm" % (2 * (ZC + DP))) if DP > 0 else "", ", RX auf Akku gestapelt" if P["RX_STACK"] else ""))
    if DP > 0:
        ax.add_patch(Rectangle((dzx0, dzy0), dzx1 - dzx0, dzy1 - dzy0, fill=False, ec="purple", ls=":", lw=1.5, label="Tasche vertieft (+%.1f je Schale)" % DP))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_ANA, "layout_Variante_%s.png" % VARIANTE), dpi=90)
except Exception as e:
    print("Layout-Grafik uebersprungen:", e)

print("FERTIG ->", fc_path)
