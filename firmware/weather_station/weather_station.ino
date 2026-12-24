/*
  Rev 1 weather station firmware
  Board:   Seeed XIAO ESP32-C3
  Sensors: SHT41 (0x44, in the radiation shield), BMP580 (0x47, on the main board),
           LTR390 (UV/light, in the sealed UV housing), SparkFun SEN-15901 wind vane,
           anemometer and rain gauge.
  Output:  Dashboard at http://weatherstation.local (or the IP address shown on the serial monitor),
           JSON at /api/current and /api/history for other devices (e.g. the indoor e-ink display).

  Libraries (Arduino Library Manager): Adafruit SHT4x, Adafruit BMP5xx, Adafruit LTR390,
  Adafruit Unified Sensor, Adafruit BusIO. Board package: "esp32" by Espressif, board "XIAO_ESP32C3".
  Edit config.h first (Wi-Fi name and password, time zone, altitude).
*/
#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include <Preferences.h>
#include <Wire.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <time.h>
#include <Adafruit_SHT4x.h>
#include <Adafruit_BMP5xx.h>
#include <Adafruit_LTR390.h>
#include "config.h"
#include "wx_math.h"
#include "dashboard.h"
#include "types.h"

// ---------------- state ----------------
Adafruit_SHT4x sht4;
Adafruit_BMP5xx bmp5;
Adafruit_LTR390 ltr;
bool okSht = false, okBmp = false, okLtr = false;
WebServer server(80);
Preferences prefs;

wx::WindTracker wind;
wx::RainTracker rain;

volatile uint32_t anemoCount = 0, rainCount = 0;
volatile uint32_t lastAnemoUs = 0, lastRainUs = 0;
volatile uint32_t anemoEdgesRaw = 0, rainEdgesRaw = 0;   // never reset; for /api/debug
void IRAM_ATTR isrAnemo() { anemoEdgesRaw++; uint32_t n = micros(); if (n - lastAnemoUs > 3000) { anemoCount++; lastAnemoUs = n; } }
void IRAM_ATTR isrRain()  { rainEdgesRaw++; uint32_t n = micros(); if (n - lastRainUs > 50000) { rainCount++;  lastRainUs = n; } }

float tC = NAN, rh = NAN, bmpT = NAN, pStn = NAN, uvi = NAN, lux = NAN;
float windNow = 0, vaneDeg = 0, vaneMv = 0, vaneOhm = 0;
uint32_t rainTotalTips = 0, rainDayTips = 0; int dayOfYear = -1; bool rainDirty = false;
uint32_t lastSave = 0, lastHeat = 0;

// 24 h history, one point per HISTORY_PERIOD_S
const int HN = 288;
HPoint hist[HN]; int hCount = 0, hHead = 0;
uint32_t lastHistTips = 0;
float uviMax5 = 0;

// ---------------- tides (NOAA high/low predictions) ----------------
struct TideEv { time_t t; char type; float ft; };
const int TN = 32;
TideEv tides[TN]; int nTide = 0; uint32_t lastTideTry = 0; bool tideEverOk = false;

