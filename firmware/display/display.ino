// Weather station touch display: Elecrow CrowPanel ESP32 7.0 in (ESP32-S3, 800x480, GT911 touch, microSD).
// It reads the station's /api/current and /api/history over Wi-Fi, shows them with touch charts,
// logs every minute to the SD card, and uploads to ThingSpeak so the data is readable away from home.
#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <ESPmDNS.h>
#include <SPI.h>
#include <Wire.h>
#include <SD.h>
#include <Preferences.h>
#include <ArduinoJson.h>
#include <time.h>
#include <math.h>
#include "config.h"
#include "display_config.h"

struct Series { const float* v; const float* v2; int n; uint32_t step; };   // defined early so Arduino's auto-prototypes see it

String touchDiag, lastTap = "none yet";
LGFX lcd;
LGFX_Sprite cv(&lcd);   // everything is drawn off-screen here, then pushed once, so the panel never flashes
Preferences prefs;
// Wi-Fi details, ThingSpeak key and station IP live in flash (NVS). A real value in config_local.h / config.h is saved there;
// a placeholder or empty value keeps whatever is already saved, so re-flashing with stock files never wipes them.
String cfgSsid, cfgPass, cfgKey, cfgIp;
static String keepSetting(const char* nvsKey, const char* compiled, const char* placeholder) {
  String c = compiled;
  if (c.length() && c != placeholder) { prefs.putString(nvsKey, c); return c; }
  return prefs.getString(nvsKey, "");
}
SPIClass sdSpi(HSPI);

// ---------------------------------------------------------------- data
struct Cur {
  float t = NAN, rh = NAN, dew = NAN, feels = NAN, p = NAN, trend = NAN, boxT = NAN;
  float wind = NAN, avg = NAN, gust = NAN, dir = NAN;
  float rainHr = NAN, rainDay = NAN, rainRate = NAN;
  float uvi = NAN, lux = NAN;
  char dirName[6] = "--";
  int rssi = 0; uint32_t stamp = 0;
  bool okSht = false, okBmp = false, okLtr = false;
  time_t tideT[32]; char tideTy[32]; float tideFt[32]; int nTide = 0;
} cur;
bool haveCur = false;
uint32_t lastCurOk = 0;

enum { S_T, S_RH, S_P, S_WIND, S_RAIN, S_UV, NSER };
const char* serName[NSER] = {"Temperature", "Humidity", "Pressure", "Wind", "Rain", "UV index"};
const int HN = 288, WN = 168;           // 24 h at 5 min, 7 days at 1 h
float hist[NSER + 1][HN]; int histN = 0; // [NSER] holds gust
float week[NSER + 1][WN]; int weekN = 0;
uint32_t histStep = 300;
bool histOk = false;

bool usUnits = DEFAULT_US_UNITS;
String stationIp; uint32_t tResolve = 0;

// ---------------------------------------------------------------- colours and units
#define BG   lcd.color888(0, 0, 0)
#define CARD lcd.color888(40, 31, 22)
#define DIM  lcd.color888(206, 190, 152)
#define TXT  lcd.color888(248, 240, 222)
#define ACC  lcd.color888(214, 176, 100)
#define GOOD lcd.color888(70, 215, 120)
#define BAD  lcd.color888(255, 90, 80)
#define WARM lcd.color888(255, 175, 60)
#define BRASS  lcd.color888(190, 150, 85)
#define CREAM  lcd.color888(228, 217, 188)
#define INK    lcd.color888(36, 28, 20)
#define NEEDLE lcd.color888(190, 40, 30)

float cvt(int s, float v) {   // station values are SI: C, %, hPa, m/s, mm/h, UVI
  if (isnan(v)) return v;
  if (s == S_P) return v;   // pressure is always shown in mbar (= hPa)
  if (!usUnits) return v;
  switch (s) {
    case S_T: return v * 9.0f / 5.0f + 32.0f;
    case S_WIND: return v * 2.23694f;
    case S_RAIN: return v / 25.4f;
  }
  return v;
}
const char* unitOf(int s) {
  switch (s) {
    case S_T: return usUnits ? "F" : "C";
    case S_RH: return "%";
    case S_P: return "mbar";
    case S_WIND: return usUnits ? "mph" : "m/s";
    case S_RAIN: return usUnits ? "in/h" : "mm/h";
  }
  return "";
}
int decOf(int s) { return s == S_P ? 1 : s == S_RAIN ? (usUnits ? 2 : 1) : s == S_UV ? 1 : s == S_RH ? 0 : 1; }
String fmt(int s, float v, bool unit = true) {
  if (isnan(v)) return "--";
  String r = String(cvt(s, v), decOf(s)); if (unit) { r += ' '; r += unitOf(s); } return r;
}

