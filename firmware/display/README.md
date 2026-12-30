# Touch display (Elecrow CrowPanel ESP32 7.0 in)

An indoor 800x480 touchscreen that reads the weather station over Wi-Fi, logs to a microSD card, and uploads
to ThingSpeak so the data can be read away from home. It does **not** need a Pi.

**Status: written but not compiled or run on hardware.** Expect a round of fixes on first upload (see Troubleshooting).

## What it does
- **Now:** tiles for temperature, humidity, pressure and trend, rain, UV, next tide, and wind with a compass. Tap a tile to swap F/mph/inHg/in and C/m/s/hPa/mm.
- **Charts:** temperature, humidity, pressure, wind (avg and gust), rain, UV. Ranges 1h, 3h, 6h, 12h, 24h from the station's history; 7d from the SD log. Touch or drag on a chart to read exact values.
- **Status:** Wi-Fi, station address, sensor health, SD card, ThingSpeak result.
- **SD log:** `/wx/log_YYYYMMDD.csv` (one row a minute) and `/wx/hourly.csv` (used by the 7 day chart). Open them on a computer.
- **ThingSpeak upload** once a minute (needs the display and station on, and internet).

## ThingSpeak setup (free)
1. Make an account at thingspeak.com and create a channel with these 8 fields:
   1 Temperature F, 2 Humidity %, 3 Pressure mbar, 4 Wind avg mph, 5 Gust mph, 6 Wind dir deg, 7 Rain today in, 8 UV index. (Set `UPLOAD_US_UNITS 0` in config.h for C, m/s and mm instead.)
2. Open the channel's *API Keys* tab and copy the **Write API Key**.
3. Put it in `config_local.h`: `#define THINGSPEAK_WRITE_KEY "XXXXXXXXXXXXXXXX"`.
4. Keep the channel private and view it while signed in (the ThingSpeak app or website). Free limits: one update per 15 s, 3 million messages a year (this uses about 525,000).
If the display is off or the home internet is down, no data is uploaded for that time. The SD log keeps the station data only while the display is on.

## Build
Create `config_local.h` next to `config.h` (it is git-ignored):
```
#define WIFI_SSID "your 2.4 GHz network"
#define WIFI_PASSWORD "your password"
#define THINGSPEAK_WRITE_KEY "your write key"
```
**Arduino IDE:** install *esp32 by Espressif* (3.x), then libraries **LovyanGFX** and **ArduinoJson (v7)**. Board: *ESP32S3 Dev Module*, PSRAM *OPI PSRAM*, Flash 4MB, Partition *Default 4MB*, USB CDC On Boot *Disabled*. Open `display.ino`, upload over the USB-C UART port.
**PlatformIO:** `pio run -t upload` in this folder (`platformio.ini` is included).
Your Wi-Fi details, ThingSpeak key and station IP are saved in the display's flash the first time you upload with real values, so later uploads with the stock files (placeholders) keep them. To change one, put the new value in `config_local.h` and upload again.
Insert a FAT32 microSD card before power-up.

## Troubleshooting
- **Blank, shifted or noisy screen, or a boot loop:** the panel pins and timings are in `display_config.h`. Elecrow has shipped several hardware revisions, so compare that file with the example code for your board's printed version.
- **Taps land mirrored or upside down:** change `TOUCH_ROTATION` in `display_config.h` (try 4, 2 or 6).
- **"Station not found":** set `STATION_IP` in `config_local.h`. The display finds the station with mDNS (`weatherstation.local`).
- **Charts empty after the station reboots:** the station keeps its 24 h history in RAM, so it restarts empty. The 7d chart uses the SD log.