bool fetchTides() {
  if (WiFi.status() != WL_CONNECTED || !(time(nullptr) > 1700000000)) return false;
  time_t start = time(nullptr) - 86400; struct tm a; localtime_r(&start, &a);
  char url[300];
  snprintf(url, sizeof(url), "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&application=weatherstation"
    "&begin_date=%04d%02d%02d&range=120&datum=MLLW&station=%s&time_zone=lst_ldt&units=english&interval=hilo&format=json",
    a.tm_year + 1900, a.tm_mon + 1, a.tm_mday, TIDE_STATION);
  WiFiClientSecure client; client.setInsecure();   // public, read-only data; no certificate pinning
  HTTPClient http; http.setTimeout(8000);
  if (!http.begin(client, url)) return false;
  int code = http.GET(); if (code != 200) { http.end(); return false; }
  String body = http.getString(); http.end();
  TideEv tmp[TN]; int n = 0; int pos = 0;
  while (n < TN) {
    int p = body.indexOf("\"t\":\"", pos); if (p < 0) break; p += 5;
    int y, mo, d, h, mi; if (sscanf(body.c_str() + p, "%d-%d-%d %d:%d", &y, &mo, &d, &h, &mi) != 5) break;
    int pv = body.indexOf("\"v\":\"", p); int pt = body.indexOf("\"type\":\"", p); if (pv < 0 || pt < 0) break;
    struct tm tmv = {}; tmv.tm_year = y - 1900; tmv.tm_mon = mo - 1; tmv.tm_mday = d; tmv.tm_hour = h; tmv.tm_min = mi; tmv.tm_isdst = -1;
    tmp[n].t = mktime(&tmv); tmp[n].ft = atof(body.c_str() + pv + 5); tmp[n].type = body.charAt(pt + 8);
    n++; pos = pt + 9;
  }
  if (n < 2) return false;
  memcpy(tides, tmp, sizeof(TideEv) * n); nTide = n; tideEverOk = true; return true;
}

// ---------------- helpers ----------------
uint32_t minuteNow() { return millis() / 60000UL; }
bool timeValid() { return time(nullptr) > 1700000000; }

int vaneIdx = 0, vaneRawIdx = 0, vaneSecond = 0;
float vaneCal[16] = {0}; bool vaneCalOk = false;   // measured pin voltage for each compass direction (set on the /vane page)
static int calIndex(float mv) {
  int best = 0; float bd = 1e9f;
  for (int i = 0; i < 16; i++) { float d = fabsf(mv - vaneCal[i]); if (d < bd) { bd = d; best = i; } }
  return best;
}
static float medianMv(int n) {            // median of n readings: ignores the spikes that Wi-Fi bursts put on the ADC
  float v[64];
  for (int i = 0; i < n; i++) { v[i] = analogReadMilliVolts(PIN_VANE); delayMicroseconds(150); }
  for (int i = 1; i < n; i++) { float x = v[i]; int j = i - 1; while (j >= 0 && v[j] > x) { v[j + 1] = v[j]; j--; } v[j + 1] = x; }
  float s = 0; int lo = n / 4, hi = n - n / 4;           // average of the middle half
  for (int i = lo; i < hi; i++) s += v[i];
  return s / (hi - lo);
}
// Optional ADS1115 (16-bit ADC on the I2C port, address 0x48) wired to the vane node: far more accurate than the ESP32-C3 ADC.
bool adsPresent = false;
static bool adsRead(float& mv) {     // single-ended A0, +-4.096 V range, 128 samples/s; returns millivolts
  Wire.beginTransmission(0x48); Wire.write(0x01); Wire.write(0xC3); Wire.write(0x83);
  if (Wire.endTransmission() != 0) return false;
  delay(10);
  Wire.beginTransmission(0x48); Wire.write(0x00);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(0x48, 2) != 2) return false;
  int16_t raw = (Wire.read() << 8) | Wire.read();
  mv = raw * 0.125f; return true;
}
static bool adsDetect() { Wire.beginTransmission(0x48); return Wire.endTransmission() == 0; }
float readVane() {
  // Low voltages (the 0.7 to 1 kohm vane positions give only 200 to 300 mV) are inaccurate in the 11 dB range,
  // so measure first in the 0 dB range (0 to about 750 mV) and fall back to 11 dB for higher readings.
  bool useAds = false;
  if (adsPresent) {                     // average of 8 ADS1115 readings; falls back to the built-in ADC if the chip stops answering
    float t = 0; int ok = 0, n = 0;
    for (int i = 0; i < 8; i++) { float m; if (adsRead(m)) { t += m; ok++; } n++; }
    if (ok >= 6) { vaneMv = t / ok; useAds = true; }
  }
  if (!useAds) { analogSetPinAttenuation(PIN_VANE, ADC_0db); analogReadMilliVolts(PIN_VANE); }   // first read after a range change is discarded
  if (!useAds) vaneMv = medianMv(64);
  if (!useAds && vaneMv > 650.0f) {
    analogSetPinAttenuation(PIN_VANE, ADC_11db); analogReadMilliVolts(PIN_VANE);
    vaneMv = medianMv(64);
  }
  vaneOhm = wx::vaneResistance(vaneMv, VANE_VCC_MV, VANE_PULLUP_OHMS, VANE_PARALLEL_OHMS);
  int idx = vaneCalOk ? calIndex(vaneMv) : wx::vaneIndexMv(vaneMv, VANE_VCC_MV, VANE_PULLUP_OHMS, VANE_PARALLEL_OHMS);
  // a new position must be seen twice in a row before it is accepted
  static int pending = -1;
  vaneRawIdx = idx;
  if (idx == vaneIdx) pending = -1;
  else if (idx == pending) { vaneIdx = idx; pending = -1; }
  else pending = idx;
  float d = vaneIdx * 22.5f + (vaneCalOk ? 0.0f : VANE_OFFSET_DEG);
  while (d >= 360) d -= 360;
  while (d < 0) d += 360;
  return d;
}