// ---------------------------------------------------------------- network
bool resolveStation() {
  if (cfgIp.length()) { stationIp = cfgIp; return true; }   // a saved station IP wins (mDNS .local is unreliable on some networks)
  if (stationIp.length() && millis() - tResolve < 600000UL) return true;
  tResolve = millis();
  IPAddress ip = MDNS.queryHost(STATION_HOST, 2000);
  if (ip != IPAddress((uint32_t)0)) { stationIp = ip.toString(); return true; }
  return stationIp.length() > 0;
}
bool httpGetJson(const char* path, JsonDocument& doc, uint32_t timeoutMs = 6000) {
  if (WiFi.status() != WL_CONNECTED || !resolveStation()) return false;
  HTTPClient http; http.setTimeout(timeoutMs);
  if (!http.begin("http://" + stationIp + path)) return false;
  int code = http.GET();
  bool ok = false;
  if (code == 200) ok = !deserializeJson(doc, http.getStream());
  else { stationIp = ""; }   // re-resolve next time
  http.end();
  return ok;
}
float jf(JsonVariantConst v) { return v.isNull() ? NAN : v.as<float>(); }

bool pollCurrent() {
  JsonDocument doc;
  if (!httpGetJson("/api/current", doc)) return false;
  cur.t = jf(doc["t_c"]); cur.rh = jf(doc["rh"]); cur.dew = jf(doc["dew_c"]); cur.feels = jf(doc["feels_c"]);
  cur.p = jf(doc["p_hpa"]); cur.trend = jf(doc["trend_hpa"]); cur.boxT = jf(doc["bmp_t_c"]);
  cur.wind = jf(doc["wind_ms"]); cur.avg = jf(doc["wind_avg_ms"]); cur.gust = jf(doc["gust_ms"]); cur.dir = jf(doc["wind_dir_avg"]);
  cur.rainHr = jf(doc["rain_hr_mm"]); cur.rainDay = jf(doc["rain_day_mm"]); cur.rainRate = jf(doc["rain_rate_mmh"]);
  cur.uvi = jf(doc["uvi"]); cur.lux = jf(doc["lux"]);
  strlcpy(cur.dirName, doc["wind_dir_name"] | "--", sizeof(cur.dirName));
  cur.rssi = doc["rssi"] | 0;
  cur.okSht = doc["sensors"]["sht"] | 0; cur.okBmp = doc["sensors"]["bmp"] | 0; cur.okLtr = doc["sensors"]["ltr"] | 0;
  cur.nTide = 0;
  for (JsonObjectConst e : doc["tides"].as<JsonArrayConst>()) {
    if (cur.nTide >= 32) break;
    cur.tideT[cur.nTide] = (time_t)(e["t"] | 0UL); cur.tideTy[cur.nTide] = ((const char*)(e["ty"] | "H"))[0]; cur.tideFt[cur.nTide] = e["ft"] | 0.0f; cur.nTide++;
  }
  haveCur = true; lastCurOk = millis();
  return true;
}
bool pollHistory() {
  JsonDocument doc;
  if (!httpGetJson("/api/history", doc, 10000)) return false;
  const char* keys[NSER + 1] = {"t", "rh", "p", "wind", "rain", "uvi", "gust"};
  histStep = doc["step"] | 300;
  int n = 0;
  for (int k = 0; k <= NSER; k++) {
    JsonArrayConst a = doc[keys[k]].as<JsonArrayConst>();
    int i = 0;
    for (JsonVariantConst v : a) { if (i >= HN) break; hist[k][i++] = jf(v); }
    if (k == 0) n = i;
  }
  histN = n; histOk = n > 0;
  return histOk;
}

