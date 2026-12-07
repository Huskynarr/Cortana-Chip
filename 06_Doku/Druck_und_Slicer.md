# Drucken: Negativ-Teile im Slicer (Bambu Studio / OrcaSlicer)

Die Original-STLs lassen sich nicht sauber boolesch bearbeiten (siehe README). Deshalb zieht der
**Slicer** die Ausschnitte ab. Die Dateien `Negativ_*.stl` liegen **exakt im Koordinatensystem**
der jeweiligen Original-Schale.

## Ablauf (Bambu Studio, OrcaSlicer analog)

1. `00_Original/Top.stl` **und** `05_Export_Druck/Variante_X/Negativ_Top.stl` (ggf. zusätzlich
   `OPTIONAL_Negativ_Top_Pogo.stl`) **gleichzeitig** importieren (Mehrfachauswahl im Dateidialog).
2. Auf die Frage *„Als einzelnes Objekt mit mehreren Teilen laden?“* mit **Ja** antworten.
   Dadurch bleiben die Positionen relativ zueinander erhalten.
3. In der Objektliste mit Rechtsklick auf das Negativ-Teil → **Typ ändern → Negatives Teil**.
4. In der Vorschau (Slice) kontrollieren: USB-C-Durchbruch links in der Trennfläche, die Tasche ist links erweitert.
5. Mit `Bottom.stl` + `Negativ_Bottom.stl` genauso verfahren.

Falls die Frage nicht erscheint: beide Teile auswählen → *Zusammenführen/Assemble*. Prüfen,
ob der rote Körper bündig an der linken Stirnseite der Schale sitzt (X = −41 … −13,7 mm).

## Neue Teile

| Datei | Material | Ausrichtung |
|---|---|---|
| `Traeger.stl` | PETG/PLA, 0,12–0,16 mm Schichthöhe | flach, wie exportiert |
| `Distanzring_Fenster.stl` | beliebig | flach |
| `Mittelrahmen.stl` (nur Var. B) | wie die Schalen | flach |
| Schalen | wie Original-Modell | Trennfläche nach unten (Original) |

## Montage

1. Magnete Ø8×3 einkleben (Polung so wählen, dass Top und Bottom sich anziehen; bei Var. B auch im Mittelrahmen).
2. Spule (Seite zur Ladeschale nach unten) auf die untere Fensterlippe legen, darüber Ferrit, darüber den Distanzring
   und optional die NFC-Antenne.
3. XIAO in die linke Tasche einsetzen (USB-C zur Stirnseite), Akku und RX in die rechte Zone, Litzen in die Kanäle.
4. Vor dem Schließen: USB-C-Stecker testweise einstecken. Er muss voll einrasten.