void readFastSensors() {
  if (okSht) {
    sensors_event_t h, t;
    if (!isnan(rh) && rh >= 95.0f && millis() - lastHeat > 600000UL) {   // dry the sensor
      sht4.setHeater(SHT4X_LOW_HEATER_1S); sht4.getEvent(&h, &t); sht4.setHeater(SHT4X_NO_HEATER);
      lastHeat = millis();
    }
    if (sht4.getEvent(&h, &t)) { tC = t.temperature + TEMP_OFFSET_C; rh = constrain(h.relative_humidity + RH_OFFSET, 0.0f, 100.0f); }
    else { tC = NAN; rh = NAN; }
  }
  if (okBmp && bmp5.performReading()) { bmpT = bmp5.temperature; pStn = bmp5.pressure; }   // hPa
}

void readLight() {   // about 0.6 s: ambient light first, then UV
  if (!okLtr) return;
  ltr.setMode(LTR390_MODE_ALS); ltr.setGain(LTR390_GAIN_3); ltr.setResolution(LTR390_RESOLUTION_18BIT);
  delay(130); uint32_t als = ltr.readALS();
  lux = (0.6f * als) / 3.0f / ALS_WFAC;                 // gain 3, 100 ms integration
  ltr.setMode(LTR390_MODE_UVS); ltr.setGain(LTR390_GAIN_18); ltr.setResolution(LTR390_RESOLUTION_20BIT);
  delay(450); uint32_t uvs = ltr.readUVS();
  uvi = (uvs / 2300.0f) / UV_WFAC;                      // 2300 counts per UV index at gain 18, 20 bit
  if (uvi > uviMax5) uviMax5 = uvi;
}

void checkDayRollover() {
  if (!timeValid()) return;
  struct tm tmv; time_t tt = time(nullptr); localtime_r(&tt, &tmv);
  if (dayOfYear != tmv.tm_yday) { if (dayOfYear != -1) { rainDayTips = 0; } dayOfYear = tmv.tm_yday; rainDirty = true; }
}
void savePrefs(bool force) {
  if (!rainDirty && !force) return;
  prefs.putUInt("tot", rainTotalTips); prefs.putUInt("day", rainDayTips); prefs.putInt("yd", dayOfYear);
  rainDirty = false; lastSave = millis();
}