// ---------------------------------------------------------------- SD card logging
bool sdOk = false; String sdMsg = "no card";
uint32_t lastHourLogged = 0;
void sdBegin() {
  sdSpi.begin(SD_SCK, SD_MISO, SD_MOSI, SD_CS);
  sdOk = SD.begin(SD_CS, sdSpi, 20000000);
  sdMsg = sdOk ? "ok" : "no card";
  if (sdOk && !SD.exists("/wx")) SD.mkdir("/wx");
}
void sdLogMinute() {
  if (!sdOk || !haveCur) return;
  time_t now = time(nullptr); if (now < 1700000000) return;
  struct tm tmv; localtime_r(&now, &tmv); char name[40], day[12];
  strftime(day, sizeof(day), "%Y%m%d", &tmv); snprintf(name, sizeof(name), "/wx/log_%s.csv", day);
  bool fresh = !SD.exists(name);
  File f = SD.open(name, FILE_APPEND); if (!f) { sdOk = false; sdMsg = "write error"; return; }
  if (fresh) f.println("epoch,t_c,rh,p_hpa,wind_avg_ms,gust_ms,wind_dir,rain_day_mm,rain_rate_mmh,uvi,lux");
  f.printf("%lu,%.2f,%.1f,%.2f,%.2f,%.2f,%.0f,%.2f,%.2f,%.2f,%.0f\n", (unsigned long)now, cur.t, cur.rh, cur.p, cur.avg, cur.gust, cur.dir, cur.rainDay, cur.rainRate, cur.uvi, cur.lux);
  f.close();
}
void sdLogHourly() {   // one row per hour, used by the 7 day chart
  if (!sdOk || !haveCur) return;
  time_t now = time(nullptr); if (now < 1700000000) return;
  uint32_t hr = now / 3600; if (hr == lastHourLogged) return; lastHourLogged = hr;
  File f = SD.open("/wx/hourly.csv", FILE_APPEND); if (!f) return;
  f.printf("%lu,%.2f,%.1f,%.2f,%.2f,%.2f,%.2f,%.2f\n", (unsigned long)now, cur.t, cur.rh, cur.p, cur.avg, cur.rainHr, cur.uvi, cur.gust);
  f.close();
}
void loadWeek() {   // last 168 hourly rows into week[]
  weekN = 0; if (!sdOk) return;
  File f = SD.open("/wx/hourly.csv"); if (!f) return;
  size_t sz = f.size(), start = sz > 14000 ? sz - 14000 : 0; f.seek(start); if (start) f.readStringUntil('\n');
  static float rows[WN][8]; int n = 0;
  while (f.available()) {
    String l = f.readStringUntil('\n'); float v[8]; int c = 0; const char* p = l.c_str();
    while (c < 8 && *p) { v[c++] = atof(p); const char* q = strchr(p, ','); if (!q) break; p = q + 1; }
    if (c < 8) continue;
    if (n == WN) { memmove(rows[0], rows[1], sizeof(float) * 8 * (WN - 1)); n--; }
    memcpy(rows[n++], v, sizeof(v));
  }
  f.close();
  for (int i = 0; i < n; i++) {   // file order: t, rh, p, wind, rain, uvi, gust
    week[S_T][i] = rows[i][1]; week[S_RH][i] = rows[i][2]; week[S_P][i] = rows[i][3]; week[S_WIND][i] = rows[i][4];
    week[S_RAIN][i] = rows[i][5]; week[S_UV][i] = rows[i][6]; week[NSER][i] = rows[i][7];
  }
  weekN = n;
}

// ---------------------------------------------------------------- ThingSpeak upload
String tsMsg = "off"; uint32_t lastUploadOk = 0;
void uploadThingSpeak() {
  if (!cfgKey.length()) return;
  if (!haveCur || WiFi.status() != WL_CONNECTED) { tsMsg = "waiting"; return; }
  WiFiClientSecure client; client.setInsecure();   // public weather numbers, write-only key
  HTTPClient http; http.setTimeout(8000);
  if (!http.begin(client, "https://api.thingspeak.com/update")) { tsMsg = "begin failed"; return; }
  http.addHeader("Content-Type", "application/x-www-form-urlencoded");
  String body = "api_key=" + cfgKey;
  float f[8] = {cur.t, cur.rh, cur.p, cur.avg, cur.gust, cur.dir, cur.rainDay, cur.uvi};
#if UPLOAD_US_UNITS
  f[0] = f[0] * 9.0f / 5.0f + 32.0f; f[3] *= 2.23694f; f[4] *= 2.23694f; f[6] = isnan(f[6]) ? NAN : f[6] / 25.4f;   // F, mph, mph, inches (pressure stays in mbar = hPa)
#endif
  for (int i = 0; i < 8; i++) if (!isnan(f[i])) { body += "&field"; body += i + 1; body += '='; body += String(f[i], 2); }
  int code = http.POST(body); String resp = code > 0 ? http.getString() : "";
  http.end();
  if (code == 200 && resp.toInt() > 0) { tsMsg = "ok"; lastUploadOk = millis(); }
  else tsMsg = code > 0 ? ("rejected " + String(code) + " " + resp) : ("failed " + String(code));
}

// ---------------------------------------------------------------- UI
enum { SCR_NOW, SCR_CHART, SCR_STATUS };
int screen = SCR_NOW, selSeries = S_T, selRange = 4;   // range index into rangeH
const int rangeH[6] = {1, 3, 6, 12, 24, 168};
const char* rangeName[6] = {"1h", "3h", "6h", "12h", "24h", "7d"};
bool dirty = true; int crossIdx = -1;
const int TOP = 44, BOT = 420;    // content area y range; tab bar below

