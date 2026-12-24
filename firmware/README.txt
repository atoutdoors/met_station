Rev 1 weather station firmware (XIAO ESP32-C3)

1. Arduino IDE: add the ESP32 board package (Espressif), choose board "XIAO_ESP32C3".
2. Library Manager: install Adafruit SHT4x, Adafruit BMP5xx, Adafruit LTR390 (this also pulls in Unified Sensor and BusIO).
3. Open config.h: set your Wi-Fi name/password (2.4 GHz), time zone, altitude, OTA password.
4. Upload. Open Serial Monitor at 115200: it prints which sensors were found and the dashboard address.
5. On your phone (same Wi-Fi): http://weatherstation.local  (if that fails, use the IP address from the Serial Monitor).
   Add it to the home screen from the browser menu for an app-like icon.

If home Wi-Fi is gone for 60 s the station starts its own hotspot (AP_SSID / AP_PASSWORD in config.h);
join it and open http://192.168.4.1. It turns off when home Wi-Fi returns.

Tides: the station downloads NOAA high/low predictions for TIDE_STATION in config.h (default 8447531, Mattapoisett Harbor MA)
every 6 hours (needs home internet) and shows the next tides plus a 36 hour curve. Heights are predictions, not measurements.

Wind direction: a compass plot shows the current 2-minute average direction (yellow arrow) and a 24 h wind rose (blue petals = how often the wind came from each direction).

Pages:  /            dashboard (switch units with the button)
        /api/current JSON of all readings (SI units)
        /api/history last 24 h, one point per 5 min
        /api/debug   raw vane voltage/resistance and pulse counts (for checking wiring)

Calibration checks after install
- Wind vane: turn it by hand and watch vane_deg in /api/debug. Rotate it to point at known directions, then set VANE_OFFSET_DEG
  so N reads 0. If the directions are wrong, vane_ohm should be near 33k for N; check VANE_PULLUP_OHMS / VANE_PARALLEL_OHMS against the board (Rev 1: 10 k pull-up, 30 k parallel).
- Anemometer: SEN-15901 gives 1 pulse/s = 2.4 km/h. Spin it and watch anemo_pulses.
- Rain: tip the bucket by hand; each tip adds 0.2794 mm. The daily total survives resets (saved every 5 min and on change).
- UV and light: UV_WFAC and ALS_WFAC in config.h correct for the PTFE window (see the manual).

Notes
- 24 h history is held in RAM and is lost on reboot. The rain total and daily rain are saved to flash.
- Not compiled or run on hardware: the pure math in wx_math.h has a host test (test_math.cpp), the rest is untested.

Wind vane calibration: open http://weatherstation.local/vane (user admin, password = OTA_PASSWORD). Point the vane at each of the 16 compass directions with your phone compass and tap that direction's button. After all 16 are recorded the station uses your measured voltages instead of the default table. Stored in flash, kept across firmware updates.

Optional ADS1115: if an ADS1115 (address 0x48) is on the I2C bus and its A0 is wired to the wind vane signal, the firmware uses it for the vane automatically (/api/debug shows vane_ads 1). Redo the vane calibration after adding it.