void addHistory() {
  HPoint p; p.t = tC; p.rh = rh;
  p.p = isnan(pStn) ? NAN : wx::seaLevelHpa(pStn, ALTITUDE_M);
  p.wind = wind.avgSpeed(HISTORY_PERIOD_S); p.gust = wind.gust(HISTORY_PERIOD_S);   // chart points: peak in each 5 min
  uint32_t tips = rainTotalTips - lastHistTips; lastHistTips = rainTotalTips;
  p.rain = tips * RAIN_MM_PER_TIP; p.uvi = uviMax5; uviMax5 = 0;
  p.dir = wind.avgDir(HISTORY_PERIOD_S);
  hist[hHead] = p; hHead = (hHead + 1) % HN; if (hCount < HN) hCount++;
}
const HPoint& histAt(int i) { return hist[(hHead - hCount + i + HN) % HN]; }   // 0 = oldest

void jnum(String& s, const char* k, float v, int d, bool comma = true) {
  s += '"'; s += k; s += "\":";
  if (isnan(v)) s += "null"; else s += String(v, d);
  if (comma) s += ',';
}

// ---------------- web ----------------
String currentJson() {
  float avg = wind.avgSpeed(120), dirAvg = wind.avgDir(120);
  float p = isnan(pStn) ? NAN : wx::seaLevelHpa(pStn, ALTITUDE_M);
  float trend = NAN;
  if (hCount > 36 && !isnan(p) && !isnan(histAt(hCount - 37).p)) trend = p - histAt(hCount - 37).p;
  float hr = rain.tipsLast(minuteNow(), 60) * RAIN_MM_PER_TIP;
  float rate = rain.tipsLast(minuteNow(), 10) * RAIN_MM_PER_TIP * 6.0f;
  String s; s.reserve(2400); s = "{";
  s += "\"time\":"; s += String((unsigned long)(timeValid() ? time(nullptr) : 0)); s += ',';
  jnum(s, "uptime", millis() / 1000.0f, 0); jnum(s, "rssi", WiFi.RSSI(), 0);
  jnum(s, "t_c", tC, 2); jnum(s, "rh", rh, 1);
  jnum(s, "dew_c", (isnan(tC) || isnan(rh)) ? NAN : wx::dewPointC(tC, rh), 2);
  jnum(s, "feels_c", (isnan(tC) || isnan(rh)) ? NAN : wx::feelsLikeC(tC, rh, avg), 2);
  jnum(s, "p_hpa", p, 2); jnum(s, "p_station_hpa", pStn, 2); jnum(s, "trend_hpa", trend, 2); jnum(s, "bmp_t_c", bmpT, 2);
  jnum(s, "wind_ms", windNow, 2); jnum(s, "wind_avg_ms", avg, 2); jnum(s, "gust_ms", wind.gust(), 2);
  jnum(s, "wind_dir", vaneDeg, 0); jnum(s, "wind_dir_avg", dirAvg, 0);
  s += "\"wind_dir_name\":\""; s += wx::compassName(dirAvg); s += "\",";
  jnum(s, "rain_hr_mm", hr, 2); jnum(s, "rain_day_mm", rainDayTips * RAIN_MM_PER_TIP, 2);
  jnum(s, "rain_rate_mmh", rate, 2); jnum(s, "rain_total_mm", rainTotalTips * RAIN_MM_PER_TIP, 2);
  jnum(s, "uvi", uvi, 2); jnum(s, "lux", lux, 0);
  s += "\"tide_station\":\"" TIDE_NAME "\",\"tides\":[";
  for (int i = 0; i < nTide; i++) { if (i) s += ','; s += "{\"t\":"; s += String((unsigned long)tides[i].t); s += ",\"ty\":\""; s += tides[i].type; s += "\",\"ft\":"; s += String(tides[i].ft, 2); s += '}'; }
  s += "],";
  s += "\"sensors\":{\"sht\":"; s += (okSht && !isnan(tC)) ? "1" : "0";
  s += ",\"bmp\":"; s += (okBmp && !isnan(pStn)) ? "1" : "0";
  s += ",\"ltr\":"; s += okLtr ? "1" : "0"; s += "}}";
  return s;
}
void sendJson(const String& body) {
  server.sendHeader("Access-Control-Allow-Origin", "*"); server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", body);
}
void handleHistory() {
  String s; s.reserve(HN * 42); s = "{\"step\":" + String(HISTORY_PERIOD_S) + ",";
  const char* keys[8] = {"t", "rh", "p", "wind", "gust", "rain", "uvi", "dir"};
  for (int k = 0; k < 8; k++) {
    s += '"'; s += keys[k]; s += "\":[";
    for (int i = 0; i < hCount; i++) {
      const HPoint& h = histAt(i);
      float v = k == 0 ? h.t : k == 1 ? h.rh : k == 2 ? h.p : k == 3 ? h.wind : k == 4 ? h.gust : k == 5 ? h.rain : k == 6 ? h.uvi : h.dir;
      if (isnan(v)) s += "null"; else s += String(v, 2);
      if (i < hCount - 1) s += ',';
    }
    s += k < 7 ? "]," : "]";
  }
  s += "}"; sendJson(s);
}
void handleDebug() {   // for checking the vane and wiring
  String s = "{"; jnum(s, "vane_mv", vaneMv, 0); jnum(s, "vane_ohm", vaneOhm, 0); jnum(s, "vane_deg", vaneDeg, 1); jnum(s, "vane_ads", adsPresent ? 1.0f : 0.0f, 0); jnum(s, "vane_raw_idx", (float)vaneRawIdx, 0); jnum(s, "vane_expect_mv", wx::vaneExpectedMv(vaneRawIdx, VANE_VCC_MV, VANE_PULLUP_OHMS, VANE_PARALLEL_OHMS), 0);
  jnum(s, "anemo_edges", (float)anemoEdgesRaw, 0); jnum(s, "rain_edges", (float)rainEdgesRaw, 0);
  jnum(s, "anemo_pin", digitalRead(PIN_ANEMO), 0); jnum(s, "rain_pin", digitalRead(PIN_RAIN), 0);   // 1 = idle (pulled up), 0 = switch closed
  s += "\"heap\":" + String(ESP.getFreeHeap()) + ",\"time_valid\":" + String(timeValid() ? 1 : 0) + "}"; sendJson(s);
}