String clockStr() {
  time_t n = time(nullptr); if (n < 1700000000) return "--:--";
  struct tm t; localtime_r(&n, &t); char b[24]; strftime(b, sizeof(b), "%a %b %d  %H:%M", &t); return String(b);
}
void text(const String& s, int x, int y, const lgfx::IFont* f, uint32_t col = TXT, textdatum_t d = top_left) {
  cv.setFont(f); cv.setTextColor(col); cv.setTextDatum(d); cv.drawString(s, x, y);
}
void drawTop() {
  cv.fillRect(0, 0, 800, TOP, BG);
  text("Weather Station", 14, 8, &fonts::FreeSerifBold18pt7b, ACC);
  text(clockStr(), 786, 12, &fonts::FreeSans12pt7b, DIM, top_right);
  bool stale = !haveCur || millis() - lastCurOk > 30000;
  cv.fillCircle(330, 22, 7, stale ? BAD : GOOD);
  text(stale ? "no data" : "live", 344, 12, &fonts::FreeSans9pt7b, DIM);
}
void drawTabs() {
  const char* names[3] = {"Now", "Charts", "Status"};
  cv.fillRect(0, BOT, 800, 480 - BOT, BG);
  for (int i = 0; i < 3; i++) {
    int x = 10 + i * 262; bool on = screen == i;
    cv.fillRoundRect(x, BOT + 6, 252, 48, 10, on ? ACC : CARD);
    text(names[i], x + 126, BOT + 30, &fonts::FreeSansBold12pt7b, on ? BG : TXT, middle_center);
  }
}
void tile(int x, int y, int w, int h, const char* label, const String& big, const String& small = "", uint32_t col = TXT) {
  cv.fillRoundRect(x, y, w, h, 12, CARD);
  text(label, x + 14, y + 10, &fonts::FreeSans9pt7b, DIM);
  text(big, x + 14, y + 36, &fonts::FreeSansBold24pt7b, col);
  if (small.length()) text(small, x + 14, y + h - 30, &fonts::FreeSans9pt7b, DIM);
}
static void pol(int cx, int cy, float r, float deg, int& x, int& y) {
  float a = deg * DEG_TO_RAD; x = cx + lroundf(sinf(a) * r); y = cy - lroundf(cosf(a) * r);
}
static void needle(int cx, int cy, float len, float deg, uint32_t col) {
  int tx, ty, bx, by, lx, ly, rx, ry;
  pol(cx, cy, len, deg, tx, ty); pol(cx, cy, 18, deg + 180, bx, by); pol(cx, cy, 5, deg + 90, lx, ly); pol(cx, cy, 5, deg - 90, rx, ry);
  cv.fillTriangle(tx, ty, lx, ly, rx, ry, col); cv.fillTriangle(lx, ly, rx, ry, bx, by, col);
}
static void dialFace(int cx, int cy, int R, const char* title, int ty = -30) {
  cv.fillCircle(cx, cy, R, BRASS); cv.drawCircle(cx, cy, R, INK);
  cv.fillCircle(cx, cy, R - 8, CREAM); cv.drawCircle(cx, cy, R - 8, INK);
  text(title, cx, cy + ty, &fonts::FreeSerifBold9pt7b, INK, middle_center);
}
static void hub(int cx, int cy) { cv.fillCircle(cx, cy, 8, INK); cv.fillCircle(cx, cy, 3, BRASS); }
// 270 degree dial: ticks every minorStep, numbers every step
static void gauge(int cx, int cy, int R, const char* title, float v, float vmin, float vmax, float step, float minorStep, const String& readout, const String& unit) {
  dialFace(cx, cy, R, title);
  const float A0 = -135, A1 = 135; int ri = R - 10;
  int n = lroundf((vmax - vmin) / minorStep);
  for (int i = 0; i <= n; i++) {
    float val = vmin + i * minorStep, ang = A0 + (A1 - A0) * (val - vmin) / (vmax - vmin);
    float m = fmodf(val - vmin, step); bool major = m < 0.001f || step - m < 0.001f;
    int x1, y1, x2, y2; pol(cx, cy, ri, ang, x1, y1); pol(cx, cy, ri - (major ? 14 : 7), ang, x2, y2);
    cv.drawLine(x1, y1, x2, y2, INK); if (major) cv.drawLine(x1 + 1, y1, x2 + 1, y2, INK);
    if (major) { int lx, ly; pol(cx, cy, ri - 25, ang, lx, ly); text(String(val, 0), lx, ly, &fonts::FreeSerif9pt7b, INK, middle_center); }
  }
  if (!isnan(v)) needle(cx, cy, ri - 16, A0 + (A1 - A0) * constrain((v - vmin) / (vmax - vmin), 0.0f, 1.0f), NEEDLE);
  hub(cx, cy);
  text(readout, cx, cy + 72, &fonts::FreeSerifBold12pt7b, INK, middle_center);
  text(unit, cx, cy + 92, &fonts::FreeSerif9pt7b, INK, middle_center);
}
static void windDial(int cx, int cy, int R) {
  dialFace(cx, cy, R, "WIND", -44); int ri = R - 10;
  for (int d = 0; d < 360; d += 10) {
    bool maj = d % 90 == 0; int x1, y1, x2, y2; pol(cx, cy, ri, d, x1, y1); pol(cx, cy, ri - (maj ? 12 : (d % 30 == 0 ? 9 : 5)), d, x2, y2); cv.drawLine(x1, y1, x2, y2, INK);
  }
  const char* l[4] = {"N", "E", "S", "W"};
  for (int i = 0; i < 4; i++) { int x, y; pol(cx, cy, ri - 26, i * 90, x, y); text(l[i], x, y, &fonts::FreeSerifBold12pt7b, i == 0 ? NEEDLE : INK, middle_center); }
  text(fmt(S_WIND, cur.avg), cx, cy + 36, &fonts::FreeSerifBold12pt7b, INK, middle_center);
  text(String(cur.dirName) + "  gust " + fmt(S_WIND, cur.gust, false), cx, cy + 58, &fonts::FreeSerif9pt7b, INK, middle_center);
  if (!isnan(cur.dir)) needle(cx, cy, ri - 28, cur.dir, NEEDLE);   // points to where the wind comes from
  hub(cx, cy);
}
static void plate(int x, int y, int w, int h, const char* label, const String& big, const String& s1, const String& s2, bool smallBig = false) {
  cv.fillRoundRect(x, y, w, h, 8, CARD); cv.drawRoundRect(x, y, w, h, 8, BRASS); cv.drawRoundRect(x + 2, y + 2, w - 4, h - 4, 6, BRASS);
  text(label, x + w / 2, y + 20, &fonts::FreeSerif9pt7b, DIM, middle_center);
  text(big, x + w / 2, y + 56, smallBig ? (const lgfx::IFont*)&fonts::FreeSerifBold12pt7b : (const lgfx::IFont*)&fonts::FreeSerifBold18pt7b, TXT, middle_center);
  text(s1, x + w / 2, y + h - 44, &fonts::FreeSerif9pt7b, DIM, middle_center);
  text(s2, x + w / 2, y + h - 22, &fonts::FreeSerif9pt7b, DIM, middle_center);
}
String nextTide() {
  time_t n = time(nullptr);
  for (int i = 0; i < cur.nTide; i++) if (cur.tideT[i] > n) {
    struct tm t; localtime_r(&cur.tideT[i], &t); char b[40];
    snprintf(b, sizeof(b), "%s %d:%02d %s", cur.tideTy[i] == 'H' ? "High" : "Low", t.tm_hour % 12 == 0 ? 12 : t.tm_hour % 12, t.tm_min, t.tm_hour >= 12 ? "pm" : "am");
    return String(b) + (usUnits ? String("  ") + String(cur.tideFt[i], 1) + " ft" : String("  ") + String(cur.tideFt[i] * 0.3048f, 2) + " m");
  }
  return "--";
}
void drawNow() {
  cv.fillRect(0, TOP, 800, BOT - TOP, BG);
  if (!haveCur) { text("Waiting for the station...", 400, 230, &fonts::FreeSerif18pt7b, DIM, middle_center); return; }
  const int R = 108, CY = TOP + 4 + R;
  String tr = isnan(cur.trend) ? String("mbar") : String("mbar  ") + (cur.trend >= 0 ? "+" : "") + String(cur.trend, 1);
  gauge(135, CY, R, "BAROMETER", cur.p, 960, 1050, 30, 6, fmt(S_P, cur.p, false), tr);
  if (usUnits) gauge(400, CY, R, "TEMP", cvt(S_T, cur.t), -20, 120, 20, 5, fmt(S_T, cur.t, false), "deg F");
  else         gauge(400, CY, R, "TEMP", cvt(S_T, cur.t), -30, 50, 10, 2, fmt(S_T, cur.t, false), "deg C");
  windDial(665, CY, R);
  const int PY = CY + R + 12, PH = BOT - 6 - PY, PW = 188, PG = 10, PX = 10;
  plate(PX, PY, PW, PH, "HUMIDITY", fmt(S_RH, cur.rh, false) + "%", String("dew ") + fmt(S_T, cur.dew, false), String("feels ") + fmt(S_T, cur.feels, false));
  plate(PX + (PW + PG), PY, PW, PH, "RAIN TODAY", (usUnits ? String(cur.rainDay / 25.4f, 2) : String(cur.rainDay, 1)) + (usUnits ? " in" : " mm"), String("last hr ") + (usUnits ? String(cur.rainHr / 25.4f, 2) : String(cur.rainHr, 1)), "");
  plate(PX + 2 * (PW + PG), PY, PW, PH, "UV INDEX", isnan(cur.uvi) ? "--" : String(cur.uvi, 1), isnan(cur.lux) ? "" : String(cur.lux, 0) + " lux", "");
  String nt = nextTide(); int sp = nt.indexOf("  ");
  plate(PX + 3 * (PW + PG), PY, PW, PH, "NEXT TIDE", sp > 0 ? nt.substring(0, sp) : nt, sp > 0 ? nt.substring(sp + 2) : String(""), "Mattapoisett", true);
}

