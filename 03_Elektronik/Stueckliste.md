# Stückliste (BOM)

> **Wichtig:** Alle Maße im FreeCAD-Skript sind Datenblatt-/Schätzwerte. Teile nach Erhalt
> **mit dem Messschieber nachmessen** und die Parameter in `tools/freecad_macros/build_model.py` anpassen.

## Pflicht: USB-C (ESP), Akku, Induktion

| # | Teil | Maße (L×B×H mm) | Bemerkung |
|---|---|---|---|
| 1 | **Seeed XIAO ESP32-C6** *(Standard)* | 21 × 17,8 × ~3,6 | USB-C, LiPo-Lader eingebaut, **Keramikantenne onboard** |
| 1 alt. | **Seeed XIAO ESP32-S3** *(wenn USB-Stick-Modus gewünscht)* | 21 × 17,8 × ~3,6 | USB-OTG → kann als USB-Laufwerk erscheinen; **braucht externe Antenne (U.FL)**: kleine FPC-Antenne flach auf den Träger kleben |
| 2 | LiPo mit Schutzschaltung | **Var. O (Standard):** 301025 (3×10×25, ~60–80 mAh)<br>**Var. A:** 401015 (4×10×15, ~40–50 mAh)<br>**Var. B:** 401025 (4×10×25, ~80–100 mAh) | Kabelabgang zur Fenster-Seite |
| 3 | Induktiv-Empfänger (Qi-RX-Modul oder 5V-Induktionsset) | Platine ≤ 10 × 14 (O, B: auf dem Akku) bzw. ≤ 10 × 9 (A), ≤ 2,5 hoch;<br>Spule **Ø ≤ 27 mm**, ≤ 0,8 mm | Spule liegt im Sichtfenster |
| 4 | Ferritfolie | Ø 27, 0,1–0,3 mm | zwischen Spule und Innenleben |
| 5 | 2× Schottky-Diode SOD-123 (B5819W / SS14) | | Rückspeiseschutz |
| 6 | Widerstände 0603/0805: 2×1 MΩ, 100 kΩ, 150 kΩ; 1×100 nF | | Akku-/Dock-Messung |
| 7 | Litze 0,1–0,14 mm² (AWG 30–32), Kapton-Band | | Kabelkanäle 1,6 × 1,4 mm |
| 8 | Neodym-Magnete **Ø8 × 3 mm** | 8 Stk. (+4 bei Var. B für den Mittelrahmen) | passen in die vorhandenen Ø8,4-Bohrungen; **Polung beachten** |

## Optional

| Teil | Bemerkung |
|---|---|
| NFC passiv: NTAG215/216-Sticker rund Ø25 | Ohne Verbindung zum ESP. Wird per Handy beschrieben, z.B. mit einer URL oder vCard |
| NFC dynamisch: ST25DV04K + Ringantenne Ø≤27 | Handy und ESP lesen/schreiben denselben Speicher (I²C) |
| Magnet-Pogo-Buchse 2- oder 4-polig | Tasche 10,5 × 4,6 × 4,5 mm an der rechten Stirnseite (`OPTIONAL_*_Pogo.stl`) |
| Transluzente Fensterscheibe Ø25 | z.B. PETG natur/Resin, deckt Spule/Ferrit im Fenster ab |

> Einkaufslinks (Amazon) stehen in der Stückliste im [Haupt-README](../README.md#stückliste-mit-einkaufslinks).
