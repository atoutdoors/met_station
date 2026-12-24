#include "wx_math.h"
#include <stdio.h>
#include <assert.h>
#include <cstring>
using namespace wx;
int main(){
  // every vane resistance must map back to its own index, with 10k pull-up and 3.3 V
  for(int i=0;i<16;i++){
    float rp=VANE_OHMS[i]*30000.0f/(VANE_OHMS[i]+30000.0f);        // vane in parallel with 30 k
    float mv=3300.0f*rp/(rp+10000.0f);
    assert(vaneIndex(vaneResistance(mv,3300,10000,30000))==i);
    // survive +-10 mV of ADC error (closest pair is 28 mV apart)
    assert(vaneIndex(vaneResistance(mv+10,3300,10000,30000))==i && vaneIndex(vaneResistance(mv-10,3300,10000,30000))==i);
  }
  for(int i=0;i<16;i++){ float mv=vaneExpectedMv(i,3300,10000,30000); assert(vaneIndexMv(mv,3300,10000,30000)==i); assert(vaneIndexMv(mv+12,3300,10000,30000)==i && vaneIndexMv(mv-12,3300,10000,30000)==i); }
  assert(fabsf(hzToMs(1,2.4f)-0.6667f)<0.001f);
  assert(fabsf(dewPointC(20,50)-9.27f)<0.1f);
  assert(fabsf(feelsLikeC(32,70,2)-41.0f)<2.0f);      // heat index ~ 41C at 90F 70%
  assert(fabsf(feelsLikeC(-5,50,10)-(-13.7f))<0.5f);  // wind chill sanity
  assert(fabsf(seaLevelHpa(1000,100)-1012.0f)<1.5f);
  WindTracker w; for(int i=0;i<200;i++) w.add(i<100?2.0f:5.0f, 90);
  assert(fabsf(w.avgSpeed(120)-((20*2.0f+100*5.0f)/120))<0.01f);
  assert(fabsf(w.gust()-5.0f)<0.01f); assert(fabsf(w.avgDir(120)-90)<0.5f);
  WindTracker w2; for(int i=0;i<60;i++) w2.add(3, 350); for(int i=0;i<60;i++) w2.add(3, 10);
  assert(fabsf(w2.avgDir(120)-0)<1 || fabsf(w2.avgDir(120)-360)<1);
  RainTracker r; r.tip(100); r.tip(100); r.tip(105); r.tip(150);
  assert(r.tipsLast(150,60)==4); assert(r.tipsLast(150,10)==1); assert(r.tipsLast(170,60)==1); assert(r.tipsLast(200,60)==1); assert(r.tipsLast(211,60)==0);
  assert(!strcmp(compassName(0),"N")&&!strcmp(compassName(359),"N")&&!strcmp(compassName(90),"E")&&!strcmp(compassName(225),"SW"));
  puts("all math tests passed"); return 0; }