// -------- charts
Series activeSeries() {
  bool wk = selRange == 5;
  Series s; s.v = wk ? week[selSeries] : hist[selSeries]; s.v2 = selSeries == S_WIND ? (wk ? week[NSER] : hist[NSER]) : nullptr;
  s.n = wk ? weekN : histN; s.step = wk ? 3600 : histStep; return s;
}
void drawChart() {
  cv.fillRect(0, TOP, 800, BOT - TOP, BG);
  // series buttons (left column)
  for (int i = 0; i < NSER; i++) {
    int y = TOP + 4 + i * 56; bool on = i == selSeries;
    cv.fillRoundRect(8, y, 150, 50, 8, on ? ACC : CARD);
    text(serName[i], 83, y + 25, &fonts::FreeSans9pt7b, on ? BG : TXT, middle_center);
  }
  // range buttons (top row)
  for (int i = 0; i < 6; i++) {
    int x = 172 + i * 104; bool on = i == selRange;
    cv.fillRoundRect(x, TOP + 4, 96, 40, 8, on ? ACC : CARD);
    text(rangeName[i], x + 48, TOP + 24, &fonts::FreeSansBold12pt7b, on ? BG : TXT, middle_center);
  }
  Series s = activeSeries();
  int want = selRange == 5 ? 168 : rangeH[selRange] * 3600 / (int)s.step;
  int n = min(want, s.n), off = s.n - n;
  int px = 220, py = TOP + 64, pw = 560, ph = BOT - py - 30;
  cv.fillRoundRect(166, TOP + 52, 628, BOT - TOP - 56, 10, CARD);
  if (n < 2) {
    text(selRange == 5 && !sdOk ? "7 day view needs the SD card" : "Not enough data yet", 480, TOP + 200, &fonts::FreeSans12pt7b, DIM, middle_center);
    return;
  }
  float lo = 1e9, hi = -1e9;
  for (int i = 0; i < n; i++) for (int k = 0; k < 2; k++) {
    const float* a = k ? s.v2 : s.v; if (!a) continue; float v = a[off + i]; if (isnan(v)) continue;
    v = cvt(selSeries, v); lo = min(lo, v); hi = max(hi, v);
  }
  if (lo > hi) { text("No readings", 480, TOP + 200, &fonts::FreeSans12pt7b, DIM, middle_center); return; }
  if (selSeries == S_RAIN || selSeries == S_UV || selSeries == S_WIND) lo = min(lo, 0.0f);
  if (hi - lo < 0.01f) { hi += 0.5f; lo -= 0.5f; }
  float pad = (hi - lo) * 0.08f; hi += pad; if (lo != 0) lo -= pad;
  for (int g = 0; g <= 4; g++) {
    int y = py + ph - ph * g / 4; cv.drawFastHLine(px, y, pw, lcd.color888(55, 63, 78));
    text(String(lo + (hi - lo) * g / 4, hi - lo < 5 ? 2 : (hi - lo < 50 ? 1 : 0)), px - 6, y, &fonts::FreeSans9pt7b, DIM, middle_right);
  }
  // time labels
  time_t nowT = time(nullptr);
  for (int g = 0; g <= 4; g++) {
    int x = px + pw * g / 4; long back = (long)(n - 1) * s.step * (4 - g) / 4; time_t tt = nowT - back; struct tm t; localtime_r(&tt, &t); char b[16];
    if (selRange == 5) strftime(b, sizeof(b), "%a %d", &t); else strftime(b, sizeof(b), "%H:%M", &t);
    text(b, x, py + ph + 6, &fonts::FreeSans9pt7b, DIM, top_center);
  }
  for (int k = 1; k >= 0; k--) {
    const float* a = k ? s.v2 : s.v; if (!a) continue; uint32_t col = k ? WARM : ACC;
    int lx = -1, ly = 0;
    for (int i = 0; i < n; i++) {
      float v = a[off + i]; if (isnan(v)) { lx = -1; continue; }
      int x = px + (int)((long)pw * i / (n - 1)), y = py + ph - (int)((cvt(selSeries, v) - lo) / (hi - lo) * ph);
      if (lx >= 0) { cv.drawLine(lx, ly, x, y, col); cv.drawLine(lx, ly + 1, x, y + 1, col); }
      lx = x; ly = y;
    }
  }
  String head = String(serName[selSeries]) + " (" + unitOf(selSeries) + ")";
  if (selSeries == S_WIND) head += "  blue avg, orange gust";
  text(head, px, TOP + 54, &fonts::FreeSans9pt7b, DIM);
  if (crossIdx >= 0 && crossIdx < n) {
    int x = px + (int)((long)pw * crossIdx / (n - 1)); cv.drawFastVLine(x, py, ph, TXT);
    time_t tt = nowT - (long)(n - 1 - crossIdx) * s.step; struct tm t; localtime_r(&tt, &t); char b[32]; strftime(b, sizeof(b), selRange == 5 ? "%a %H:%M" : "%H:%M", &t);
    String r = String(b) + "   " + fmt(selSeries, s.v[off + crossIdx]); if (s.v2) r += "   gust " + fmt(selSeries, s.v2[off + crossIdx]);
    text(r, px + pw, TOP + 54, &fonts::FreeSansBold12pt7b, TXT, top_right);
  }
}
void chartTouch(int x) {
  Series s = activeSeries(); int want = selRange == 5 ? 168 : rangeH[selRange] * 3600 / (int)s.step; int n = min(want, s.n);
  if (n < 2) return; int idx = constrain((x - 220) * (n - 1) / 560, 0, n - 1);
  if (idx != crossIdx) { crossIdx = idx; drawChart(); cv.pushSprite(0, 0); }
}