// ---------------- setup / loop ----------------
// ---------------- Wi-Fi credentials: kept in flash, so updating the firmware does not reset them ----------------
String wifiSsid, wifiPass;
void loadWifiCreds() {
  wifiSsid = prefs.getString("ssid", ""); wifiPass = prefs.getString("pw", "");
  // config.h only takes over when you actually put new details in it (not the placeholder, and different from last time)
  if (String(WIFI_SSID) != "YOUR_WIFI_NAME") {
    String cfg = String(WIFI_SSID) + "\n" + WIFI_PASSWORD;
    if (prefs.getString("cfg", "") != cfg) {
      wifiSsid = WIFI_SSID; wifiPass = WIFI_PASSWORD;
      prefs.putString("ssid", wifiSsid); prefs.putString("pw", wifiPass); prefs.putString("cfg", cfg);
    }
  }
}
String htmlEsc(String t) { t.replace("&", "&amp;"); t.replace("<", "&lt;"); t.replace("\"", "&quot;"); return t; }

static const char VANE_HTML[] PROGMEM = R"HTML(<!doctype html><html><head><meta name=viewport content="width=device-width,initial-scale=1"><title>Vane calibration</title>
<style>body{font:16px system-ui;margin:12px;background:#111;color:#eee}button{font:inherit;padding:10px;margin:3px;border-radius:8px;border:1px solid #555;background:#222;color:#eee;min-width:96px}
.cur{border-color:#4cf;background:#123}.big{font-size:34px;margin:6px 0}small{color:#999}</style></head><body>
<h2>Wind vane calibration</h2>
<p>Point the vane at each direction (use your phone compass, true north), wait a second, then tap that direction's button. Do all 16.</p>
<div class=big><span id=mv>-</span> mV</div><div id=st></div><div id=g></div>
<p><button onclick="rs()">Reset to default</button></p><small>Direction names are where the wind comes from, i.e. where the vane points.</small>
<script>
var N=["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"],cal=[],ok=0,idx=-1;
function draw(){var h="";for(var i=0;i<16;i++)h+="<button id=b"+i+" onclick='rec("+i+")'"+(i==idx?" class=cur":"")+">"+N[i]+"<br><small>"+(cal[i]?Math.round(cal[i])+" mV":"not set")+"</small></button>";document.getElementById("g").innerHTML=h}
function poll(){fetch("/vane/cal").then(r=>r.json()).then(j=>{cal=j.cal;ok=j.ok;idx=j.idx;document.getElementById("mv").textContent=Math.round(j.mv);
var n=cal.filter(x=>x>0).length;document.getElementById("st").textContent=ok?"Calibration active (all 16 recorded).":n+" of 16 recorded. Using default table until all 16 are done.";draw()}).catch(e=>{})}
function rec(i){fetch("/vane/rec?i="+i,{method:"POST"}).then(poll)}
function rs(){if(confirm("Reset?"))fetch("/vane/reset",{method:"POST"}).then(poll)}
setInterval(poll,700);poll();
</script></body></html>)HTML";
void saveVaneCal() { prefs.putBytes("vcal", vaneCal, sizeof(vaneCal)); }
void updateVaneCalOk() { vaneCalOk = true; for (int i = 0; i < 16; i++) if (vaneCal[i] <= 0) vaneCalOk = false; }
void handleVanePage() { if (!server.authenticate("admin", OTA_PASSWORD)) return server.requestAuthentication(); server.send_P(200, "text/html", VANE_HTML); }
void handleVaneCal() {
  if (!server.authenticate("admin", OTA_PASSWORD)) return server.requestAuthentication();
  String s = "{\"mv\":" + String(vaneMv, 0) + ",\"idx\":" + String(vaneCalOk ? vaneRawIdx : -1) + ",\"ok\":" + String(vaneCalOk ? 1 : 0) + ",\"cal\":[";
  for (int i = 0; i < 16; i++) { s += String(vaneCal[i], 0); if (i < 15) s += ","; }
  s += "]}"; sendJson(s);
}
void handleVaneRec() {
  if (!server.authenticate("admin", OTA_PASSWORD)) return server.requestAuthentication();
  int i = server.arg("i").toInt(); if (i < 0 || i > 15) return server.send(400, "text/plain", "bad index");
  vaneCal[i] = vaneMv; updateVaneCalOk(); saveVaneCal(); sendJson("{}");
}
void handleVaneReset() {
  if (!server.authenticate("admin", OTA_PASSWORD)) return server.requestAuthentication();
  for (int i = 0; i < 16; i++) vaneCal[i] = 0; vaneCalOk = false; saveVaneCal(); sendJson("{}");
}
void handleWifiForm() {
  if (!server.authenticate("admin", OTA_PASSWORD)) return server.requestAuthentication();   // user: admin, password: OTA_PASSWORD from config.h
  String h = "<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'><body style='font-family:system-ui;max-width:420px;margin:2em auto;padding:0 1em'>"
             "<h2>Wi-Fi setup</h2><p>Network now: <b>" + htmlEsc(wifiSsid) + "</b> (" + (WiFi.status() == WL_CONNECTED ? "connected" : "not connected") + ")</p>"
             "<form method=post action=/wifi>Network name (2.4 GHz)<br><input name=ssid value=\"" + htmlEsc(wifiSsid) + "\" style='width:100%;font-size:1.1em'><br><br>"
             "Password<br><input name=pw type=password style='width:100%;font-size:1.1em'><br><br>"
             "<button style='font-size:1.1em;padding:.5em 1em'>Save and restart</button></form>";
  server.send(200, "text/html", h);
}
void handleWifiSave() {
  if (!server.authenticate("admin", OTA_PASSWORD)) return server.requestAuthentication();
  String ss = server.arg("ssid"), pw = server.arg("pw");
  if (!ss.length()) { server.send(400, "text/plain", "Network name is empty"); return; }
  prefs.putString("ssid", ss); prefs.putString("pw", pw);
  server.send(200, "text/html", "<meta name=viewport content='width=device-width,initial-scale=1'><body style='font-family:system-ui;margin:2em'>Saved. The station is restarting and will join <b>" + htmlEsc(ss) + "</b>. Give it about 30 seconds.");
  delay(800); ESP.restart();
}

void connectWifi() {
  WiFi.onEvent([](arduino_event_id_t ev, arduino_event_info_t info) {   // say why Wi-Fi drops (reason 2/15 = password, 201 = AP not found, 200/205 = weak signal)
    if (ev == ARDUINO_EVENT_WIFI_STA_DISCONNECTED) { Serial.print("Wi-Fi lost, reason "); Serial.println(info.wifi_sta_disconnected.reason); }
    if (ev == ARDUINO_EVENT_WIFI_STA_GOT_IP) { Serial.print("Wi-Fi up, RSSI "); Serial.println(WiFi.RSSI()); }
  });
  WiFi.mode(WIFI_STA); WiFi.setHostname(HOSTNAME); WiFi.setAutoReconnect(true);
  WiFi.setScanMethod(WIFI_ALL_CHANNEL_SCAN); WiFi.setSortMethod(WIFI_CONNECT_AP_BY_SIGNAL);   // pick the strongest access point (mesh)
  if (!wifiSsid.length()) { Serial.println("No Wi-Fi saved: join the WeatherStation network and open http://192.168.4.1/wifi"); WiFi.mode(WIFI_AP_STA); WiFi.softAP(AP_SSID, AP_PASSWORD); return; }
  Serial.print("Wi-Fi network: "); Serial.println(wifiSsid);
  WiFi.begin(wifiSsid.c_str(), wifiPass.c_str());
  uint32_t t0 = millis(); while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) delay(250);
}

