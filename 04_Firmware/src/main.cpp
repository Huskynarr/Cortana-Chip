// Firmware-Grundgerüst: AI-Chip-Umbau (XIAO ESP32-C6 / ESP32-S3)
//  - Akkuspannung (A0, 1M/1M-Teiler)
//  - Dock-/Ladeerkennung (D1, 5V über 100k/150k)
//  - Status-LED (LED_BUILTIN)
//  - optional ESP32-S3: USB-Massenspeicher (USB-MSC) auf der "ffat"-Partition
//  - optional NFC ST25DV (I2C) - Platzhalter
//
// UNGETESTET: Grundgerüst, vor Einsatz mit der echten Hardware prüfen.

#include <Arduino.h>

#ifndef ENABLE_USB_MSC
#define ENABLE_USB_MSC 0
#endif
#ifndef ENABLE_NFC
#define ENABLE_NFC 0
#endif

static const int PIN_VBAT = A0;   // Akku über 1M/1M
static const int PIN_DOCK = D1;   // 5V-Erkennung über 100k/150k
static const float VBAT_DIV = 2.0f;
static const float VBAT_EMPTY = 3.30f;
static const float VBAT_FULL = 4.15f;

// ---------------------------------------------------------------------------
#if ENABLE_USB_MSC
#include "USB.h"
#include "USBMSC.h"
#include "esp_partition.h"

USBMSC msc;
static const esp_partition_t *part = nullptr;
static const uint32_t BLOCK = 512;
static const uint32_t FLASH_SECTOR = 4096;
static uint8_t sectorBuf[FLASH_SECTOR];

static int32_t onRead(uint32_t lba, uint32_t offset, void *buffer, uint32_t bufsize) {
  if (esp_partition_read(part, lba * BLOCK + offset, buffer, bufsize) != ESP_OK) return -1;
  return bufsize;
}

// Flash nur sektorweise (4 KB) löschbar -> Read-Modify-Write
static int32_t onWrite(uint32_t lba, uint32_t offset, uint8_t *buffer, uint32_t bufsize) {
  uint32_t addr = lba * BLOCK + offset;
  uint32_t done = 0;
  while (done < bufsize) {
    uint32_t sec = (addr + done) & ~(FLASH_SECTOR - 1);
    uint32_t inSec = (addr + done) - sec;
    uint32_t n = min(bufsize - done, FLASH_SECTOR - inSec);
    if (esp_partition_read(part, sec, sectorBuf, FLASH_SECTOR) != ESP_OK) return -1;
    memcpy(sectorBuf + inSec, buffer + done, n);
    if (esp_partition_erase_range(part, sec, FLASH_SECTOR) != ESP_OK) return -1;
    if (esp_partition_write(part, sec, sectorBuf, FLASH_SECTOR) != ESP_OK) return -1;
    done += n;
  }
  return bufsize;
}

static bool onStartStop(uint8_t, bool, bool) { return true; }

static void setupMsc() {
  part = esp_partition_find_first(ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_DATA_FAT, "ffat");
  if (!part) { Serial.println("MSC: Partition 'ffat' fehlt"); return; }
  msc.vendorID("AI-CHIP");
  msc.productID("DataCrystal");
  msc.productRevision("1.0");
  msc.onRead(onRead);
  msc.onWrite(onWrite);
  msc.onStartStop(onStartStop);
  msc.mediaPresent(true);
  msc.begin(part->size / BLOCK, BLOCK);
  USB.begin();
  // Beim ersten Anstecken unter Windows als FAT formatieren.
}
#endif

// ---------------------------------------------------------------------------
float readVbat() {
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(PIN_VBAT);
  return (mv / 16.0f) / 1000.0f * VBAT_DIV;
}

int percent(float v) {
  float p = (v - VBAT_EMPTY) / (VBAT_FULL - VBAT_EMPTY) * 100.0f;
  return (int)constrain(p, 0.0f, 100.0f);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_DOCK, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  analogReadResolution(12);
#if ENABLE_USB_MSC
  setupMsc();
#endif
#if ENABLE_NFC
  // TODO: ST25DV per I2C (Wire.begin(); Adresse 0x53 Daten / 0x57 System)
#endif
}

void loop() {
  static uint32_t last = 0;
  const bool docked = digitalRead(PIN_DOCK);
  // LED: im Dock langsames "Atmen" (Laden), sonst kurzes Blinken alle 2 s
  // (bei XIAO-Boards ist die User-LED meist active-low)
  uint32_t t = millis();
  if (docked) {
    digitalWrite(LED_BUILTIN, ((t / 600) % 2) ? LOW : HIGH);
  } else {
    digitalWrite(LED_BUILTIN, (t % 2000) < 60 ? LOW : HIGH);
  }

  if (t - last > 5000) {
    last = t;
    float v = readVbat();
    Serial.printf("Akku %.2f V (%d %%) | Dock: %s\n", v, percent(v), docked ? "ja" : "nein");
    // TODO: bei < 3.4 V und nicht im Dock -> esp_deep_sleep_start() mit Wakeup auf PIN_DOCK
  }
  delay(20);
}