// -------- status
void drawStatus() {
  cv.fillRect(0, TOP, 800, BOT - TOP, BG);
  int y = TOP + 8; auto row = [&](const char* k, const String& v, uint32_t c = TXT) { text(k, 24, y, &fonts::FreeSans12pt7b, DIM); text(v, 260, y, &fonts::FreeSans12pt7b, c); y += 34; };
  row("Wi-Fi", WiFi.status() == WL_CONNECTED ? WiFi.SSID() + "  " + String(WiFi.RSSI()) + " dBm" : String("not connected"), WiFi.status() == WL_CONNECTED ? GOOD : BAD);
  row("This display", WiFi.localIP().toString());
  row("Station", stationIp.length() ? stationIp : String("not found"), stationIp.length() ? TXT : BAD);
  row("Last reading", haveCur ? String((millis() - lastCurOk) / 1000) + " s ago" : String("never"), haveCur && millis() - lastCurOk < 30000 ? GOOD : BAD);
  row("Station sensors", haveCur ? String("SHT4x ") + (cur.okSht ? "ok" : "MISSING") + "   BMP580 " + (cur.okBmp ? "ok" : "MISSING") + "   LTR390 " + (cur.okLtr ? "ok" : "MISSING") : String("--"));
  row("SD card log", sdMsg, sdOk ? GOOD : BAD);
  row("Touch", touchDiag + "   last tap " + lastTap);
  row("ThingSpeak", cfgKey.length() ? tsMsg + (lastUploadOk ? "   last ok " + String((millis() - lastUploadOk) / 1000) + " s ago" : String("")) : String("not set up (add THINGSPEAK_WRITE_KEY)"), tsMsg == "ok" ? GOOD : (cfgKey.length() ? WARM : DIM));
  cv.fillRoundRect(24, y + 12, 300, 52, 10, CARD);
  text(usUnits ? "Units: F  mph  in  (mbar)" : "Units: C  m/s  mm  (mbar)", 174, y + 38, &fonts::FreeSans12pt7b, TXT, middle_center);
  text("tap to change", 340, y + 38, &fonts::FreeSans9pt7b, DIM, middle_left);
}

