// ===== Rev 1 weather station: settings you edit =====
#pragma once

// ---- Wi-Fi (home network, 2.4 GHz) ----
#define WIFI_SSID      "YOUR_WIFI_NAME"
#define WIFI_PASSWORD  "YOUR_WIFI_PASSWORD"
#define HOSTNAME       "weatherstation"   // reach it at http://weatherstation.local
#define AP_SSID        "WeatherStation"   // own hotspot if home Wi-Fi is gone for 60 s
#define AP_PASSWORD    "change-me-ap1"    // 8+ characters; hotspot dashboard is http://192.168.4.1
#define OTA_PASSWORD   "change-me-ota"    // password for wireless updates

// ---- Time zone (POSIX string). Default is US Eastern. Examples:
//   Central  "CST6CDT,M3.2.0,M11.1.0"   Mountain "MST7MDT,M3.2.0,M11.1.0"
//   Pacific  "PST8PDT,M3.2.0,M11.1.0"   Arizona  "MST7"
#define TZ_POSIX       "EST5EDT,M3.2.0,M11.1.0"

// ---- Your site ----
#define ALTITUDE_M     0.0f   // metres above sea level, used to convert pressure to sea level

// ---- Tides (NOAA predictions, needs home internet) ----
// Mattapoisett Harbor, MA is NOAA station 8447531 (a subordinate station referenced to Newport, RI).
// For another place, find its 7-digit ID at tidesandcurrents.noaa.gov.
#define TIDE_STATION   "8447531"
#define TIDE_NAME      "Mattapoisett Harbor, MA"
#define TIDE_REFRESH_MS  (6UL * 3600UL * 1000UL)   // download new predictions every 6 hours

// ---- Pins (Seeed XIAO ESP32-C3, Rev 1 wiring) ----
#define PIN_VANE   D1   // wind vane, analog
#define PIN_ANEMO  D2   // anemometer reed switch
#define PIN_RAIN   D3   // rain gauge reed switch
// I2C: SDA = D4, SCL = D5 (default Wire pins)

// ---- I2C addresses ----
#define BMP_ADDR   0x47   // BMP580 (0x46 if the address jumper is changed)

// ---- Wind vane ----
// Rev 1: 10 k pull-up to 3.3 V, and a 30 k resistor (3 x 10 k) in parallel with the vane.
// If the direction is wrong, open http://weatherstation.local/api/debug and compare vane_ohm
// with the table in wx_math.h (N should read about 33000).
#define VANE_PULLUP_OHMS   10000.0f
#define VANE_PARALLEL_OHMS 30000.0f
#define VANE_VCC_MV        3300.0f
#define VANE_OFFSET_DEG    180.0f   // vane mounted 180 degrees from north; add/subtract if it is off by another amount

// ---- Sensor calibration ----
#define ANEMO_KMH_PER_HZ   2.4f     // SEN-15901: 1 closure per second = 2.4 km/h
#define RAIN_MM_PER_TIP    0.2794f  // SEN-15901 bucket
#define TEMP_OFFSET_C      0.0f
#define RH_OFFSET          0.0f

// ---- LTR390 window factors (bare sensor ÷ sensor behind the PTFE window) ----
// 1.0 means no correction. Set after comparing with a reference, see the paper.
#define UV_WFAC    1.0f
#define ALS_WFAC   1.0f

// ---- Timing ----
#define SENSOR_PERIOD_MS   1000UL     // temperature, humidity, pressure
#define LIGHT_PERIOD_MS    5000UL     // UV and light (takes about 0.6 s)
#define HISTORY_PERIOD_S   300        // one chart point every 5 minutes (288 points = 24 h)
