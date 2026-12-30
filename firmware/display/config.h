// ===== Display unit settings (Elecrow CrowPanel 7.0 in, ESP32-S3) =====
#pragma once
// Keep your real details in config_local.h (not committed). Copy the lines you want to change there.
#if __has_include("config_local.h")
#include "config_local.h"
#endif

#ifndef WIFI_SSID
#define WIFI_SSID        "YOUR_WIFI_NAME"      // 2.4 GHz home network (same one as the station)
#endif
#ifndef WIFI_PASSWORD
#define WIFI_PASSWORD    "YOUR_WIFI_PASSWORD"
#endif
#ifndef STATION_HOST
#define STATION_HOST     "weatherstation"      // found with mDNS (weatherstation.local)
#endif
#ifndef STATION_IP
#define STATION_IP       ""                    // optional fallback, e.g. "192.168.1.50"
#endif

// ThingSpeak (free cloud charts). Make a channel with 8 fields and paste its WRITE API key.
// Leave empty to turn the upload off.
#ifndef THINGSPEAK_WRITE_KEY
#define THINGSPEAK_WRITE_KEY ""
#endif
#define UPLOAD_US_UNITS  1         // 1: upload F, mph, inches (pressure in mbar). 0: C, m/s, mm. Not affected by the on-screen unit toggle
#define UPLOAD_MS        60000UL   // free tier allows one update per 15 s and 3 million messages a year

#define POLL_MS          10000UL   // read /api/current
#define HISTORY_MS       300000UL  // refresh the 24 hour history (the station adds a point every 5 min)
#define TZ_POSIX         "EST5EDT,M3.2.0,M11.1.0"   // US Eastern
#define DEFAULT_US_UNITS true      // true: F, mph, inHg, in. false: C, m/s, hPa, mm. Changed on the Status screen.

// microSD (CrowPanel 7.0 in SPI pins)
#define SD_MOSI 11
#define SD_MISO 13
#define SD_SCK  12
#define SD_CS   10