void redraw() {
  drawTop();
  if (screen == SCR_NOW) drawNow(); else if (screen == SCR_CHART) drawChart(); else drawStatus();
  drawTabs(); dirty = false;
  cv.pushSprite(0, 0);
}
void onTap(int x, int y) {
  if (y >= BOT) {
    int i = constrain((x - 10) / 262, 0, 2);
    if (i != screen) { screen = i; crossIdx = -1; if (screen == SCR_CHART && selRange == 5) loadWeek(); dirty = true; }
    return;
  }
  if (screen == SCR_CHART) {
    if (x < 162) { int i = (y - TOP - 4) / 56; if (i >= 0 && i < NSER) { selSeries = i; crossIdx = -1; dirty = true; } }
    else if (y < TOP + 48) { int i = (x - 172) / 104; if (i >= 0 && i < 6) { selRange = i; crossIdx = -1; if (i == 5) loadWeek(); dirty = true; } }
    else chartTouch(x);
  } else if (screen == SCR_STATUS) {
    if (y > TOP + 8 + 34 * 7 && x < 330) { usUnits = !usUnits; prefs.putBool("us", usUnits); dirty = true; }
  } else if (screen == SCR_NOW) {
    if (y < TOP + 6 + 176 * 2 + 10) { usUnits = !usUnits; prefs.putBool("us", usUnits); dirty = true; }   // tap any tile to swap units
  }
}

// ---------------------------------------------------------------- main
// CrowPanel 7.0 in hardware V3.0 and later reset the GT911 touch chip through a PCA9557 I/O expander (I2C 0x18 on the touch bus).
// Without this pulse the touch chip never starts. Older revisions have no expander and the code below skips itself.
static uint8_t scanBus(String* list) {
  uint8_t gt = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { if (list) *list += String(" 0x") + String(a, HEX); if (a == 0x14 || a == 0x5D) gt = a; }
  }
  return gt;
}
// Tries several reset sequences for the touch chip until a GT911 answers. Result goes to touchDiag (shown on screen).
static void touchReset() {
  // Elecrow's own CrowPanel 5/7 inch code drives these pins low before the touch reset (38 is the GT911 INT line, 17/18/42 the speaker amp)
  const uint8_t lowPins[4] = {38, 17, 18, 42};
  for (uint8_t p : lowPins) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  delay(10);
  Wire.begin(19, 20); Wire.setClock(100000);
  Wire.beginTransmission(0x18);
  bool pca = Wire.endTransmission() == 0;
  auto wr = [](uint8_t reg, uint8_t v) { Wire.beginTransmission(0x18); Wire.write(reg); Wire.write(v); Wire.endTransmission(); };
  String found; uint8_t gt = scanBus(&found);
  touchDiag = String("PCA9557 ") + (pca ? "yes" : "no") + "  first scan:" + (found.length() ? found : String(" none"));
  if (!gt && pca) {
    static const int order[5] = {4, 0, 1, 2, 3};
    for (int k = 0; k < 5 && !gt; k++) {
      int strat = order[k];
      switch (strat) {
        case 4: wr(0x03, 0x00); wr(0x01, 0x00); delay(20); wr(0x01, 0x01); delay(100); wr(0x03, 0x02); break;   // Elecrow library behaviour: ALL 8 pins outputs and low, then IO0 high, IO1 input
        case 0: wr(0x03, 0xFC); wr(0x01, 0x00); delay(20); wr(0x01, 0x01); delay(100); wr(0x03, 0xFE); break;   // Elecrow V3.0 sequence (INT low -> 0x5D)
        case 1: wr(0x03, 0xFC); wr(0x01, 0x02); delay(20); wr(0x01, 0x03); delay(100); wr(0x03, 0xFE); break;   // INT high at reset -> 0x14
        case 2: wr(0x03, 0x00); wr(0x01, 0x00); delay(50); wr(0x01, 0xFF); delay(200); wr(0x03, 0xFC); break;   // toggle every pin, unknown wiring
        case 3: wr(0x03, 0xFD); wr(0x01, 0x00); delay(20); wr(0x01, 0x02); delay(100); wr(0x03, 0xFF); break;   // swap IO0/IO1 roles
      }
      delay(250);
      gt = scanBus(nullptr);
      touchDiag += String("  try") + strat + (gt ? " OK" : " no");
    }
  }
  if (gt) { lcd.setTouchAddr(gt); touchDiag += String("  GT911 at 0x") + String(gt, HEX); }
  else { String f2; scanBus(&f2); touchDiag += "  final scan:" + (f2.length() ? f2 : String(" none")) + "  NO GT911"; }
  Serial.println("touch: " + touchDiag);
  Wire.end();
}

