# Optionen: USB-Speicher / TransferJet, NFC, Magnet-Pogo

## USB-Speicher statt TransferJet

TransferJet (Sony, Nahfeld-Datenübertragung mit 4,48 GHz) ist praktisch eingestellt. Module für Bastler
sind nicht erhältlich. Empfohlene Alternativen:

* **XIAO ESP32-S3 als USB-Stick (USB-MSC):** Am USB-C-Port erscheint der Chip als Laufwerk
  (≈5 MB im internen Flash). Die Firmware enthält das bereits (`env:xiao_s3`, Schalter `ENABLE_USB_MSC`).
* **Drahtlos:** Datei-Übertragung per WLAN-Weboberfläche oder BLE (beide Boards).

Mit dem ESP32-C6 geht kein USB-MSC, weil er nur USB-Serial/JTAG hat. Er bietet dafür WLAN 6, BLE, Thread und Zigbee.

## NFC

* **Passiv (einfach):** Runder NTAG-Sticker Ø25 als oberste Lage im Fensterstapel. Das Handy schreibt
  z.B. eine URL darauf. Keine Verbindung zum ESP nötig.
* **Dynamisch:** ST25DV04K mit Ringantenne, per I²C am ESP (D4/D5, GPO an D2). Der ESP kann z.B. Statusdaten
  hineinschreiben, die das Handy dann liest.
* **Konflikt mit Qi:** Ferrit zwischen den Antennen ist Pflicht. Manche Qi-Ladeschalen verweigern trotzdem
  das Laden („NFC-Kartenschutz“). Deshalb zuerst testen.

## Magnet-Pogo-Pins

* `OPTIONAL_Negativ_Top_Pogo.stl` / `..._Bottom_Pogo.stl` (bei Var. B zusätzlich `OPTIONAL_Mittelrahmen_mit_Pogo.stl`)
  schneiden eine Tasche von 10,5 × 4,6 × 4,5 mm in die massive rechte Stirnseite, plus Kabelkanal zum Innenraum.
* Belegung: 2-polig (5V/GND) zum Laden, 4-polig (5V/GND/D+/D−) wäre auch für Daten möglich. D+/D− müssten dann
  aber an den USB-C-Leitungen des XIAO abgegriffen werden. Das ist fummelig und wird nicht empfohlen.
* 5V über Schottky D2 auf den 5V-Pin (siehe `03_Elektronik/Verdrahtung.md`).
* Die vorhandenen 8 Verschluss-Magnete halten die Schalen. Eine Lade-/Dockingstation kann eigene Magnete
  für die Ausrichtung bekommen (nächster Schritt: Dock im FreeCAD-Modell konstruieren).
