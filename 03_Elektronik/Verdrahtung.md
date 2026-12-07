# Verdrahtung

## Blockschaltbild

```
                 USB-C (am XIAO, linke Stirnseite)
                        │ VBUS
                        ▼
   Induktiv-RX ──►|── ┬─► XIAO 5V-Pin ──► Lade-IC auf dem XIAO ──► BAT+/BAT− Pads ──► LiPo (mit Schutzschaltung!)
   (5 V Ausgang)  D1  │
                      │
   Pogo + (opt.) ─►|──┘        (D1, D2 = Schottky, z.B. B5819W / SS14: verhindern Rückspeisung,
                  D2            wenn USB-C und Ladeschale gleichzeitig angeschlossen sind)

   VIN-Erkennung:  5V-Schiene ── 100k ──┬── D1 (GPIO, "Dock erkannt")
                                        150k
                                        │
                                       GND

   Akku-Messung:   BAT+ ── 1M ──┬── A0
                                1M   (+100 nF nach GND)
                                │
                               GND

   NFC (optional, ST25DV04K):  SDA → D4 · SCL → D5 · GPO → D2 · VCC → 3V3 · GND
```

## Pinbelegung (XIAO ESP32-C6 und ESP32-S3 identisch über Arduino-Namen)

| XIAO-Pin | Funktion | Bemerkung |
|---|---|---|
| 5V | Eingang von Induktiv-RX / Pogo (über Schottky) | Speist das eingebaute Lade-IC |
| BAT+ / BAT− (Pads Unterseite) | LiPo | Kabel flach verlegen, Traeger hat 0,6 mm Freiraum |
| A0 (D0) | Akkuspannung über 1M/1M-Teiler | Messwert × 2 |
| D1 | Dock-/Ladeerkennung (5V über 100k/150k) | 5 V → 3,0 V |
| D2 | NFC-GPO (Feld erkannt / Schreibvorgang) | optional |
| D4 / D5 | I²C SDA / SCL für NFC | optional |
| 3V3 / GND | Versorgung NFC | |

## Hinweise

* **Ladestrom:** Die Lade-ICs der XIAO-Boards laden mit festem Strom von bis zu ~100 mA.
  Bei Variante A (≈40–50 mAh) sind das 2 C. Deshalb **nur LiPos mit Schutzschaltung (PCM)** verwenden
  und Variante B (≈80–100 mAh) bevorzugen. Den genauen Ladestrom im Seeed-Datenblatt bzw. -Schaltplan
  des gekauften Boards nachsehen.
* **Akku-Messteiler:** 1 MΩ/1 MΩ zieht dauerhaft ca. 2 µA. Höhere Werte ergeben zu ungenaue ADC-Messungen.
* **Spule:** Die RX-Spule liegt im Sichtfenster auf der unteren Fensterlippe, darüber Ferritfolie
  (zum Akku/zur Elektronik hin!). Geladen wird mit der **Bottom-Seite nach unten** auf der Ladeschale.
* **Qi und NFC:** Viele Qi-Ladeschalen erkennen NFC-Tags als „Fremdkörper/Karte“ und laden dann nicht.
  Deshalb sitzt die NFC-Antenne auf der Top-Seite, mit Ferrit zwischen beiden Antennen. Trotzdem gilt: erst testen,
  im Zweifel NFC weglassen oder einen einfachen 5V-Induktionsset (Sender + Empfänger) statt Qi nutzen.
