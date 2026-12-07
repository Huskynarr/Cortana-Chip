# Cortana-Chip: USB-C · Akku · Induktiv-Laden

Elektronik-Umbau für das 3D-Druck-Modell **„Halo Cortana AI Chip“** (MakerWorld, Modell 1482318):
ESP32 mit USB-C, LiPo-Akku und kabellosem Laden. Optional kommen USB-Speicher, NFC und Magnet-Pogo-Pins dazu.
Die Außenform bleibt originalgetreu (100 %, 77 × 50 × 12 mm).

> Fan-Projekt ohne Verbindung zu Microsoft, 343 Industries oder dem Urheber des Modells.
> Die **Original-STLs sind nicht enthalten** (Lizenz des Urhebers), siehe [`00_Original/README.md`](00_Original/README.md).

![Layout Variante O](01_Analyse/layout_Variante_O.png)

---

## Inhalt

1. [Überblick & Varianten](#überblick--varianten)
2. [Stückliste mit Einkaufslinks](#stückliste-mit-einkaufslinks)
3. [Verdrahtung](#verdrahtung)
4. [CAD: FreeCAD-Modell erzeugen](#cad-freecad-modell-erzeugen)
5. [Drucken: Negativ-Teile im Slicer](#drucken-negativ-teile-im-slicer)
6. [Montage](#montage)
7. [Firmware](#firmware)
8. [Optionen: USB-Speicher / TransferJet, NFC, Pogo](#optionen)
9. [Ordnerstruktur](#ordnerstruktur)
10. [Offene Punkte](#offene-punkte)

---

## Überblick & Varianten

### Vermessung des Originals

* **Schalen:** Top und Bottom sind **identische Schalen** von je 75 × 50 × 6 mm. Zusammengesetzt ist der Chip 12 mm dick.
* **Hohlraum:** Jede Schale hat innen eine Tasche von 60,4 × 34,4 × 2,6 mm. Zusammen ergibt das einen **Hohlraum von 60 × 34 × 5,2 mm**
  (im Original gefüllt von `Inner.stl`).
* **Sichtfenster:** In der Mitte liegt ein durchgehendes Fenster mit Ø25 mm. Seine Lippe ragt 0,7 mm in den Hohlraum.
* **Magnete:** Jede Schale hat 4 Bohrungen Ø8,4 × 3,1 mm für Magnete Ø8×3 mm. Sie halten die Schalen zusammen.
* **USB-C links:** Die linke Stirnwand ist nur 2,3 mm dick. Dort sitzt der **USB-C-Port**, passend zum „Kontakt“-Ende des Chips.
* **Pogo rechts (optional):** Die rechte Stirnwand ist 12 mm massiv. Dort ist Platz für eine **Magnet-Pogo-Buchse**.
* **Ausschnitte per Slicer:** Die STLs bestehen aus rund 1.900 überlappenden, offenen Teilkörpern. Boolesche Operationen in CAD
  scheitern daran. Die Ausschnitte in den Schalen werden deshalb als **Negativ-Teile im Slicer** abgezogen.

### Varianten

Für die Originalgröße gibt es keine offizielle Vorgabe. Replikate liegen bei etwa 70–75 × 44–48 × 10 mm.
Deshalb bleibt das Modell bei **100 %**.

| | **O – originalgetreu** *(Standard)* | A – minimal | B – +3 mm Mittelrahmen |
|---|---|---|---|
| Gesamtdicke / Optik | **12 mm, außen unverändert** | 12 mm, außen unverändert | 15 mm, sichtbarer Rahmen |
| Eingriff innen | Taschenboden rechts je Schale −0,6 mm (Restwand ≥ 0,80 mm, gemessen) | keiner | keiner |
| Akku | 301025, ~60–80 mAh | 401015, ~40–50 mAh | 401025, ~80–100 mAh |
| Induktiv-RX-Platine | auf dem Akku, ≤ 10 × 14 × 2,5 mm | neben dem Akku, ≤ 10 × 9 mm | auf dem Akku, ≤ 10 × 14 mm |

Das gilt für alle Varianten:
- Der XIAO sitzt links, der USB-C-Port zeigt zur Stirnseite.
- Die Empfängerspule (Ø27) liegt im Sichtfenster. Geladen wird über die Bottom-Seite.
- Optional liegt eine NFC-Antenne oben im Fensterstapel.

---

## Stückliste mit Einkaufslinks

> **Transparenz:** Die Amazon-Links sind Affiliate-Links. Als Amazon-Partner verdiene ich an qualifizierten
> Verkäufen. Für dich ändert sich am Preis nichts.
>
> Die Links führen zur Amazon-Suche nach dem **konkreten Produkt bzw. der exakten Typbezeichnung**.
> Angebote und Händler wechseln dort häufig. **Vor dem Kauf die Maße im Angebot prüfen** und die Teile nach
> Erhalt nachmessen. Die Werte trägst du dann in `tools/freecad_macros/build_model.py` ein.

### Pflicht: USB-C (ESP), Akku, Induktion

| # | Teil | Maße (mm) | Menge | Link | Bemerkung |
|---|---|---|---|---|---|
| 1 | **Seeed Studio XIAO ESP32-C6** *(Standard)* | 21 × 17,8 × ~3,6 | 1 | [Amazon](https://www.amazon.de/s?k=Seeed+Studio+XIAO+ESP32C6&tag=huskyblog04-21) | USB-C, LiPo-Lader und Keramikantenne onboard |
| 1 alt. | **Seeed Studio XIAO ESP32-S3** *(für USB-Stick-Modus)* | 21 × 17,8 × ~3,6 | 1 | [Amazon](https://www.amazon.de/s?k=Seeed+Studio+XIAO+ESP32S3&tag=huskyblog04-21) | USB-OTG; **braucht externe U.FL-Antenne** (siehe #10) |
| 2 | **LiPo 301025** 3,7 V mit Schutzschaltung *(Var. O)* | 3 × 10 × 25 | 1 | [Amazon](https://www.amazon.de/s?k=LiPo+Akku+301025+3.7V&tag=huskyblog04-21) | Kabel zur Fensterseite |
| 2a | LiPo 401015 *(Var. A)* | 4 × 10 × 15 | 1 | [Amazon](https://www.amazon.de/s?k=LiPo+Akku+401015+3.7V&tag=huskyblog04-21) | |
| 2b | LiPo 401025 *(Var. B)* | 4 × 10 × 25 | 1 | [Amazon](https://www.amazon.de/s?k=LiPo+Akku+401025+3.7V&tag=huskyblog04-21) | |
| 3 | **Wireless-Charging-Empfängermodul 5 V** (Qi oder Set Sender + Empfänger) | Spule **Ø ≤ 27**, ≤ 0,8 dick; Platine ≤ 10 × 14 × 2,5 | 1 | [Amazon (Qi-Empfänger)](https://www.amazon.de/s?k=Qi+Wireless+Charging+Receiver+Modul+5V+Spule&tag=huskyblog04-21) · [Amazon (Set Sender+Empfänger)](https://www.amazon.de/s?k=Wireless+Charging+Modul+Sender+Empf%C3%A4nger+5V+Set&tag=huskyblog04-21) | **Spulendurchmesser prüfen!** Ein Set mit eigenem Sender ist am zuverlässigsten |
| 4 | **Ferritfolie** (NFC/Wireless-Abschirmung), selbstklebend | 0,1–0,3 dick, auf Ø27 zuschneiden | 1 | [Amazon](https://www.amazon.de/s?k=Ferritfolie+NFC+Abschirmung+selbstklebend&tag=huskyblog04-21) | zwischen Spule und Innenleben |
| 5 | **Schottky-Diode B5819W** (SOD-123) | – | 2 | [Amazon](https://www.amazon.de/s?k=B5819W+SOD-123+Schottky+Diode&tag=huskyblog04-21) | Rückspeiseschutz |
| 6 | **SMD-Widerstand-Sortiment 0805** | – | 1 | [Amazon](https://www.amazon.de/s?k=SMD+Widerstand+Sortiment+0805&tag=huskyblog04-21) | benötigt: 2 × 1 MΩ, 100 kΩ, 150 kΩ |
| 6a | **SMD-Kondensator 100 nF 0805** | – | 1 | [Amazon](https://www.amazon.de/s?k=SMD+Kondensator+Sortiment+0805&tag=huskyblog04-21) | Akku-Messteiler |
| 7 | **Silikonlitze AWG 30** | – | 1 | [Amazon](https://www.amazon.de/s?k=Silikonlitze+AWG+30&tag=huskyblog04-21) | Kabelkanäle 1,6 × 1,4 mm |
| 7a | **Kapton-Klebeband** | – | 1 | [Amazon](https://www.amazon.de/s?k=Kapton+Klebeband+Polyimid&tag=huskyblog04-21) | Isolation |
| 8 | **Neodym-Scheibenmagnete 8 × 3 mm, N45** | Ø8 × 3 | 8 (+4 bei Var. B) | [Amazon](https://www.amazon.de/s?k=Neodym+Magnete+8x3+mm+N45&tag=huskyblog04-21) | **Polung beachten** |

### Optional

| # | Teil | Link | Bemerkung |
|---|---|---|---|
| 9 | **NFC-Sticker NTAG215, rund Ø25 mm** (passiv) | [Amazon](https://www.amazon.de/s?k=NTAG215+NFC+Sticker+25mm+rund&tag=huskyblog04-21) | per Handy beschreibbar, ohne ESP-Anbindung |
| 9a | **ST25DV04K** NFC-Dynamic-Tag (I²C) | [Amazon](https://www.amazon.de/s?k=ST25DV04K+NFC+Modul&tag=huskyblog04-21) | ESP und Handy teilen sich den Speicher |
| 10 | **2,4-GHz-FPC-Antenne U.FL (IPEX)** | [Amazon](https://www.amazon.de/s?k=2.4GHz+FPC+Antenne+IPEX+U.FL&tag=huskyblog04-21) | nur für XIAO ESP32-S3 |
| 11 | **Magnetischer Pogo-Pin-Steckverbinder 2-polig** | [Amazon](https://www.amazon.de/s?k=magnetischer+Pogo+Pin+Steckverbinder+2+polig&tag=huskyblog04-21) | Tasche 10,5 × 4,6 × 4,5 mm |
| 12 | **PETG-Filament transparent** | [Amazon](https://www.amazon.de/s?k=PETG+Filament+transparent+1.75mm&tag=huskyblog04-21) | Fensterscheibe/Diffusor Ø25 |
| 13 | **Qi-Ladepad** (falls kein Set mit Sender) | [Amazon](https://www.amazon.de/s?k=Qi+Ladepad+kabellos&tag=huskyblog04-21) | |

### Werkzeug

| Teil | Link |
|---|---|
| Digitaler Messschieber | [Amazon](https://www.amazon.de/s?k=digitaler+Messschieber+150mm&tag=huskyblog04-21) |
| Lötstation mit feiner Spitze | [Amazon](https://www.amazon.de/s?k=L%C3%B6tstation+feine+Spitze&tag=huskyblog04-21) |
| Flussmittel / Lötzinn 0,5 mm | [Amazon](https://www.amazon.de/s?k=L%C3%B6tzinn+0.5mm+Flussmittel&tag=huskyblog04-21) |

---

## Verdrahtung

```
                 USB-C (am XIAO, linke Stirnseite)
                        │ VBUS
                        ▼
   Induktiv-RX ──►|── ┬─► XIAO 5V-Pin ──► Lade-IC auf dem XIAO ──► BAT+/BAT− Pads ──► LiPo (mit Schutzschaltung!)
   (5 V Ausgang)  D1  │
   Pogo + (opt.) ─►|──┘        D1, D2 = Schottky B5819W (kein Rückspeisen bei USB + Ladeschale gleichzeitig)
                  D2

   Dock-Erkennung:  5V ── 100k ──┬── D1        Akku-Messung:  BAT+ ── 1M ──┬── A0
                                150k                                      1M  (+100 nF)
                                 │                                         │
                                GND                                       GND

   NFC (optional, ST25DV04K):  SDA → D4 · SCL → D5 · GPO → D2 · VCC → 3V3 · GND
```

| XIAO-Pin | Funktion |
|---|---|
| 5V | Eingang Induktiv-RX / Pogo (über Schottky) → eingebautes Lade-IC |
| BAT+ / BAT− (Pads Unterseite) | LiPo |
| A0 | Akkuspannung (1M/1M-Teiler, Messwert × 2) |
| D1 | Dock-/Ladeerkennung (5 V → 3,0 V) |
| D2 / D4 / D5 | NFC GPO / SDA / SCL (optional) |

Hinweise:
* **Nur LiPos mit Schutzschaltung verwenden.** Das XIAO lädt mit festem Strom (bis ca. 100 mA).
* **Spulenausrichtung:** Die Spule liegt im Fenster auf der unteren Lippe. Die Ferritfolie liegt darüber, zur Elektronik hin.
* **Qi und NFC:** Viele Qi-Ladeschalen laden nicht, wenn sie einen NFC-Tag erkennen. Deshalb zuerst testen.

---

## CAD: FreeCAD-Modell erzeugen

Voraussetzungen: **FreeCAD 26.x** und die Original-STLs in `00_Original/`.

```powershell
$env:CORTANA_VARIANTE="O"   # oder A / B
& "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" tools\freecad_macros\build_model.py
```

Alternativ in FreeCAD: **Makro → Makros… → `build_model.py` → Ausführen**. In der GUI werden die Teile dabei auch eingefärbt.

Das Skript erzeugt:
* `02_FreeCAD/Cortana_Elektronik_Variante_X.FCStd`: Baugruppe mit Original-Schalen, Träger, Negativ-Körpern und Elektronik-Platzhaltern
* `05_Export_Druck/Variante_X/`: `Traeger.stl/.step`, `Distanzring_Fenster.stl`, `Negativ_Top.stl`, `Negativ_Bottom.stl`,
  `OPTIONAL_*_Pogo.stl` und bei Variante B zusätzlich `Mittelrahmen.stl`
* `01_Analyse/layout_Variante_X.png` und `build_report_X.txt` mit der Kollisionsprüfung

Alle Bauteilmaße stehen als Parameter am Anfang von `build_model.py`.

Empfohlene Addons aus dem [offiziellen Addon-Index](https://github.com/FreeCAD/Addons):
- **3D_Printing_Tools**
- **MeshRemodel**
- **fasteners**
- **kicadStepUpMod**

Details dazu stehen in [`06_Doku/FreeCAD_Addons.md`](06_Doku/FreeCAD_Addons.md).

---

## Drucken: Negativ-Teile im Slicer

Die `Negativ_*.stl` liegen **exakt im Koordinatensystem** der jeweiligen Original-Schale.
In Bambu Studio oder OrcaSlicer gehst du so vor:

1. `Top.stl` **und** `Negativ_Top.stl` gleichzeitig importieren, optional auch `OPTIONAL_Negativ_Top_Pogo.stl`.
2. Die Frage *„Als einzelnes Objekt mit mehreren Teilen laden?“* mit **Ja** beantworten.
3. Rechtsklick auf das Negativ-Teil → **Typ ändern → Negatives Teil**.
4. Mit `Bottom.stl` und `Negativ_Bottom.stl` genauso verfahren.
5. Die Vorschau prüfen:
   - Links in der Trennfläche ist der USB-C-Durchbruch zu sehen.
   - Die linke Tasche ist erweitert.
   - Bei Variante O ist die rechte Tasche vertieft.

| Datei | Hinweis |
|---|---|
| `Traeger.stl` | PETG/PLA, 0,12–0,16 mm Schichthöhe, flach |
| `Distanzring_Fenster.stl` | flach |
| Schalen (Var. O) | Restwand 0,8 mm unter den Zierrillen → mindestens 2 Wandlinien, nicht schleifen |

Ausführlicher: [`06_Doku/Druck_und_Slicer.md`](06_Doku/Druck_und_Slicer.md)

---

## Montage

1. **Magnete:** Magnete Ø8×3 einkleben. Die Polung so wählen, dass sich Top und Bottom anziehen.
2. **Fensterstapel:** Die Spule mit der Ladeseite nach unten auf die untere Fensterlippe legen. Darauf folgen Ferrit, Distanzring und optional die NFC-Antenne.
3. **Elektronik einsetzen:**
   - XIAO in die linke Tasche, USB-C zur Stirnseite.
   - Akku rechts, die RX-Platine darauf.
   - Litzen in die Kanäle legen.
4. **USB-C testen:** Vor dem Schließen einen Stecker testweise einstecken. Er muss voll einrasten.

---

## Firmware

PlatformIO-Projekt in [`04_Firmware/`](04_Firmware/) mit den Umgebungen `xiao_c6` und `xiao_s3`.
Es ist ein **ungetestetes Grundgerüst** und kann Folgendes:
- Akkuspannung messen
- Dock bzw. Ladeschale erkennen
- Status-LED ansteuern
- beim S3 optional als USB-Massenspeicher auftreten

```bash
cd 04_Firmware
pio run -e xiao_c6 -t upload     # bzw. -e xiao_s3
pio device monitor
```

---

## Optionen

* **USB-Speicher statt TransferJet:** TransferJet (Sony) ist eingestellt, Module für Bastler gibt es nicht.
  Als Ersatz erscheint der **XIAO ESP32-S3** am USB-C-Port als USB-Laufwerk (rund 5,9 MB). Daten lassen sich außerdem per WLAN oder BLE übertragen.
* **NFC:** Entweder ein passiver NTAG215-Sticker oder ein ST25DV04K, der per I²C mit dem ESP verbunden ist.
* **Magnet-Pogo:** Die Tasche sitzt in der rechten Stirnseite. Darüber wird mit 5 V über die Schottky-Diode D2 geladen.

Details: [`06_Doku/Optionen_TransferJet_NFC_Pogo.md`](06_Doku/Optionen_TransferJet_NFC_Pogo.md)

---

## Ordnerstruktur

| Ordner | Inhalt |
|---|---|
| `00_Original/` | Platz für die Original-STLs (nicht im Repo) |
| `01_Analyse/` | Vermessung (`stl_analyse.json`, `z_schnitte.json`), Layout-Grafiken, Build-Reports |
| `02_FreeCAD/` | erzeugte `.FCStd`-Dateien (nicht im Repo, enthalten die Original-Netze) |
| `03_Elektronik/` | `Stueckliste.md`, `Verdrahtung.md` |
| `04_Firmware/` | PlatformIO-Projekt |
| `05_Export_Druck/` | druckfertige eigene Teile und Negativ-Teile je Variante |
| `06_Doku/` | Slicer, Optionen, FreeCAD-Addons |
| `tools/freecad_macros/` | `build_model.py` (Hauptskript), Analyse-Skripte |

---

## Offene Punkte

- [ ] Reale Bauteilmaße eintragen (XIAO-Gesamthöhe, Akku, RX-Platine, Spule)
- [ ] Testdruck nur des linken Endes (USB-C-Passung)
- [ ] Ladeschale testen: lädt sie durch die Bottom-Schale? Und auch noch mit NFC-Antenne?
- [ ] Dock/Ladestation mit Magnet-Pogo konstruieren
- [ ] Firmware: Deep-Sleep, NFC, BLE/WLAN-Übertragung
