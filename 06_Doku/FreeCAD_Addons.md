# FreeCAD 26.3 – installierte Addons

Quelle: offizieller Addon-Index https://github.com/FreeCAD/Addons (`Data/Index.json`).
Installiert per `git clone --depth 1` nach `%APPDATA%\FreeCAD\v26-3\Mod\`. Das ist der Ordner, den auch der
Addon Manager verwendet. Updates daher über **Werkzeuge → Addon Manager** oder per `git pull` im jeweiligen Ordner.

| Addon | Zweck in diesem Projekt |
|---|---|
| **3D_Printing_Tools** | STL prüfen/reparieren, Mesh → Solid für einfache Netze |
| **MeshRemodel** | Kanten/Punkte der Original-STLs als Skizzen-Referenz übernehmen (z.B. für das Dock) |
| **fasteners** | Normteile (Schrauben, Gewindeeinsätze), falls die Magnete durch Schrauben ersetzt werden |
| **kicadStepUpMod** | Platinen zwischen KiCad und FreeCAD austauschen (eigene RX-/NFC-Platine, Kollisionsprüfung) |

Nach dem ersten FreeCAD-Start erscheinen die Workbenches in der Workbench-Auswahl.
Fragt FreeCAD nach Python-Abhängigkeiten, diese über den Addon Manager installieren.

## Projekt-Makros (`tools/freecad_macros/`)

| Makro | Funktion |
|---|---|
| `build_model.py` | **Hauptskript.** Erzeugt die Baugruppe (.FCStd), den Träger, die Negativ-Teile und die Layout-Grafik. Parameter am Dateianfang |
| `analyse_stl.py` | Maße und Volumen der Original-STLs |
| `schnitte_stl.py` | Z-Schnitte (Taschentiefen) |
| `heightmap.py` | Höhenkarten-PNG |

GUI: **Makro → Makros…** → Ordner `tools/freecad_macros` wählen → `build_model.py` → *Ausführen*.
In der GUI werden die Teile dabei auch eingefärbt. Die Variante wird über die Umgebungsvariable `CORTANA_VARIANTE`
(Standard **B**) oder direkt im Skript gesetzt.