void setup() {
  Serial.begin(115200); delay(300);
  pinMode(PIN_ANEMO, INPUT_PULLUP); pinMode(PIN_RAIN, INPUT_PULLUP);   // board has 10k pull-ups; the internal ones are a backup
  analogSetAttenuation(ADC_11db); analogReadResolution(12);
  Wire.begin(); Wire.setClock(100000); Wire.setTimeOut(50);   // 100 kHz: long cable to the shield
  adsPresent = adsDetect();     // optional ADS1115 for the wind vane (see hardware/pcb README)
  okSht = sht4.begin(); if (okSht) { sht4.setPrecision(SHT4X_HIGH_PRECISION); sht4.setHeater(SHT4X_NO_HEATER); }
  okBmp = bmp5.begin(BMP_ADDR, &Wire);
  okLtr = ltr.begin();
  Serial.printf("SHT41 %s, BMP580 %s, LTR390 %s\n", okSht ? "ok" : "MISSING", okBmp ? "ok" : "MISSING", okLtr ? "ok" : "MISSING");
  prefs.begin("wx", false);
  if (prefs.getBytesLength("vcal") == sizeof(vaneCal)) { prefs.getBytes("vcal", vaneCal, sizeof(vaneCal)); updateVaneCalOk(); }
  rainTotalTips = prefs.getUInt("tot", 0); rainDayTips = prefs.getUInt("day", 0); dayOfYear = prefs.getInt("yd", -1);
  attachInterrupt(digitalPinToInterrupt(PIN_ANEMO), isrAnemo, FALLING);
  attachInterrupt(digitalPinToInterrupt(PIN_RAIN), isrRain, FALLING);

  loadWifiCreds(); connectWifi();
  configTzTime(TZ_POSIX, "pool.ntp.org", "time.nist.gov");
  if (MDNS.begin(HOSTNAME)) MDNS.addService("http", "tcp", 80);
  ArduinoOTA.setHostname(HOSTNAME); ArduinoOTA.setPassword(OTA_PASSWORD); ArduinoOTA.begin();
  server.on("/", []() { server.sendHeader("Cache-Control", "no-cache"); server.send_P(200, "text/html", DASH_HTML); });
  server.on("/api/current", []() { sendJson(currentJson()); });
  server.on("/api/history", handleHistory);
  server.on("/api/debug", handleDebug);
  server.on("/vane", HTTP_GET, handleVanePage); server.on("/vane/cal", HTTP_GET, handleVaneCal);
  server.on("/vane/rec", HTTP_POST, handleVaneRec); server.on("/vane/reset", HTTP_POST, handleVaneReset);
  server.on("/wifi", HTTP_GET, handleWifiForm); server.on("/wifi", HTTP_POST, handleWifiSave);
  server.begin();
  Serial.print("Dashboard: http://"); Serial.print(WiFi.localIP()); Serial.println("  or  http://" HOSTNAME ".local");
  readFastSensors(); readLight(); vaneDeg = readVane();
}