void setup() {
  Serial.begin(115200);
  touchReset();
  lcd.init(); lcd.setRotation(0); lcd.setBrightness(90);
  cv.setPsram(true); cv.setColorDepth(16);
  if (!cv.createSprite(800, 480)) Serial.println("sprite alloc failed");
  cv.fillScreen(BG);
  text("Starting...", 400, 200, &fonts::FreeSans18pt7b, DIM, middle_center);
  { String d = "Touch: " + touchDiag; int y = 260;
    while (d.length()) { int cut = d.length() > 56 ? d.lastIndexOf(' ', 56) : d.length(); if (cut <= 0) cut = d.length() > 56 ? 56 : d.length(); text(d.substring(0, cut), 400, y, &fonts::FreeSans12pt7b, TXT, middle_center); d = d.substring(cut); d.trim(); y += 28; } }
  cv.pushSprite(0, 0); delay(8000);
  prefs.begin("disp", false); usUnits = prefs.getBool("us", DEFAULT_US_UNITS);
  cfgSsid = keepSetting("ssid", WIFI_SSID, "YOUR_WIFI_NAME"); cfgPass = keepSetting("pass", WIFI_PASSWORD, "YOUR_WIFI_PASSWORD");
  cfgKey = keepSetting("tskey", THINGSPEAK_WRITE_KEY, ""); cfgIp = keepSetting("stip", STATION_IP, "");
  sdBegin();
  WiFi.mode(WIFI_STA); WiFi.setHostname("weatherdisplay"); WiFi.begin(cfgSsid.c_str(), cfgPass.c_str());
  uint32_t t0 = millis(); while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) delay(250);
  configTzTime(TZ_POSIX, "pool.ntp.org", "time.nist.gov");
  MDNS.begin("weatherdisplay");
  if (sdOk) loadWeek();
  redraw();
}

void loop() {
  static uint32_t tPoll = 0, tHist = 0, tUp = 0, tLog = 0, tClock = 0, tWifi = 0, tNow = 0;
  static bool wasDown = false; static int lastX = 0;
  uint32_t now = millis();
  // touch
  int32_t tx, ty; bool down = lcd.getTouch(&tx, &ty) > 0;
  if (down && !wasDown) { Serial.printf("tap %d,%d\n", (int)tx, (int)ty); lastTap = String((int)tx) + "," + String((int)ty); onTap(tx, ty); }
  else if (down && screen == SCR_CHART && ty > TOP + 48 && ty < BOT && tx > 166 && tx != lastX) { chartTouch(tx); }
  if (down) lastX = tx; wasDown = down;
  // network jobs
  if (WiFi.status() != WL_CONNECTED) { if (now - tWifi > 15000) { tWifi = now; WiFi.disconnect(); WiFi.begin(cfgSsid.c_str(), cfgPass.c_str()); } }
  else {
    if (now - tPoll >= POLL_MS || tPoll == 0) { tPoll = now; if (pollCurrent() && screen == SCR_NOW) dirty = true; }
    if (!histOk ? now - tHist >= 15000 : now - tHist >= HISTORY_MS) { tHist = now; if (pollHistory() && screen == SCR_CHART && selRange < 5 && crossIdx < 0) dirty = true; }
    if (now - tUp >= UPLOAD_MS && haveCur && now - lastCurOk < 30000) { tUp = now; uploadThingSpeak(); if (screen == SCR_STATUS) dirty = true; }
  }
  if (now - tLog >= 60000 && haveCur && now - lastCurOk < 30000) { tLog = now; sdLogMinute(); sdLogHourly(); }
  if (now - tClock >= 20000) { tClock = now; drawTop(); cv.pushSprite(0, 0); if (screen == SCR_STATUS) dirty = true; }
  if (dirty) redraw();
  delay(15);
}
