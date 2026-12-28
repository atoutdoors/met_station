# met_station

Rev 1 DIY weather station: a Seeed XIAO ESP32-C3, the SparkFun SEN-15901 wind/rain kit,
SHT41 / BMP580 / LTR390 sensors, 3D printed parts, and a dashboard served from the station
itself on your home Wi-Fi. Mast: 20 mm x 580 mm. Last updated 2026-12-22.

## Layout

| Folder | Contents |
|---|---|
| `docs/` | Build manual (PDF, 18 pages) and the input board schematic |
| `firmware/display/` | Touchscreen display firmware for the Elecrow CrowPanel ESP32 7.0 in (written, not yet compiled or run on hardware) |
| `firmware/weather_station/` | Arduino sketch: `weather_station.ino`, `config.h`, `wx_math.h`, `dashboard.h`, `types.h`, plus a host-side maths test |
| `cad/stl/` | Print-ready STLs, current versions only, grouped by assembly |
| `cad/source/` | Python scripts that generate the STLs and manual |
| `hardware/` | Perfboard layout and board render scripts |
| `renders/` | Renderings, schematics, dashboard example |
| `photos/` | Build progress photos |
| `display_frame/` | Template for a wooden frame (from the earlier e-ink display plan; not used by the touchscreen) |

## Rev 1 PCB (future builds)
`hardware/pcb/` has a two-layer PCB with the same circuit as the perfboard (70 x 55 mm, Gerbers for PCBWay, BOM, netlist). Differences: screw terminals for the sensors, two Qwiic ports on the top edge and a pad for an optional ADS1115 (better wind vane accuracy), D2 spaced wider, three #4-40 mounting holes. Boards and parts ordered Dec 28, 2026; not yet built or tested. The perfboard remains the working build.

## Printed parts (PETG, Bambu A1 mini bed)

The shield, clamps and SHT41 bracket print without supports. **The UV housing and the perfboard vise were printed with supports** (cavity ceiling; jaw and rail lips).

| Group | Files |
|---|---|
| Radiation shield | `shield_v3_base`, `shield_v3_louver1` to `4`, `shield_v3_roof`, `shield_v3_mast_clamp` |
| UV housing | `UV_housing_with_mast_clamp_v4`, `uv_housing_ring` (`uv_ptfe_plate_ref` is a size reference for cutting the PTFE) |
| Box clamp and SHT41 bracket | `box_mast_clamp_rev1`, `sht41_bracket_rev1` |
| Perfboard vise | `Perfboard_vise_base_v4_two_bolts`, `Perfboard_vise_slider_wide_slot` (the taller jaw; fits base v4) and the optional `Perfboard_vise_slider_wide_slot_for_old_base` (only for the first two bases) |

## Firmware quick start

1. Arduino IDE: install **esp32 by Espressif Systems**, select board **XIAO_ESP32C3**, set **USB CDC On Boot: Enabled**.
2. Install libraries: Adafruit SHT4x, Adafruit BMP5xx, Adafruit LTR390.
3. Edit `firmware/weather_station/config.h` (Wi-Fi name and password, time zone, altitude, passwords).
   Do not commit real credentials.
4. Upload over USB-C, then open `http://weatherstation.local` (or the IP in the Serial Monitor).
   Without Wi-Fi it starts a `WeatherStation` hotspot at `http://192.168.4.1`.

JSON endpoints: `/api/current`, `/api/history`, `/api/debug`.

## Pin map

| XIAO pin | Use |
|---|---|
| D1 (GPIO3) | Wind vane (ADC) |
| D2 (GPIO4) | Anemometer |
| D3 (GPIO5) | Rain gauge |
| D4 (GPIO6) / D5 (GPIO7) | I2C SDA / SCL (Qwiic ports J2, J3 on the PCB) |

## Status

- Built: mast hardware, shield, clamps, electronics board. Firmware compiles and serves the dashboard.
- Printed and fit-tested: UV housing v4 and the perfboard vise (base v4 with two bolts and the wide-slot jaw) both work well.
- Running from the 12 V input (fuse, TVS, regulator chain) as well as USB.
- Working on the bench (23 Dec 2026): all sensors read on the dashboard: temperature, humidity and pressure (SHT41, BMP580), wind speed, rain, wind direction, UV and light (LTR390).
- Wind vane calibrated on the mounted station with the /vane page (24 Dec 2026).
- Not yet tested: temperature and pressure against a reference, Wi-Fi range from the mast.
- The BAT85 clamp diode orientation is inferred; check it against the datasheet.
- Print every part as a test fit before trusting the dimensions.

See `docs/Weather_station_build_12-19-26.pdf` for the full manual, parts list and bring-up checklist.

## Public weather page
`docs/index.html` is a single-page dashboard (tiles, 6 h to 7 day charts, wind rose, F/mph or C/m/s toggle) that reads a **public** ThingSpeak channel. `CHANNEL_ID` at the top of the file is set to this station (3630781); or open it as `index.html?channel=123456`. Host it free with GitHub Pages (repo Settings > Pages > deploy from branch `main`, folder `/docs`).