void loop() {
  static uint32_t tTide = 0, tWind = 0, tFast = 0, tLight = 0, tHist = 0, tWifi = 0;
  uint32_t now = millis();
  server.handleClient(); ArduinoOTA.handle();

  // 1 Hz: wind speed and direction from the pulses since last tick
  if (now - tWind >= 1000) {
    float dt = (now - tWind) / 1000.0f; tWind = now;
    noInterrupts(); uint32_t n = anemoCount; anemoCount = 0; interrupts();
    windNow = wx::hzToMs(n / dt, ANEMO_KMH_PER_HZ);
    vaneDeg = readVane();
    wind.add(windNow, vaneDeg);
  }
  // rain tips
  if (rainCount) {
    noInterrupts(); uint32_t n = rainCount; rainCount = 0; interrupts();
    for (uint32_t i = 0; i < n; i++) rain.tip(minuteNow());
    rainTotalTips += n; rainDayTips += n; rainDirty = true;
  }
  if (now - tFast >= SENSOR_PERIOD_MS) { tFast = now; readFastSensors(); checkDayRollover(); }
  if (now - tLight >= LIGHT_PERIOD_MS) { tLight = now; readLight(); }
  if ((tTide == 0 && now > 30000) || (tTide && now - tTide >= (tideEverOk ? TIDE_REFRESH_MS : 600000UL))) { tTide = now; fetchTides(); }
  if (now - tHist >= (uint32_t)HISTORY_PERIOD_S * 1000UL) { tHist = now; addHistory(); }
  if (rainDirty && now - lastSave > 300000UL) savePrefs(false);
  if (now - tWifi >= 5000) {
    tWifi = now;
    static uint32_t downSince = 0; static bool apOn = false;
    if (WiFi.status() == WL_CONNECTED) {
      downSince = 0;
      if (apOn) { WiFi.softAPdisconnect(true); WiFi.mode(WIFI_STA); apOn = false; }
    } else {
      if (!downSince) downSince = now;
      static uint32_t tRetry = 0;   // auto-reconnect handles drops; only restart the attempt every 2 minutes
      if (now - tRetry > 120000UL) { tRetry = now; if (wifiSsid.length()) { WiFi.disconnect(); WiFi.begin(wifiSsid.c_str(), wifiPass.c_str()); } }
      if (!apOn && now - downSince > 60000UL) { WiFi.mode(WIFI_AP_STA); WiFi.softAP(AP_SSID, AP_PASSWORD); apOn = true; }
    }
  }
}
