// Pure math and logic (no Arduino calls) so it can be tested on a computer.
#pragma once
#include <math.h>
#include <stdint.h>

namespace wx {

// SparkFun SEN-15901 vane: resistance for each of 16 directions (ohms)
static const float VANE_OHMS[16] = {33000,6570,8200,891,1000,688,2200,1410,3900,3140,16000,14120,120000,42120,64900,21880};
static const char* const COMPASS[16] = {"N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"};

inline float resistanceFromMv(float mv, float vcc_mv, float rpull) {
  if (mv < 1) mv = 1;
  if (mv > vcc_mv - 1) mv = vcc_mv - 1;
  return rpull * mv / (vcc_mv - mv);
}
// Remove the parallel resistor (30 k on Rev 1) to get the vane's own resistance
inline float vaneResistance(float mv, float vcc_mv, float rpull, float rpar) {
  float reff = resistanceFromMv(mv, vcc_mv, rpull);
  if (rpar <= 0) return reff;
  if (reff >= rpar * 0.999f) return 1e6f;
  return reff * rpar / (rpar - reff);
}
// returns index 0..15 of the closest vane position (compared on a log scale)
inline int vaneIndex(float ohms) {
  int best = 0; float bd = 1e9f;
  for (int i = 0; i < 16; i++) {
    float d = fabsf(logf(ohms) - logf(VANE_OHMS[i]));
    if (d < bd) { bd = d; best = i; }
  }
  return best;
}
// Expected pin voltage for each vane position with this board (pull-up rpull, optional parallel resistor rpar)
inline float vaneExpectedMv(int i, float vcc_mv, float rpull, float rpar) {
  float r = VANE_OHMS[i];
  if (rpar > 0) r = r * rpar / (r + rpar);
  return vcc_mv * r / (r + rpull);
}
// Closest position compared in millivolts (the ADC error is roughly constant in mV, so this is the fair comparison)
inline int vaneIndexMv(float mv, float vcc_mv, float rpull, float rpar) {
  int best = 0; float bd = 1e9f;
  for (int i = 0; i < 16; i++) {
    float d = fabsf(mv - vaneExpectedMv(i, vcc_mv, rpull, rpar));
    if (d < bd) { bd = d; best = i; }
  }
  return best;
}
inline float vaneDegrees(float ohms, float offset) {
  float d = vaneIndex(ohms) * 22.5f + offset;
  while (d >= 360) d -= 360;
  while (d < 0) d += 360;
  return d;
}
inline const char* compassName(float deg) {
  int i = (int)floorf(deg / 22.5f + 0.5f) & 15;
  return COMPASS[i];
}
inline float hzToMs(float hz, float kmh_per_hz) { return hz * kmh_per_hz / 3.6f; }

inline float dewPointC(float t, float rh) {
  if (rh < 1) rh = 1;
  const float a = 17.62f, b = 243.12f;
  float g = logf(rh / 100.0f) + a * t / (b + t);
  return b * g / (a - g);
}
inline float cToF(float c) { return c * 1.8f + 32.0f; }
inline float fToC(float f) { return (f - 32.0f) / 1.8f; }

// "Feels like" in C. Heat index (NWS Rothfusz) above 80 F, wind chill below 50 F.
inline float feelsLikeC(float tc, float rh, float wind_ms) {
  float tf = cToF(tc), mph = wind_ms * 2.23694f;
  if (tf >= 80.0f) {
    float hi = -42.379f + 2.04901523f*tf + 10.14333127f*rh - 0.22475541f*tf*rh - 0.00683783f*tf*tf
             - 0.05481717f*rh*rh + 0.00122874f*tf*tf*rh + 0.00085282f*tf*rh*rh - 0.00000199f*tf*tf*rh*rh;
    return fToC(hi);
  }
  if (tf <= 50.0f && mph > 3.0f) {
    float p = powf(mph, 0.16f);
    return fToC(35.74f + 0.6215f*tf - 35.75f*p + 0.4275f*tf*p);
  }
  return tc;
}
inline float seaLevelHpa(float station_hpa, float alt_m) {
  return station_hpa * powf(1.0f - alt_m / 44330.0f, -5.255f);
}

// ---------- wind: 1 s samples, 2 min average, 1 hour gust ----------
class WindTracker {
 public:
  static const int NS = 3600;     // speed history: one hour
  static const int N = 600;       // direction history: ten minutes (NS is a multiple of N)
  void add(float ms, float dirDeg) {
    float c = ms * 100.0f; if (c > 65000.0f) c = 65000.0f; if (c < 0) c = 0;
    spd[i] = (uint16_t)(c + 0.5f); dx[i % N] = ms * sinf(dirDeg * 0.0174533f); dy[i % N] = ms * cosf(dirDeg * 0.0174533f);
    lastDir = dirDeg; i = (i + 1) % NS; if (n < NS) n++;
  }
  float avgSpeed(int seconds) const {
    int k = seconds < n ? seconds : n; if (!k) return 0; float s = 0;
    for (int j = 1; j <= k; j++) s += spd[(i - j + NS) % NS];
    return s / 100.0f / k;
  }
  float gust(int seconds = 3600) const {   // highest 3 s average in the last `seconds` (default: the last hour)
    int w = seconds < n ? seconds : n;
    if (w < 3) return w ? avgSpeed(w) : 0;
    float best = 0;
    for (int j = 1; j <= w - 2; j++) {
      float s = spd[(i - j + NS) % NS] + spd[(i - j - 1 + NS) % NS] + spd[(i - j - 2 + NS) % NS];
      if (s / 300.0f > best) best = s / 300.0f;
    }
    return best;
  }
  float avgDir(int seconds) const {  // wind-weighted vector average (up to 10 min)
    int k = seconds < n ? seconds : n; if (k > N) k = N; float sx = 0, sy = 0;
    for (int j = 1; j <= k; j++) { int q = ((i - j + NS) % NS) % N; sx += dx[q]; sy += dy[q]; }
    if (fabsf(sx) + fabsf(sy) < 0.01f) return lastDir;
    float d = atan2f(sx, sy) * 57.29578f; if (d < 0) d += 360; return d;
  }
 private:
  uint16_t spd[NS] = {0}; float dx[N] = {0}, dy[N] = {0}; float lastDir = 0; int i = 0, n = 0;
};

// ---------- rain: per-minute buckets ----------
class RainTracker {
 public:
  void tip(uint32_t minuteNow) { slot(minuteNow)->tips++; }
  uint32_t tipsLast(uint32_t minuteNow, uint32_t minutes) const {
    uint32_t s = 0;
    for (int j = 0; j < 60; j++)
      if (b[j].minute <= minuteNow && minuteNow - b[j].minute < minutes && b[j].valid) s += b[j].tips;
    return s;
  }
 private:
  struct B { uint32_t minute = 0; uint16_t tips = 0; bool valid = false; } b[60];
  B* slot(uint32_t m) { B* x = &b[m % 60]; if (!x->valid || x->minute != m) { x->minute = m; x->tips = 0; x->valid = true; } return x; }
};

}  // namespace wx
