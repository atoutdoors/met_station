from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
Tt=ParagraphStyle('tt',fontName='Times-Roman',fontSize=24,leading=29,spaceAfter=4)
H=ParagraphStyle('h',fontName='Times-Roman',fontSize=16.5,leading=21,spaceBefore=10,spaceAfter=6,keepWithNext=1)
H2=ParagraphStyle('h2',fontName='Times-Roman',fontSize=13,leading=17,spaceBefore=8,spaceAfter=4,keepWithNext=1)
P=ParagraphStyle('p',fontName='Helvetica',fontSize=10.5,leading=14,spaceAfter=5)
Bu=ParagraphStyle('b',parent=P,leftIndent=14,bulletIndent=2,spaceAfter=2)
Nu=ParagraphStyle('n',parent=P,leftIndent=18,bulletIndent=0,spaceAfter=3)
T=ParagraphStyle('t',fontName='Helvetica',fontSize=9.5,leading=12.5)
def bl(items): return [Paragraph(i,Bu,bulletText='\u2022') for i in items]
def nl(items): return [Paragraph(i,Nu,bulletText='%d.'%(k+1)) for k,i in enumerate(items)]
def tbl(rows,w):
    t=Table([[Paragraph(c,T) for c in r] for r in rows],colWidths=w,repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eeeeee')),('VALIGN',(0,0),(-1,-1),'TOP')]))
    return t
s=[Paragraph('Rev 1 weather station: build manual',Tt),
Paragraph('Updated Dec 22, 2026 \u00b7 Aidan Thayer',P),Spacer(1,6),
Paragraph('Summary',H),
Paragraph('Rev 1 is a DIY weather station that measures wind speed and direction, rainfall, temperature, humidity, barometric pressure, light and UV index and serves them on a dashboard that any phone or computer on your home Wi-Fi can open. It is the first design that has actually been built, and every sensor has been read and shown on the dashboard on the bench. It runs from a 12 V supply, such as a car battery, and the whole station mounts on one 20 mm \u00d7 580 mm mast.',P),
Paragraph('A Seeed XIAO ESP32-C3 reads the sensors. A SparkFun SEN-15901 kit provides the anemometer, wind vane and tipping-bucket rain gauge. An SHT41 measures temperature and humidity inside a 3D printed, louvered radiation shield. A BMP580 measures pressure inside the electronics box, and an LTR390 measures light and UV inside its own sealed, PTFE-windowed housing on the mast. The input board takes 12 V through a fuse, a TVS diode and a regulator, and clamps and filters every sensor line. It is built on perfboard, and a PCB version is included for future builds. The firmware serves a live dashboard with a wind compass, 24 hour history and Mattapoisett tides. It also gives you a Wi-Fi setup page, over-the-air updates and a fallback access point. Everything exposed to the weather is a factory-sealed part or a printed part that sheds water. The electronics board, radiation shield, UV housing, board vise, mast clamps and box mount are printed and fitted. The wind vane is calibrated on the mounted station. Temperature and pressure checks against a reference and Wi-Fi range from the mast are still to do (see Build progress).',P),
Paragraph('Design and why it is reliable',H),
tbl([['Area','Choice','Why it is reliable'],
['Main enclosure','Hammond 1554C2GYCL, IP68 polycarbonate, 120 \u00d7 65 \u00d7 40 mm, gasketed lid','Factory gasket and seal. It has no light window, only four glands in the bottom end wall.'],
['UV and light sensor','LTR390 in a separate printed housing on the mast, behind a flat PTFE window facing up','PTFE passes UV. The sensor sits in its own sealed housing, so it cannot leak into the electronics box, and it faces the sky.'],
['Temperature and humidity','SHT41 in the radiation shield, with a built-in heater','Good humidity accuracy; the heater clears condensation. Its board is not waterproof, so the shield is designed to keep it dry.'],
['Radiation shield','Printed shield of four 45 degree cone louvers and a roof, on a base with one mast clamp','Cones shed water outward; drip lips overlap so wind-driven rain has to travel uphill. No supports, 7 parts.'],
['Pressure','BMP580 inside the box','Pressure reads correctly in a sealed box.'],
['Wind vane','XIAO\u2019s ADC, 10 k\u03a9 pull-up and a 30 k\u03a9 parallel resistor, with a lookup table','One less board; the 16 positions are far enough apart.'],
['I2C wiring','STEMMA QT cables: XIAO, BMP580, box gland, UV housing, SHT41','Few solder joints; one cable leaves the box.'],
['Cable entry','4 PG7 glands in the box\u2019s bottom face; 2 more in the floor of the UV housing, pointing straight down','Cables drip away from every entry.'],
['Board mounting','Printed vise that grips only the two short ends of the perfboard and screws to the box plate with #10 screws','No parts are covered, and wires can leave from the long sides.'],
['Mounting','20 mm mast; printed split clamps for the shield, UV housing and box','The kit mast, arm and sensors are used as supplied.']],[95,190,183]),
Paragraph('Wind, rain and vane connect to D1 (vane, GPIO3), D2 (wind, GPIO4) and D3 (rain, GPIO5) with 10 k\u03a9 pull-ups and BAT85 clamp diodes. I2C is on D4 and D5, and every Adafruit board has its own pull-ups. Power is 12 V DC on a screw terminal on the board.',P),
Paragraph('Parts list',H),
Paragraph('All electronics are one DigiKey order. Prices marked * are estimates that were not confirmed in a DigiKey cart. Check every line, price and stock level before buying (the BMP580 is a new part).',P),
tbl([['Part','DigiKey no.','Qty','Unit (USD)','Line (USD)','Used for'],
['SparkFun Weather Meter Kit SEN-15901','1568-15901-ND','1','79.95','79.95','Anemometer, vane, rain gauge, mast, arm, clamps'],
['Seeed XIAO ESP32-C3','1597-113991054-ND','1','5.25','5.25','Microcontroller and Wi-Fi'],
['Adafruit SHT41','1528-5776-ND','1','5.95*','5.95','Temperature and humidity, in shield'],
['Adafruit BMP580','1528-6411-ND','1','7.95*','7.95','Pressure, inside box'],
['Adafruit LTR390','1528-4831-ND','1','4.95','4.95','Light and UV, in the UV housing'],
['Hammond 1554C2GYCL','HM1518-ND','1','21.58*','21.58','IP68 enclosure'],
['Adafruit STEMMA QT cable, 400 mm','1528-5385-ND','3','1.50*','4.50','I2C chain; ends cut off where cables pass through glands'],
['Phoenix PG7 cable gland, 3\u20136.5 mm','1424495-ND','6','0.64','3.84','4 on the box (wind, rain, I2C, 12 V) and 2 on the UV housing'],
['PG7 nylon locknut','RPC3640-ND','6','0.40','2.40','Gland nuts'],
['70 \u00d7 50 mm perfboard','1528-4786-ND','1','2.95','2.95','Input circuit board'],
['10 k\u03a9 1% resistor','13-MFR25SFBE52-10K-ND','10','0.041','0.41','3 pull-ups + 3 for the 30 k\u03a9 vane resistor'],
['1 k\u03a9 resistor','1.0KQBK-ND','10','0.036','0.36','Series protection, 3 used'],
['100 nF capacitor','445-174245-1-ND','10','0.177','1.77','3 input filters + decoupling'],
['47 \u00b5F capacitor','P14478-ND','2','0.37','0.74','Bulk on 3V3'],
['BAT85 Schottky diode','BAT85S-TAPCT-ND','6','0.305','1.83','Clamps, 2 per input'],
['12 V input: Phoenix 1935161 terminal; RXEF020 fuse; P6KE36A TVS; 3 \u00d7 1N5819; Panasonic ECA-1JM100I 10 \u00b5F 63 V; RECOM R-78HB5.0-0.5','277-1667-ND, RXEF020HF-ND, P6KE36ALFCT-ND, 1N5819-TPCT-ND, P19534CT-ND, 945-1061-ND','1 set','about 6','about 6','Protects and regulates the 12 V input (see Power)']],[118,98,28,44,44,136]),
Paragraph('Total about $150.80 for the electronics, or about $160 delivered with shipping and tariff. Without the BMP580 it is about $8 less.',P),
Paragraph('Bought separately',H2)]
s+=bl(['3 \u00d7 M3 threaded rod about 60 mm long, with 6 M3 nuts (shield).','4 \u00d7 #4-40 \u00d7 1/2 in screws with #4-40 nuts (shield clamp to base).','2 \u00d7 M4 \u00d7 25 mm bolts with 2 M4 nuts (shield clamp collar).','2 \u00d7 M2.5 screws and nuts (SHT41 bracket to base).','3 mm threaded rod about 30 mm with nuts, for the UV housing clamp and the box clamp (and 4 \u00d7 M3 screws for the box plate).','4 \u00d7 M2 self-tapping screws about 6 mm (UV housing ring).','Board vise: 2 \u00d7 M4 \u00d7 30 mm (1-1/4 in) bolts with 4 M4 nuts (two are jam nuts), and 4 \u00d7 #10 screws to fix it to the box plate.','0.5\u20131 mm white PTFE sheet, a 30 \u00d7 22 mm piece for the UV window.','Outdoor neutral-cure silicone, adhesive-lined heat-shrink, UV-rated cable ties, a 12 V supply or battery with two-core outdoor cable.','White PETG for printing (ASA only if you have an enclosed printer; it warps on an open one such as the A1 mini).','Tools: soldering iron, 12.5 mm step drill, multimeter, wire strippers.'])
s+=[Paragraph('Printed parts (PETG, A1 mini bed, no supports)',H2),
tbl([['Group','Files','Notes'],
['Radiation shield','shield_v3_base, louver1\u20134, roof, mast_clamp','7 parts; see the shield section'],
['UV housing','UV housing with mast clamp v4, uv_housing_ring','Body with mast collar (glands in the floor), and the retaining ring'],
['Board vise','Perfboard vise base v4 two bolts, Perfboard vise slider wide slot','Fixed jaw and base, and the sliding jaw (both with a 1/4 in slot)'],
['Box clamp','box_mast_clamp_rev1','Collar plus a flat plate the box screws to'],
['SHT41 bracket','sht41_bracket_rev1','Holds the SHT41 upright on the shield base']],[100,190,178])]
s+=[PageBreak(),Paragraph('Build instructions',H),
Paragraph('Build and test everything on the bench before anything goes outside. Allow about a day, plus print time.',P)]
s+=nl(['<b>Print the parts</b> listed above in white PETG: 0.20 mm layers, 4 walls, 20% infill. Print the shield louvers and roof as supplied (flat side down); nothing needs supports.',
'<b>Prepare the box.</b> Drill four 12.5 mm holes in one 65 mm end wall, which will face down. Fit the PG7 glands with their locknuts inside, hand-tight plus a quarter turn. The lid has no window. Spray-test the empty box with plugs in the glands for a minute and check inside with a dry paper towel.',
'<b>Build the input board</b> following the Electronics board wiring manual later in this document (three identical inputs, the 30 k\u03a9 vane resistor, the 12 V input and the 4-pin I2C header J2). Then do the bring-up checks below before connecting any sensor.',
'<b>Identify the kit wires.</b> Cut the RJ11 plugs off the wind and rain cables. With a multimeter, find the pair that closes as the cups spin (wind), the pair whose resistance changes as the vane turns, and the pair that closes as the rain bucket tips. Label them before stripping.',
'<b>Connect the sensors.</b> Pass each cable through its gland (wind 1, rain 2), then solder one wire of each pair to its sensor node and the other to GND.',
'<b>Chain the I2C boards.</b> Cut one end off a STEMMA QT cable and wire it to the I2C header J2 (3V3, GND, SDA and SCL; SDA goes to XIAO D4 and SCL to D5). Standard colours are red 3V3, black GND, blue or white SDA, yellow SCL, but check them against the labels on the sensor board and with a meter before powering. Plug the other end into the BMP580, then run a cable out through gland 3 to the UV housing and on to the SHT41. A gland will not pass a plug, so thread the bare end through first and make a soldered, heat-shrunk splice.',
'<b>Build the UV housing</b> (see its section) and the shield (see the shield section). <b>Mount the board</b> in the printed vise (see Board mounting) and screw the vise to the box plate.',
'<b>Load the firmware</b> (see Firmware and dashboard). Check in the Serial Monitor that the SHT41, BMP580 and LTR390 all answer, and note the LTR390 address.',
'<b>Bench test.</b> Open the dashboard. Spin the cups, tip the bucket and turn the vane through all 16 positions (check /api/debug), then calibrate the vane on the /vane page (see Wind vane calibration). To calibrate the UV window, on a clear day near midday read uvi and lux with the bare sensor, then with a spare PTFE disc held over it, and set UV_WFAC and ALS_WFAC in config.h to bare \u00f7 covered.',
'<b>Wire the power.</b> Pass the 12 V cable through gland 4 into the screw terminal, + and \u2212 as marked. Check the XIAO\u2019s 5V pin reads about 4.7 V before plugging the XIAO in. USB can stay connected for programming.',
'<b>Mount outside</b> as in the assembly section. Leave a drip loop in every cable.',
'<b>Seal and check.</b> Tighten the glands, close the lid evenly and check the readings again. Look inside after the first heavy rain, and hose-test the shield.'])
s+=[Paragraph('Bring-up checklist for the electronics board',H2),
Paragraph('Do these with the sensors disconnected, before the first power-up.',P)]
s+=nl(['<b>Power off, multimeter on continuity:</b> check there is no short between 12 V and GND, 5 V and GND, or 3V3 and GND. Charging capacitors make the reading drift briefly; that is fine.',
'<b>Check the diode and TVS orientation:</b> D1\u2019s banded end faces the regulator, D2\u2019s banded end faces the XIAO 5V pin, and the TVS\u2019s banded end goes to the 12 V line after the fuse. A reversed TVS shorts the supply.',
'<b>Check the inputs:</b> each sensor pad should connect to its XIAO pin (D1, D2, D3) and not to GND or 3V3. With the board unpowered each input reads about 10 k\u03a9 to 3V3. SDA must reach D4 and SCL must reach D5, and they must not touch each other.',
'<b>First power-up:</b> use a current-limited bench supply at 12 V and about 100 mA. Measure about 5.0 V at the regulator output and about 3.3 V on the XIAO 3V3 pin. The fuse is a resettable RXEF020: if it trips, remove power and let it cool for a minute.',
'<b>Programming:</b> flash over USB-C with the 12 V disconnected, then use one power source at a time while testing.'])
s+=[PageBreak(),Paragraph('Firmware and dashboard',H),
Paragraph('The firmware is a single Arduino sketch (weather_station.ino with config.h, wx_math.h, dashboard.h and types.h, all in one folder) for the XIAO ESP32-C3. It samples every sensor, keeps a 24 hour history and serves a dashboard from the station itself, so there is no app and no cloud account. In the Arduino IDE install the <b>esp32 package by Espressif Systems</b> (Boards Manager), choose the board <b>XIAO_ESP32C3</b>, set <b>USB CDC On Boot</b> to Enabled, and install the libraries Adafruit SHT4x, Adafruit BMP5xx and Adafruit LTR390. Edit config.h and upload over USB-C. After the first upload you can update it over Wi-Fi. If the compiler reports that WebServer.h is missing, the wrong board is selected. The first compile takes a few minutes; later ones are much faster.',P),
Paragraph('What it does',H2)]
s+=bl(['<b>Wind:</b> counts anemometer closures once a second (3 ms debounce), 2.4 km/h per closure per second. It reports the current speed, a 2 minute average and the highest 3 second average over the last hour as the gust (the history chart shows the peak in each 5 minutes).',
'<b>Wind direction:</b> takes the median of 64 ADC readings, matches the voltage to the 16 vane positions (your own table once the vane is calibrated), and accepts a new direction after two reads in a row. The 2 minute direction is a speed-weighted vector average.',
'<b>Rain:</b> counts tips (0.2794 mm each, 50 ms debounce) in one minute buckets for the last hour and rate, and keeps a daily total (reset at local midnight) and a running total. Both are saved to flash every 5 minutes, so they survive a reset.',
'<b>SHT41:</b> high-precision mode every 2 seconds. At 95% humidity or higher it runs one 1 second low-heat pulse at most every 10 minutes to clear condensation, and discards that reading.',
'<b>BMP580:</b> pressure every 2 seconds, shown as sea-level pressure using the altitude in config.h, with a 3 hour trend.',
'<b>LTR390:</b> every 5 seconds it reads light (gain 3, 18 bit) and then UV (gain 18, 20 bit, 2300 counts per UV index), each divided by its window factor. This blocks for about 0.6 seconds.',
'<b>Tides:</b> every 6 hours it downloads NOAA\u2019s high and low tide predictions for Mattapoisett Harbor, MA (NOAA station 8447531) and shows the next four tides, a rising or falling indicator, an estimated height now and a 36 hour curve. These are predictions, not measurements, and they need home internet. Change TIDE_STATION in config.h for another place.',
'<b>Derived values:</b> dew point, and a feels-like temperature (heat index above 80 \u00b0F, wind chill below 50 \u00b0F with wind).',
'<b>Network:</b> joins your home Wi-Fi. If Wi-Fi is gone for 60 seconds it starts its own hotspot (WeatherStation) and turns it off when Wi-Fi returns. It also announces itself as weatherstation.local, takes its time from the internet and accepts password-protected over-the-air updates.',
'<b>Faults:</b> a missing sensor shows as missing on the dashboard footer rather than stopping the station.'])
s+=[Paragraph('Dashboard',H2),
Paragraph('Open http://weatherstation.local on a phone on your home Wi-Fi. If your phone cannot resolve .local names (some Android phones), use the IP address printed on the Serial Monitor at boot or the one your router shows. Use the browser menu to add it to your home screen. It shows temperature, feels-like and dew point, humidity, pressure and trend, wind with a direction arrow, rain, UV index and light, a tide card with a 36 hour curve for Mattapoisett Harbor, a wind direction compass (the current 2 minute direction plus a 24 hour wind rose with the percentage of time the wind came from each direction, the top five directions and the calm share), then 24 hour charts of temperature, humidity, pressure, wind and gust, rain rate (with a 1 hour rolling average line) and UV. Tap a chart to zoom through 24, 12, 6, 3 and 1 hour views, and hold a finger on it (or hover with a mouse) to read the exact values and time at that point. A button switches between \u00b0F, mph, inHg and inches, and \u00b0C, m/s, hPa and mm. It follows your phone\u2019s light or dark setting.',P),
tbl([['Address','Returns'],
['/','The dashboard page'],
['/api/current','All current readings as JSON in SI units, for other devices such as the e-ink display'],
['/api/history','The last 24 hours, one point every 5 minutes'],
['/api/debug','Raw vane voltage and resistance and pulse counts, for checking the wiring']],[110,358]),
Paragraph('Settings in config.h',H2)]
s+=bl(['Wi-Fi name and password, hotspot password, OTA password, and your time zone (the default is US Eastern).','ALTITUDE_M, so pressure is shown at sea level.','TIDE_STATION and TIDE_NAME (default Mattapoisett Harbor, MA, station 8447531).','VANE_OFFSET_DEG: a fixed north offset, used only until the vane is calibrated on the /vane page.','ANEMO_KMH_PER_HZ (2.4 from the datasheet) and RAIN_MM_PER_TIP (0.2794), if you find a consistent error against a reference.','UV_WFAC and ALS_WFAC, from the window calibration in the build steps.','TEMP_OFFSET_C and RH_OFFSET, if you compare against a reference.'])
s+=[Paragraph('Honest limits',H2)]
s+=bl(['The firmware compiles, and on the bench the dashboard reads every sensor (temperature, humidity, pressure, wind speed, rain, wind direction, UV and light) and the board also runs from the 12 V input. The pure maths (vane lookup, wind and rain tracking, dew point, feels-like) has a test on a computer that passes. The sample periods are SENSOR_PERIOD_MS and LIGHT_PERIOD_MS in config.h; the page refreshes every 1 second while testing (2 seconds is enough in service), and the wind average is a 2 minute average, so it moves slowly.',
'Tides use a secure web request without certificate checking (public read-only data), and pause the station for a second or two every 6 hours. The tide height \u201cnow\u201d is interpolated between predicted high and low tides, so it is approximate. The station does not show tides if it cannot reach the internet.',
'The 24 hour history is kept in memory and is lost on a reboot. The server/logger idea (or the indoor display) is the way to keep it long term.',
'The two closest vane positions differ by only about 28 mV, so check all 16 positions on the bench.',
'The vane circuit values (10 k\u03a9 pull-up, 30 k\u03a9 parallel) come from the original paper. If the directions are wrong, check /api/debug first.'])
s+=[PageBreak(),Paragraph('Power: 12 V input on the board',H),
Paragraph('The station runs from 12 V DC wired straight to a screw terminal on the perfboard. Six parts protect and regulate it. It works from a 12 V wall adapter, a 12 V lead-acid or LiFePO4 battery, or a solar charge controller\u2019s load output.',P),
tbl([['Order from terminal','Part','DigiKey no.','Job'],
['1','Phoenix Contact 1935161 screw terminal','277-1667-ND','12 V leads land here'],
['2','Littelfuse RXEF020 resettable fuse','RXEF020HF-ND','In the + lead; trips on a short or reversed leads'],
['3','Littelfuse P6KE36A TVS diode','P6KE36ALFCT-ND','+ to GND after the fuse; clamps surges at about 50 V (30.8 V stand-off)'],
['4','1N5819 Schottky diode \u00d7 3','1N5819-TPCT-ND','One blocks reverse polarity; one feeds the XIAO 5V pin; one spare'],
['5','10 \u00b5F 63 V capacitor and a 100 nF','Panasonic ECA-1JM100I','Input smoothing for long leads'],
['6','RECOM R-78HB5.0-0.5 regulator','945-1061-ND','9\u201372 V in, 5 V 0.5 A out, no heat sink']],[60,170,110,128]),
Paragraph('The regulator output takes the spare 47 \u00b5F 10 V and a 100 nF, then the second 1N5819 to the XIAO\u2019s 5V pin, so about 4.7 V arrives. That diode also stops USB power back-feeding the regulator, so USB can stay plugged in for programming. Average draw is about 0.5 W, roughly 1 Ah a day from a 12 V battery (an estimate, not measured). On a battery, the converter stops working below 9 V, so fit a low-voltage cutoff on the battery side and charge through a proper charge controller. Keep the supply at or below 15 V; above about 17 V the TVS conducts and the fuse trips.',P),
Paragraph('Seeing the data',H2)]
s+=bl(['<b>At home:</b> the dashboard above, on any phone or computer on your Wi-Fi.','<b>Away from home:</b> the station is LAN-only and should stay that way. Reach it through a VPN such as Tailscale on an always-on computer or the display unit, never by port-forwarding.','<b>Indoor display:</b> the e-ink display unit in the last section reads /api/current.'])
# ---- UV housing ----
s+=[PageBreak(),Paragraph('UV sensor housing',H),
Paragraph('The LTR390 UV and light sensor sits in its own small printed housing that clamps to the mast above the box, with a flat PTFE window facing up. This keeps the main box free of any light window. This is the fourth revision (v4). It was printed with supports and works well.',P),
Image('UV housing v4 render.png',width=350,height=350*1157/1481),
Paragraph('The lid is a flat PTFE plate on a ledge. A printed ring holds it down with four screws and a bead of silicone, and the 14 mm window in the ring is the only opening. The two PG7 cable glands go through the <b>floor</b> and point straight down, so water runs off the cable instead of into the housing.',P),
tbl([['Part','Details'],
['Housing body and mast clamp (printed, one piece)','76 \u00d7 28 \u00d7 26 mm housing joined to a split collar for the 20 mm mast (collar 20 mm tall). File: UV housing with mast clamp v4.stl'],
['Inside','70 \u00d7 22 mm and 13.5 mm tall under a 7 mm window deck. The board sits on four 9 mm pads about 2 mm under the deck.'],
['Cable glands','2 \u00d7 PG7 with seal and locknut, cable 3 to 6.5 mm, 26 mm either side of the centre, pointing down'],
['Gland holes','12.8 mm hole, 5.5 mm floor with a 17 mm across-flats hex pocket 3.5 mm deep, leaving a 2 mm web for the thread. A PG7 nut is about 15 mm across the flats, and a PG7 thread is 6 to 8 mm long'],
['Retaining ring (printed)','36 \u00d7 28 \u00d7 2 mm, 14 mm window. File: uv_housing_ring.stl (unchanged)'],
['PTFE plate','30 \u00d7 22 \u00d7 1 mm, cut from sheet. A different thickness changes the light reaching the sensor, so redo the UV_WFAC and ALS_WFAC calibration'],
['Hardware','4 \u00d7 M2 self-tapping screws about 6 mm for the ring (1.7 mm pilot holes); 3 mm threaded rod about 30 mm with 2 nuts for the clamp; neutral-cure silicone for the ring only']],[130,338]),
Paragraph('Dry-fit a gland and nut in the printed floor before you build the rest. If the nut does not catch, or the thread is shorter than about 6 mm, adjust the web thickness or the pocket depth.',P),
Image('UV housing v4 cable path.png',width=340,height=340*431/766),
Paragraph('The cable rises about 11 mm from the gland and runs about 13 mm across to the board plug, a bend of roughly 10 mm radius.',P),
Paragraph('Wiring',H2)]
s+=bl(['No extra hole is needed in the main box. The housing joins the I2C cable from the box\u2019s third gland. The chain is XIAO, BMP580, gland 3, UV housing, SHT41.','The LTR390 board has two STEMMA QT ports: one for the cable from the box, one for the cable that continues to the SHT41. Each cable enters through its own PG7 gland in the floor.','The plug will not fit through a gland. Thread the bare end up through the gland and nut first, plug the other end into the board, and join the bare end to the rest of the run with a soldered splice covered in adhesive-lined heat-shrink.'])
s+=[Paragraph('Assembly and mounting',H2)]
s+=bl(['Print the body upright with the window side up and the ring flat. <b>The body needs supports:</b> the cavity ceiling (the window deck) is a wide bridge with nothing under it. Use supports on the build plate only, then pull them out through the window opening and the gland holes. The gland holes and hex pockets are vertical. The ring prints flat without supports.','Drop each locknut into its hex pocket from inside the cavity and screw each gland up from the bottom. Thread the cables up through the glands, plug them into the board, then set the board on the four corner pads, sensor side up, under the middle of the 14 mm window. Tighten the cable nuts, and leave a loop of slack under the housing so water drips off.','Lay a thin bead of silicone on the ledge, set the PTFE plate on it, and screw the ring down evenly.','Clamp the housing to the mast just above the box, window facing up (about 510 to 530 mm up the mast). The housing is taller than the collar and sticks up 6 mm. Check the kit arm, about 30 mm above it, does not shade the window; move the housing lower if it does. Keep the cables clear of the shield and mast base.'])
# ---- Shield v3 ----
s+=[PageBreak(),Paragraph('Radiation shield: water-shedding design',H),
Paragraph('The SHT41 board is not waterproof, so the shield is built to keep rain off it. Its plates are 45 degree cones, so water runs off the outer edge instead of pooling. Each plate\u2019s drip lip hangs outside the plate below it by about 1.5 mm, so wind-driven rain has to travel upward to get in. Commercial shields use the same ideas: the Met One 41003 uses an enlarged top plate and steep edge profile, Barani uses an angled shape that blocks wind-driven rain, and Campbell uses a double-louvered design. A 2022 HardwareX paper on printed shields prefers ASA over PLA, which deforms in sun. This design is printed and fits; it has not been hose-tested.',P),
Image('shield_v3_render.png',width=500,height=500*5.2/11),
tbl([['Part','Qty','Print orientation (the STLs are already oriented)'],
['shield_v3_base','1','Plateau face down. A flat plateau holds the SHT41 bracket, with a cable hole and two tie holes.'],
['shield_v3_louver1 to 4','1 each','Flat ring on the bed, lip pointing up. Each has three built-in posts that set the 7 mm gap.'],
['shield_v3_roof','1','Flat cap on the bed.'],
['shield_v3_mast_clamp','1','As is. A tab under the base, three gussets and a 36 mm collar (30 mm tall) for the mast.']],[150,50,268]),
Paragraph('The shield is 81 mm wide and 55 mm tall. All parts fit an A1 mini bed; the largest is the 101 mm long clamp.',P),
Paragraph('Hardware',H2)]
s+=bl(['3 \u00d7 M3 threaded rod about 60 mm, on a 22 mm radius, with 6 nuts.','4 \u00d7 #4-40 \u00d7 1/2 in screws with #4-40 nuts, holding the clamp tab to the underside of the base. The screws go down through the base from the plateau ring, and the nuts sit in hex pockets in the tab.','2 \u00d7 M4 \u00d7 25 mm bolts with nuts, closing the collar.','2 \u00d7 M2.5 screws and nuts, holding the SHT41 bracket from below.'])
s+=[Paragraph('Assembly',H2)]
s+=nl(['Screw the mast clamp tab to the underside of the base with the four #4-40 screws. Do this first: the screw heads sit under louver 1.','Fit the SHT41 bracket and sensor to the plateau (cable down through the 5 mm hole, tied at the two small holes).','Thread the rods through the base, then slide on louver 1 to 4 and the roof in order. Each plate rests on the one below through its own posts.','Nut the rod ends snug.','Slide the collar onto the mast with the shield level, then tighten the two M4 bolts.'])
s+=[Paragraph('Test and caveats',H2)]
s+=bl(['Spray it with a hose from the side and from above for a minute while powered, then check the board for droplets. For extra safety, conformal-coat the board (not the sensor opening) or use the SHT45 variant with a PTFE cover.','The shield hangs from one clamp. If it sags or wobbles, add a hose clamp around the mast just under the collar as a stop.','Four louvers and the roof shield less than a very deep stack, so the sensor may read slightly warm in strong sun with light wind. Compare it with a thermometer in the shade.','The SHT41 bracket hole positions assume a 20.3 mm hole spacing on the board.'])
# ---- parts on mast ----
s+=[PageBreak(),Paragraph('Other printed parts',H),
tbl([['Part','What it does','Notes'],
['Box-to-mast clamp (print 1)','One split collar, 38.1 mm (1.5 in) tall, with a flat plate that the box screws to.','Four M3 holes, 40 mm across and 20 mm along, with nut pockets on the mast side. Closes with 3 mm threaded rod and two nuts. Print upright with a brim. The four screw holes go through the box wall, so seal them.'],
['SHT41 bracket (print 1)','Holds the SHT41 upright on the shield base, away from light reflected off the ground.','22.8 mm tall and clears the shield\u2019s 18 mm bore. Two M2.5 flange screws go up through the base, with nuts in the bracket. The board is not yet checked against the real part.']],[110,170,188]),
Paragraph('Full assembly on the mast, with wiring',H),
Paragraph('The drawing shows how everything sits on the 20 mm by 580 mm mast: box on one side, shield on the other. Heights above the base of the mast are my layout: arm at about 560 mm, UV housing 510 to 530, box 380 to 500, shield 327 to 385, rain gauge 140 to 250. The kit wind sensors and rain gauge are drawn roughly. Treat it as a layout guide, not a to-scale model.',P),
Image('assembly_render.png',width=468,height=290),
Spacer(1,6),
tbl([['Run','Route','Gland'],
['Wind cable','Down the mast from the arm, clipped to the mast, then up into the gland with a drip loop. About 550 mm.','1'],
['Rain cable','Up the mast from the rain gauge, clipped, then up into the gland with a drip loop. About 430 mm.','2'],
['I2C to UV housing','Out of the box gland, up the box side to the housing\u2019s gland. About 250 mm.','3'],
['I2C to SHT41','Out of the housing\u2019s second gland, down the mast, under the shield clamp and up through the base hole to the sensor. About 335 mm, so a 400 mm lead only just reaches with slack. Measure before you cut.','housing gland'],
['12 V supply','From the supply up to the box.','4']],[90,300,78]),
Paragraph('Clip the cables to the mast about every 150 mm, and make every cable go down past its gland and loop up into it so water drips off.',P)]
# ---- board vise ----
s+=[PageBreak(),Paragraph('Board mounting: perfboard vise',H),
Paragraph('The perfboard is held by a printed vise that grips only its two short ends. Nothing is covered on the board face or on the long sides, so components near the edges are not shadowed and wires can leave from either side. The vise screws to the box mounting plate with four #10 screws. It was printed with supports and works well.',P),
Image('Perfboard vise render.png',width=300,height=300*1157/620),
tbl([['Part','Details'],
['Base (print 1)','Fixed jaw (1/4 in slot), a floor with a lightening window, guide rails for the sliding jaw, a bolt block with two bolt holes and four ears for #10 screws. 110 \u00d7 88 mm. File: Perfboard_vise_base_v4_two_bolts.stl'],
['Sliding jaw (print 1)','Moves along the rails. Its slot is 1/4 in (6.35 mm) tall so solder on the board edge clears it. File: Perfboard_vise_slider_wide_slot.stl'],
['Bolts','2 \u00d7 M4 \u00d7 30 mm (1-1/4 in) bolts through the rear block, 26 mm apart, each with an M4 nut in its slot and a second M4 nut as a jam nut. Tighten them evenly'],
['Ears','4 holes, 5.5 mm with a 10.5 mm counterbore, for #10 screws. About 44 mm apart along the board and 72 mm across']],[110,358])]
s+=bl(['<b>Fitting the board:</b> back the bolt out and retract the sliding jaw. Tilt one short end under the fixed jaw\u2019s lip, lower the other end, push the sliding jaw in and tighten both bolts a little at a time, alternating, so the jaw stays square. Tighten the jam nuts against the block.','<b>Edge clearance:</b> both jaws overlap the board edge by 2.5 mm, so nothing should sit within 3 mm of either short edge. The board is 70 \u00d7 50 mm; the vise takes up to about 4 mm of variation in length. The width must be 50 mm or less. Measure your board first.','<b>Both jaws have the wide slot:</b> each slot is 1/4 in (6.35 mm) tall, with its floor 2 mm below the board underside. The board rests level on the slot floors at both ends. Solder on the underside of an edge sits between the board and the slot floor, so the board rides up by the height of that solder, up to about 2 mm.','<b>Print:</b> PETG, flat, 0.2 mm layers, 4 walls, about 25% infill. <b>Use supports</b> for the base (under the jaw lips and the rail lips) and for the sliding jaw (under its lip), then clean out the 6.35 mm slots with a blade. The bolt holes are teardrop-shaped so they print without sag.'])
# ---- build progress ----
s+=[PageBreak(),Paragraph('Build progress, Dec 22, 2026',H),
Paragraph('Photos from the bench. The mast hardware, the shield and its clamp are printed and the board is built. The notes under each photo are only what the photo shows. <b>Test results so far:</b> all sensors work and read on the dashboard: temperature, humidity, pressure, wind speed, rain, wind direction, and UV and light. The board also runs from the 12 V input. The UV housing v4 and the perfboard vise are printed and fit well.',P),
Paragraph('<b>Conformal coating.</b> The SHT41 board and the UV (LTR390) board are coated with silicone conformal coating. The sensor chips themselves are left uncoated so their sensing openings stay clear.',P),
Paragraph('<b>Live check, 24 December 2026, 12:06 pm.</b> Readings taken from the running station (http://weatherstation.local) with the vane calibrated and all sensors connected. The wind was gusty from the south and it was raining.',P),
Image('live_dashboard.jpg',width=420,height=420*915/1201),
tbl([['Reading','Value','Source'],
['Temperature / humidity','13.2 \u00b0C (55.8 \u00b0F), 95 %','SHT41 in the shield'],
['Dew point','12.4 \u00b0C (54 \u00b0F)','calculated'],
['Pressure','1014.1 mb (sea level)','BMP580'],
['Box temperature','14.6 \u00b0C','BMP580'],
['Wind now / 2 min average / gust','5.3 / 6.2 / 10.9 m/s','anemometer'],
['Wind direction','S, 184\u00b0 (2 min average)','vane'],
['Rain today / last hour','6.98 mm (0.27 in) / 2.79 mm','rain gauge'],
['Light / UV index','111 lux / 0.0 (overcast)','LTR390'],
['Wi-Fi signal','-54 dBm','XIAO ESP32-C3'],
['Sensor status','SHT41, BMP580, LTR390 all reporting','/api/current']],[150,170,138]),
Spacer(1,6),
Image('photos/mast.jpg',width=250,height=250*2016/1512),
Paragraph('<b>Mast assembled on the bench.</b> The anemometer and vane are on top, the rain gauge is on its arm, and the box with its white mounting plate is clamped to the mast. The cables are loose and need tying down. The shield is not mounted yet.',P),
Image('photos/shield.jpg',width=250,height=250*2016/1512),
Paragraph('<b>Printed shield with its mast clamp.</b> The four louvers and the clamp arm printed cleanly in white PETG.',P),
PageBreak(),
Paragraph('Electronics board',H2),
Image('photos/board_early_c.jpg',width=400,height=400*772/1000),
Paragraph('<b>Power section first.</b> The XIAO, terminal block, regulator, capacitors and diodes were fitted first.',P),
Image('photos/board_front_c.jpg',width=300,height=300*1000/807),
Paragraph('<b>Finished board, front.</b> The three input stages (resistors, diodes and capacitors) are at the top left, with a black socket at the top right. The terminal block, fuse area, diodes, regulator and XIAO are at the bottom.',P),
Image('photos/board_back_c.jpg',width=300,height=300*1000/759),
Paragraph('<b>Finished board, back.</b> Point-to-point wiring with jumper wires. The solder joints are dense, so before powering it check with a multimeter for bridges between neighbouring pads (see the bring-up checklist).',P)]
# ---- reuse board manual and display sections from the addendum source ----
src=open('addendum.py').read()
ib=src.index("s+=[PageBreak(),Paragraph('Electronics board wiring manual'"); inx=src.index("s+=[PageBreak(),Paragraph('Next steps"); ie=src.index("SimpleDocTemplate('addendum.pdf'")
board=src[ib:inx].replace("since the paper gives the circuit but not a hole-by-hole layout","since the circuit is given but not a hole-by-hole layout").replace("The paper does not state the clamp orientations, so these are the standard ones; check them against the paper\\u2019s wiring figure.","The clamp orientations are the standard ones, not taken from a drawing; check them before soldering.").replace("The BMP580 is the first board on the chain, because the LTR390 has moved to the housing.","The BMP580 is the first board on the chain; the LTR390 is in the UV housing.")
nxt=src[inx:ie].replace("None of this is built yet, and the software for it is not written.","None of this is built yet, and the software for it is not written. The station\\u2019s /api/current JSON gives it everything it needs.").replace("The existing server/logger.py in the build package is the natural place to start. I have not seen it, so I do not know the station\\u2019s field names yet.","The station\\u2019s /api/current and /api/history are the data source. The field names are t_c, rh, p_hpa, wind_avg_ms, gust_ms, wind_dir_avg, rain_day_mm, uvi and lux.").replace("Send me server/logger.py or one sample of the station\\u2019s JSON output, and I can write the logger, display and setup scripts.","Ask me to write the logger, display and setup scripts; they read /api/current.")
ns=dict(globals()); exec(board,ns); s=ns['s']
s+=[PageBreak(),Paragraph('Board layout, front and back',H),
Paragraph('The suggested layout on the 70 \u00d7 50 mm perfboard, drawn from the component side (left) and the solder side (right, mirrored as if the board were turned over like a page). Lines show which holes connect; route them with wire on the solder side. The white band and red K mark the cathode (banded end) of each diode. Your built board may place parts differently, so use this as a guide for which holes connect and follow the net colours: red 3V3, black GND, orange 12 V, purple 5 V, green sensor signal, brown vane resistor chain.',P),
Image('Electronics board both sides.png',width=468,height=468*740/1865),
Paragraph('<b>J2, the I2C header.</b> The 4-pin header next to the XIAO: from the top, 3V3, GND, SDA and SCL. SDA goes to XIAO D4 and SCL to D5. The sensor cable plugs in here. On the XIAO, with the USB-C connector pointing right, the top row from the USB end is D0, D1, D2, D3, D4, D5, D6 and the bottom row is 5V, GND, 3V3, D10, D9, D8, D7. The pin names are printed on the underside of the module.',P),
Paragraph('<b>Diode bands:</b> CLU1 to CLU3 (band to 3V3), CLD1 to CLD3 (band toward the signal pin), TVS (band to the 12 V line), D1 (band toward the regulator), D2 (band toward the XIAO 5V pin). The BAT85 orientation is inferred; check it against the datasheet.',P)]
s+=[PageBreak(),Paragraph('Input board schematic',H),
Paragraph('The three sensor inputs are identical, apart from the extra 30 k\u03a9 resistor on the vane input. Each input has a 10 k\u03a9 pull-up to 3V3, a 1 k\u03a9 series resistor, a 100 nF filter capacitor to ground and two BAT85 clamp diodes (one to 3V3, one to ground). The reed switches pull the node to ground when closed, and the vane\u2019s resistance (in parallel with the 30 k\u03a9) sets its voltage. The BAT85 orientation is inferred, not taken from a drawing.',P),
PageBreak(),Image('schematic_wired_rot.png',width=450,height=450*2150/1519),
PageBreak(),Paragraph('Input board schematic: power',H),
Paragraph('The 12 V enters at J1, passes the fuse, and a TVS to ground clamps spikes. D1 blocks reversed polarity, C7 and C8 smooth the input, and U1 makes 5 V. D2 feeds the XIAO\u2019s 5V pin (so USB can stay connected), and C9 and C10 smooth U1\u2019s output. C11 and C12 decouple the XIAO\u2019s 3V3 output. I2C (D4 and D5) and 3V3 and ground leave the board on one STEMMA QT cable.',P)]

s+=[PageBreak(),Paragraph('Wind vane calibration',H),
Paragraph('The vane has 16 positions, each giving its own voltage, but resistor tolerances and the ADC mean the real voltages differ a little from the datasheet. The firmware therefore has a calibration page. It is saved in the board\u2019s flash and survives firmware updates and Wi-Fi changes.',P)]
s+=nl(['Open http://weatherstation.local/vane. Sign in as admin with your OTA password (default change-me-ota). The live pin voltage in mV shows at the top.',
'With a compass app, point the vane at north and wait a second for the number to settle.',
'Tap N. The button then shows the recorded mV.',
'Repeat for the other 15 directions. When all 16 are recorded the page says calibration is active and the dashboard uses your values. A fixed north offset is no longer needed.',
'If two directions show nearly the same mV, the ADC cannot separate them. The ADS1115 option on the PCB page fixes that.'])
s+=[Paragraph('The firmware reads the vane as the median of 64 readings, matches it in millivolts, and accepts a new direction only after two reads in a row. Direction 0 is where the vane points, which is the direction the wind comes from. Tested on this station: the wind direction follows the vane after calibration.',P)]
s+=[PageBreak(),Paragraph('Rev 1 PCB (for future builds)',H),
Paragraph('The perfboard above is the first build. For future builds there is a two-layer PCB, 70 \u00d7 55 mm (5 mm taller than the perfboard, for the cable port). It carries the same circuit. The files are in the repository under hardware/pcb (Gerber zip, BOM, netlist, README with the PCBWay order settings).',P),
Image('preview_top.png',width=468,height=468*55/70),
Paragraph('<b>Differences from the perfboard.</b> The vane, wind and rain wires land on screw terminals TB1, TB2 and TB3 (SIG and GND marked) instead of solder pads. J1 is the 12 V terminal. J2 and J3 are two side-entry JST SH 4-pin (Qwiic / STEMMA QT) ports on the top edge, so the sensors\u2019 own cables plug straight in from the edge. For better wind vane accuracy an optional ADS1115 breakout can plug into one port, with a wire from its A0 to the ADS A0 pad. The cable pin order is GND, 3V3, SDA, SCL. The capacitor values and the diode part numbers are printed on the silkscreen. D3, a 5.6 V zener across the 5 V rail, protects the XIAO if the converter ever fails (the fuse then opens). On the perfboard, add a 1N4734A across the converter output and ground, band toward 5 V. The XIAO plugs into two 1x7 female headers with its USB-C end at the bottom edge. D2 sits 7.62 mm apart so it lies flat. Three #4-40 holes (3.3 mm) mount the board.',P),
Paragraph('<b>Optional ADS1115.</b> The ESP32-C3 ADC separates only about 12 of the vane\u2019s 16 positions. An ADS1115 breakout on the Qwiic port, with its A0 wired to the ADS A0 pad, gives a much cleaner reading. The firmware finds it at address 0x48 on start-up and uses it automatically (/api/debug shows vane_ads 1). Without it nothing changes. Repeat the vane calibration after adding it. Not yet tested on hardware.',P),
Paragraph('<b>Building it.</b> Solder the low parts first: resistors, diodes (cathode bar matches the silkscreen and the square pad), capacitors, then the fuse, regulator, headers and terminals last. Electrolytic capacitors (C8, C10, C11) have the + marked on the silkscreen and a square pad. Before powering it, check 12 V to GND for a short, then check the 5 V pin reads about 4.7 V before plugging the XIAO in. The bring-up checklist earlier in this manual applies unchanged.',P),
Paragraph('<b>Not yet built.</b> The PCB has been checked in software only. The JST footprint was drawn from the usual SH land pattern, so compare it with the JST drawing, and check the cable pin order with a meter before connecting a sensor. Inspect the board in the PCBWay Gerber viewer before ordering, and expect to find small fit issues on the first run (terminal hole size, capacitor spacing).',P)]
s+=[PageBreak(),Paragraph('Cost',H),
tbl([['Build','Parts (USD)','Shipping + tariff','Total before tax'],
['Rev 1 electronics (21 DigiKey lines plus 2 extra glands and nuts)','150.80','about 9','about 160'],
['Without the BMP580','142.85','about 9','about 152'],
['Optional display unit (see last pages)','about 120 to 125','','']],[240,80,80,68]),
Paragraph('Shipping assumes USPS Ground Advantage at $4.99 and about $4 tariff. Eleven of the original 21 line prices were confirmed in a live DigiKey cart; the rest (SHT41, BMP580, Hammond box, STEMMA QT cables, 12 V input parts) are estimates. Rods, nuts, screws, PTFE and filament are bought separately and not included.',P),
Paragraph('Risks and open items',H),
Paragraph('The parts were not all priced on DigiKey\u2019s own pages, and the outdoor assembly is untested. Check these in order:',P)]
s+=nl(['Confirm part number and price for the Hammond 1554C2GYCL (HM1518-ND) and the BMP580 (1528-6411-ND, a new part, so check stock).',
'Compare temperature, humidity and pressure against a reference. Check the wind speed against a handheld anemometer; the 2.4 km/h per Hz factor is the datasheet value, so treat it as nominal.',
'Check Wi-Fi range from the mast (the antenna on the XIAO must be fitted and kept clear of metal).',
'Test-fit the shield parts and the SHT41 bracket, then hose-test the shield.',
'Calibrate the UV and light window factors on a clear day.'])

ns['s']=s; exec(nxt,ns); s=ns['s']
class NumCanvasPage:
    pass
def footer(c,d):
    c.setFont('Helvetica',8.5); c.setFillGray(0.4); c.drawRightString(letter[0]-72,28,'Rev 1 build manual \u00b7 %d'%d.page)
SimpleDocTemplate('manual.pdf',pagesize=letter,leftMargin=72,rightMargin=72,topMargin=60,bottomMargin=50,title='Weather station build 12/19/26',author='Aidan Thayer').build(s,onFirstPage=footer,onLaterPages=footer)
