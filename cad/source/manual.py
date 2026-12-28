from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
Tt = ParagraphStyle('tt', fontName='Times-Roman', fontSize=24, leading=29, spaceAfter=4)
H = ParagraphStyle('h', fontName='Times-Roman', fontSize=16.5, leading=21, spaceBefore=10, spaceAfter=6, keepWithNext=1)
H2 = ParagraphStyle('h2', fontName='Times-Roman', fontSize=13, leading=17, spaceBefore=8, spaceAfter=4, keepWithNext=1)
P = ParagraphStyle('p', fontName='Helvetica', fontSize=10.5, leading=14, spaceAfter=5)
Bu = ParagraphStyle('b', parent=P, leftIndent=14, bulletIndent=2, spaceAfter=2)
Nu = ParagraphStyle('n', parent=P, leftIndent=18, bulletIndent=0, spaceAfter=3)
T = ParagraphStyle('t', fontName='Helvetica', fontSize=9.5, leading=12.5)
Cap = ParagraphStyle('cap', parent=P, fontSize=9, leading=11.5, textColor=colors.HexColor('#444444'))
def bl(items): return [Paragraph(i, Bu, bulletText='\u2022') for i in items]
def nl(items): return [Paragraph(i, Nu, bulletText='%d.' % (k + 1)) for k, i in enumerate(items)]
def tbl(rows, w):
    t = Table([[Paragraph(c, T) for c in r] for r in rows], colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eeeeee')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    return t
def photo(path, w, ratio): return Image(path, width=w, height=w * ratio)

s = [Paragraph('Rev 1 weather station: build manual', Tt),
     Paragraph('Updated Dec 28, 2026 \u00b7 Aidan Thayer', P), Spacer(1, 6),
     Paragraph('Summary', H),
     Paragraph('Rev 1 measures wind speed and direction, rain, temperature, humidity, pressure, light and UV, and serves them on a dashboard that any phone on your home Wi-Fi can open. It is the first design that has been built, and every sensor has been read on the dashboard. It runs from 12 V (for example a battery) and mounts on one 20 mm \u00d7 580 mm mast. A Seeed XIAO ESP32-C3 reads a SparkFun SEN-15901 wind and rain kit, an SHT41 in a printed radiation shield, a BMP580 inside the box and an LTR390 in its own sealed, PTFE-windowed housing. An input board fuses, clamps and regulates the 12 V and filters every sensor line. It is built on perfboard, and a PCB is included for future builds.', P),
     Paragraph('Contents', H2)]
s += bl(['<b>1. Design and parts:</b> what is used and why, parts list, cost',
         '<b>2. Build:</b> step by step, with the bring-up checklist',
         '<b>3. Electronics board:</b> power, perfboard wiring, layout, schematic, PCB',
         '<b>4. Mechanical parts:</b> radiation shield, UV housing, mast layout, board vise',
         '<b>5. Firmware, dashboard and calibration</b>',
         '<b>6. Status and open items:</b> test results, photos',
         '<b>7. Next: indoor display unit</b>'])

# ---------------------------------------------------------------- 1 design and parts
s += [Paragraph('1. Design and parts', H),
      tbl([['Area', 'Choice', 'Why'],
           ['Enclosure', 'Hammond 1554C2GYCL, IP68, gasketed lid, four PG7 glands in the bottom wall', 'Factory seal. No window in the box.'],
           ['UV and light', 'LTR390 in a separate printed housing on the mast, flat PTFE window facing up', 'PTFE passes UV, and the sensor cannot leak into the electronics box.'],
           ['Temperature and humidity', 'SHT41 in a printed shield of four 45\u00b0 cone louvers and a roof', 'Cones shed water outward, and overlapping lips make wind-driven rain travel uphill. Its heater clears condensation.'],
           ['Pressure', 'BMP580 inside the box', 'Reads correctly in a sealed box.'],
           ['Wind vane', 'XIAO ADC, 10 k\u03a9 pull-up, 30 k\u03a9 parallel resistor, calibrated lookup', 'One less board. An optional ADS1115 gives cleaner separation.'],
           ['Wiring', 'STEMMA QT I2C chain; cables enter through glands that point down', 'Few solder joints, and water drips away from every entry.'],
           ['Mounting', '20 mm mast with printed split clamps for the shield, UV housing and box; printed vise holds the board by its short ends', 'The kit mast and sensors are used as supplied.']], [92, 200, 176]),
      Spacer(1, 4),
      Paragraph('Vane, wind and rain connect to XIAO D1 (GPIO3, ADC), D2 (GPIO4) and D3 (GPIO5) with 10 k\u03a9 pull-ups and BAT85 clamp diodes. I2C is on D4 (SDA) and D5 (SCL), and each Adafruit board has its own pull-ups.', P),
      Paragraph('Parts list', H2),
      Paragraph('Prices marked * are estimates. Check every line, price and stock level before buying (the BMP580 is a new part).', P),
      tbl([['Part', 'DigiKey no.', 'Qty', 'Line (USD)', 'Used for'],
           ['SparkFun Weather Meter Kit SEN-15901', '1568-15901-ND', '1', '79.95', 'Anemometer, vane, rain gauge, mast, arm'],
           ['Seeed XIAO ESP32-C3', '1597-113991054-ND', '1', '5.25', 'Microcontroller and Wi-Fi'],
           ['Adafruit SHT41', '1528-5776-ND', '1', '5.95*', 'Temperature and humidity'],
           ['Adafruit BMP580', '1528-6411-ND', '1', '7.95*', 'Pressure'],
           ['Adafruit LTR390', '1528-4831-ND', '1', '4.95', 'Light and UV'],
           ['Hammond 1554C2GYCL', 'HM1518-ND', '1', '21.58*', 'IP68 enclosure'],
           ['Adafruit STEMMA QT cable, 400 mm', '1528-5385-ND', '3', '4.50*', 'I2C chain'],
           ['Phoenix PG7 gland, 3\u20136.5 mm, and locknut', '1424495-ND, RPC3640-ND', '6 + 6', '6.24', '4 on the box, 2 on the UV housing'],
           ['70 \u00d7 50 mm perfboard', '1528-4786-ND', '1', '2.95', 'Input board'],
           ['10 k\u03a9 1%, 1 k\u03a9, 100 nF', '13-MFR25SFBE52-10K-ND, 1.0KQBK-ND, 445-174245-1-ND', '10 each', '2.54', 'Pull-ups, series resistors, filters'],
           ['47 \u00b5F 10 V capacitor', 'P14478-ND', '2', '0.74', 'Bulk on 3V3 and 5 V'],
           ['BAT85 Schottky diode', 'BAT85S-TAPCT-ND', '6', '1.83', 'Input clamps'],
           ['12 V input: Phoenix 1935161 terminal; RXEF020 fuse; P6KE36A TVS; 3 \u00d7 1N5819; 10 \u00b5F 63 V cap; 1N4734A zener; RECOM R-78HB5.0-0.5', '277-1667-ND, RXEF020HF-ND, P6KE36ALFCT-ND, 1N5819-TPCT-ND, P19534CT-ND, 1N4734AFS-ND, 945-1061-ND', '1 set', 'about 25', 'Protects and regulates the 12 V input (section 3.1)']], [150, 135, 36, 46, 101]),
      Paragraph('<b>Cost:</b> about $170 for the electronics plus about $9 shipping and tariff (about $8 less without the BMP580). Rods, nuts, screws, PTFE and filament are extra. The optional touch display (section 7) is about $60 to $90 more.', P),
      Paragraph('Bought separately', H2)]
s += bl(['<b>Shield:</b> 3 \u00d7 M3 rod about 60 mm with 6 nuts; 4 \u00d7 #4-40 \u00d7 1/2 in screws and nuts; 2 \u00d7 M4 \u00d7 25 mm bolts and nuts; 2 \u00d7 M2.5 screws and nuts.',
         '<b>UV housing and box clamp:</b> 3 mm threaded rod about 30 mm with nuts (one length each); 4 \u00d7 M3 screws for the box plate; 4 \u00d7 M2 self-tapping screws about 6 mm; a 30 \u00d7 22 mm piece of 0.5\u20131 mm white PTFE sheet.',
         '<b>Board vise:</b> 2 \u00d7 M4 \u00d7 30 mm bolts with 4 M4 nuts, and 4 \u00d7 #10 screws to fix it to the box plate.',
         '<b>General:</b> outdoor neutral-cure silicone, adhesive-lined heat-shrink, UV-rated cable ties, two-core outdoor cable for 12 V, white PETG (ASA only on an enclosed printer), soldering iron, 12.5 mm step drill, multimeter, wire strippers.'])
s += [Paragraph('Printed parts (PETG, A1 mini bed)', H2),
      tbl([['Group', 'Files', 'Notes'],
           ['Radiation shield', 'shield_v3_base, louver1\u20134, roof, mast_clamp', '7 parts, no supports'],
           ['UV housing', 'UV housing with mast clamp v4, uv_housing_ring', 'Body needs supports; ring prints flat'],
           ['Board vise', 'Perfboard vise base v4 two bolts, Perfboard vise slider wide slot', 'Needs supports'],
           ['Box clamp', 'box_mast_clamp_rev1', 'Collar plus a flat plate the box screws to'],
           ['SHT41 bracket', 'sht41_bracket_rev1', 'Holds the SHT41 upright on the shield base']], [100, 210, 158])]

# ---------------------------------------------------------------- 2 build
s += [PageBreak(), Paragraph('2. Build', H),
      Paragraph('Build and test everything on the bench before anything goes outside. Allow about a day plus print time.', P)]
s += nl(['<b>Print the parts</b> in white PETG, 0.20 mm layers, 4 walls, 20% infill (supports where section 1 says).',
         '<b>Prepare the box.</b> Drill four 12.5 mm holes in one 65 mm end wall (it faces down) and fit the PG7 glands with the locknuts inside, hand-tight plus a quarter turn. Spray-test the empty box with plugs in the glands and check inside with a dry paper towel.',
         '<b>Build the input board</b> (section 3) and run the bring-up checklist below before connecting any sensor.',
         '<b>Identify the kit wires.</b> Cut the RJ11 plugs off. With a meter, find the pair that closes as the cups spin (wind), the pair whose resistance changes as the vane turns, and the pair that closes as the bucket tips (rain). Label them.',
         '<b>Connect the sensors.</b> Pass each cable through its gland (wind 1, rain 2) and solder one wire of each pair to its node pad and the other to GND.',
         '<b>Chain the I2C boards.</b> Cut one end off a STEMMA QT cable and solder it to J2 (3V3, GND, SDA to D4, SCL to D5; standard colours are red, black, blue or white, yellow, but check with a meter). Plug the other end into the BMP580, then run a cable out of gland 3 to the UV housing and on to the SHT41. A gland will not pass a plug, so thread the bare end through first and make a soldered, heat-shrunk splice.',
         '<b>Build the UV housing and shield</b> (section 4). <b>Mount the board</b> in the vise and screw the vise to the box plate.',
         '<b>Load the firmware</b> (section 5). Confirm in the Serial Monitor that the SHT41, BMP580 and LTR390 answer.',
         '<b>Bench test.</b> Open the dashboard, spin the cups, tip the bucket, turn the vane through all 16 positions (/api/debug) and calibrate it (section 5.4). To calibrate the UV window, on a clear day near midday read uvi and lux bare and then with a spare PTFE disc over the sensor, and set UV_WFAC and ALS_WFAC in config.h to bare \u00f7 covered.',
         '<b>Wire the power.</b> Pass the 12 V cable through gland 4 to the terminal, + and \u2212 as marked. Check the XIAO 5V pin reads about 4.7 V before plugging the XIAO in.',
         '<b>Mount outside</b> (section 4.3), with a drip loop in every cable. Tighten the glands, close the lid evenly, recheck the readings, and look inside after the first heavy rain.'])
s += [Paragraph('Bring-up checklist (sensors disconnected)', H2)]
s += nl(['<b>Continuity, power off:</b> no short between 12 V, 5 V or 3V3 and GND (capacitors make the reading drift briefly; that is fine).',
         '<b>Orientation:</b> D1 band toward the regulator, D2 band toward the XIAO 5V pin, TVS band toward the 12 V line after the fuse (a reversed TVS shorts the supply), electrolytics by their + marks.',
         '<b>Inputs:</b> each sensor pad reaches its XIAO pin (D1, D2, D3) and not GND or 3V3; unpowered, each node reads about 10 k\u03a9 to 3V3 and the vane node about 30 k\u03a9 to GND. SDA reaches D4, SCL reaches D5, and they do not touch.',
         '<b>First power-up:</b> bench supply at 12 V limited to about 100 mA. Expect about 5.0 V at the regulator output and 3.3 V at the XIAO 3V3 pin. The RXEF020 fuse is resettable: if it trips, remove power and wait a minute.',
         '<b>Programming:</b> flash over USB-C, then use one power source at a time while testing. USB can stay connected with 12 V because D2 blocks back-feed, but avoid it if D2 is not fitted.',
         'After the XIAO is fitted, run an I2C scan and confirm the BMP580, LTR390 and SHT41.'])

# ---------------------------------------------------------------- 3 electronics
s += [PageBreak(), Paragraph('3. Electronics board', H),
      Paragraph('3.1 Power: 12 V input', H2),
      Paragraph('12 V DC goes to a screw terminal. It works from a wall adapter, a 12 V lead-acid or LiFePO4 battery, or a solar controller\u2019s load output.', P),
      tbl([['#', 'Part', 'Job'],
           ['1', 'Phoenix 1935161 terminal', '12 V leads land here'],
           ['2', 'RXEF020 resettable fuse', 'In the + lead; trips on a short'],
           ['3', 'P6KE36A TVS', '+ to GND after the fuse; clamps surges at about 50 V (30.8 V stand-off)'],
           ['4', '1N5819 diodes', 'D1 blocks reverse polarity; D2 feeds the XIAO 5V pin and blocks USB back-feed'],
           ['5', '10 \u00b5F 63 V and 100 nF', 'Input smoothing'],
           ['6', 'RECOM R-78HB5.0-0.5', '9\u201372 V in, 5 V 0.5 A out, no heat sink'],
           ['7', '1N4734A zener (D3)', '5.6 V across the 5 V rail; clamps it and opens the fuse if the converter fails']], [24, 150, 294]),
      Paragraph('The regulator output takes a 47 \u00b5F 10 V and a 100 nF, then D2 to the XIAO, so about 4.7 V arrives. Average draw is about 0.5 W, roughly 1 Ah a day from 12 V (an estimate). On a battery the converter drops out below 9 V, so fit a low-voltage cutoff and charge through a proper charge controller. Keep the supply below about 15 V; above about 17 V the TVS conducts and the fuse trips. A 600 W P6KE is enough for a battery and charge controller, but a vehicle alternator load dump may need a 1.5KE36A. The perfboard as built uses the older R-78E5.0 and P6KE18A (7\u201328 V in); the new parts are drop-in.', P),
      Paragraph('Never port-forward the station to the internet. Away from home, use the touch display\u2019s ThingSpeak upload (section 7).', P),
      Paragraph('3.2 Perfboard build', H2),
      Paragraph('The 70 \u00d7 50 mm perfboard carries the XIAO, three sensor inputs and the 12 V supply. The layout below is a suggestion; check it against your parts.', P),
      Image('board_render_c.png', width=360, height=360 * 1584 / 1438),
      tbl([['Ref', 'Part', 'Job'],
           ['U2', 'XIAO ESP32-C3', 'Socket or solder flat; USB end at the board edge'],
           ['R1\u2013R3', '10 k\u03a9', 'Pull-ups to 3V3 (vane, wind, rain)'],
           ['R4\u2013R6', '1 k\u03a9', 'Series resistor from each node to its XIAO pin'],
           ['C1\u2013C3', '100 nF', 'Filter from each XIAO pin to GND'],
           ['CLU1\u20133', 'BAT85', 'Pin to 3V3 clamp, band toward 3V3'],
           ['CLD1\u20133', 'BAT85', 'GND to pin clamp, band toward the pin'],
           ['R7\u2013R9', '10 k\u03a9', 'Three in series: 30 k\u03a9 from the vane node to GND'],
           ['C11, C12', '47 \u00b5F, 100 nF', 'Across 3V3 and GND'],
           ['J1, F1, TVS, D1, D2, D3, C7\u2013C10, U1', 'See 3.1', '12 V input and regulator']], [90, 100, 278]),
      Paragraph('<b>Build order:</b> check the board fits the box; solder the 12 V section (J1, F1, TVS, D1, C7, C8, U1, C9, C10, D2, D3) with the XIAO off and confirm 5V reads about 4.7 V; fit the XIAO or its socket; build the three inputs (R1\u2013R6, C1\u2013C3, clamps); add the R7\u2013R9 chain, C11 and C12; solder the sensor pads and I2C lead; run the checklist before the XIAO goes in.', P),
      tbl([['Net', 'Joins'],
           ['Vane / wind / rain node', 'Pull-up R1 / R2 / R3 (lower end), series R4 / R5 / R6 (upper end), sensor pad. The vane node also goes to the top of R7.'],
           ['XIAO pin D1 / D2 / D3', 'Series resistor (lower end), C1 / C2 / C3, CLU anode, CLD cathode, the XIAO pin'],
           ['I2C', 'D4 is SDA, D5 is SCL'],
           ['3V3', 'XIAO 3V3, upper ends of R1\u2013R3, CLU cathodes, C11, C12'],
           ['GND', 'XIAO GND, J1 \u2212, TVS, C7\u2013C10, U1 GND, D3, C1\u2013C3, CLD anodes, GND pads, bottom of R9, C11, C12'],
           ['12 V / 5 V', 'J1 + to F1, then TVS and D1 anode; D1 cathode to C7, C8, U1 VIN. U1 VOUT to C9, C10, D3 and D2 anode; D2 cathode to the XIAO 5V pin']], [130, 338]),
      Paragraph('3.3 Board layout', H2),
      Paragraph('Component side (left) and solder side (right, mirrored). Lines show which holes connect; route them with wire on the solder side. Net colours: red 3V3, black GND, orange 12 V, purple 5 V, green signal, brown vane chain. The white band and red K mark each diode cathode. Your board may place parts differently.', P),
      Image('Electronics board both sides.png', width=468, height=468 * 740 / 1865),
      Paragraph('<b>J2</b> is the I2C header: from the top 3V3, GND, SDA, SCL. On the XIAO with USB-C pointing right, the top row from the USB end is D0\u2013D6 and the bottom row is 5V, GND, 3V3, D10, D9, D8, D7.', P),
      PageBreak(), Paragraph('3.4 Schematic', H2),
      Paragraph('Each input has a 10 k\u03a9 pull-up to 3V3, a 1 k\u03a9 series resistor, a 100 nF filter and two BAT85 clamps. Reed switches pull the node to ground when closed; the vane\u2019s resistance in parallel with the 30 k\u03a9 sets its voltage. The BAT85 orientation is standard, not from a drawing. KiCad source: hardware/kicad in the repository.', P),
      Image('schematic_wired_rot.png', width=405, height=405 * 2150 / 1519),
      PageBreak(), Paragraph('3.5 Rev 1 PCB (for future builds)', H2),
      Paragraph('A two-layer 70 \u00d7 55 mm PCB carries the same circuit (files in hardware/pcb: Gerbers, BOM, netlist, PCBWay settings). Sensor wires land on screw terminals TB1\u2013TB3 and J1 is the 12 V terminal. J2 and J3 are side-entry JST SH 4-pin Qwiic ports on the top edge (cable order GND, 3V3, SDA, SCL). The XIAO plugs into two 1\u00d77 female headers, USB-C at the bottom edge, and three #4-40 holes mount the board. Capacitor values and diode numbers are on the silkscreen.', P),
      Image('preview_top.png', width=400, height=400 * 55 / 70),
      Paragraph('<b>Optional ADS1115.</b> The ESP32-C3 ADC separates only about 12 of the 16 vane positions. An ADS1115 breakout on a Qwiic port with its A0 wired to the ADS A0 pad fixes that; the firmware finds it at 0x48 and uses it automatically (/api/debug shows vane_ads 1). Repeat the vane calibration after adding it. Not yet tested.', P),
      Paragraph('<b>Ordered, not yet built.</b> The PCBs and parts were ordered on Dec 28, 2026. The PCB is checked in software only. Compare the JST footprint with the JST drawing, check the R-78HB pinout against its datasheet, verify the cable pin order with a meter, and inspect the Gerbers in the PCBWay viewer before ordering. Solder low parts first, headers and terminals last, and check 12 V to GND and 5V before the XIAO goes in.', P)]

# ---------------------------------------------------------------- 4 mechanical
s += [PageBreak(), Paragraph('4. Mechanical parts', H),
      Paragraph('4.1 Radiation shield', H2),
      Paragraph('The SHT41 board is not waterproof, so the plates are 45\u00b0 cones that shed water outward, and each drip lip hangs about 1.5 mm outside the plate below it so wind-driven rain must travel uphill. The shield is 81 mm wide and 55 mm tall, and all parts fit an A1 mini bed. It is printed and fits; it has not been hose-tested.', P),
      Image('shield_v3_render.png', width=450, height=450 * 5.2 / 11),
      tbl([['Part', 'Qty', 'Print orientation (STLs are pre-oriented)'],
           ['shield_v3_base', '1', 'Plateau face down. The plateau holds the SHT41 bracket.'],
           ['shield_v3_louver1 to 4', '1 each', 'Flat ring on the bed, lip up; three built-in posts set the 7 mm gap.'],
           ['shield_v3_roof', '1', 'Flat cap on the bed.'],
           ['shield_v3_mast_clamp', '1', 'As is: tab, gussets and a 36 mm collar for the mast.']], [150, 50, 268])]
s += nl(['Screw the clamp tab to the underside of the base with the four #4-40 screws first (the heads sit under louver 1).',
         'Fit the SHT41 bracket and sensor to the plateau (cable down through the 5 mm hole, tied at the two small holes). The M2.5 screws go up through the base with nuts in the bracket.',
         'Thread the M3 rods through the base (22 mm radius), slide on louvers 1 to 4 and the roof, and nut the rod ends.',
         'Slide the collar onto the mast, level the shield and tighten the two M4 bolts.'])
s += bl(['Hose the shield from the side and from above for a minute while powered, then check for droplets. For extra safety conformal-coat the board (not the sensor opening).',
         'If the shield sags, add a hose clamp under the collar as a stop. In strong sun with light wind it may read slightly warm, so compare it with a shaded thermometer.'])
s += [Paragraph('4.2 UV sensor housing (v4)', H2),
      Paragraph('The LTR390 sits in its own housing that clamps to the mast above the box, with a PTFE window facing up. The lid is a flat PTFE plate on a ledge, held by a printed ring with four screws and a bead of silicone. The two PG7 glands go through the floor and point straight down so water runs off the cable. Printed with supports; works well.', P),
      Image('UV housing v4 render.png', width=300, height=300 * 1157 / 1481),
      tbl([['Part', 'Details'],
           ['Body and mast clamp', '76 \u00d7 28 \u00d7 26 mm housing with a split collar (20 mm tall). Interior 70 \u00d7 22 \u00d7 13.5 mm; the board sits on four 9 mm pads about 2 mm under the window deck.'],
           ['Gland holes', '12.8 mm hole in a 5.5 mm floor with a 17 mm across-flats, 3.5 mm deep hex pocket (2 mm web for the thread). Dry-fit a gland before building the rest.'],
           ['Ring and plate', 'Ring 36 \u00d7 28 \u00d7 2 mm with a 14 mm window. PTFE plate 30 \u00d7 22 \u00d7 1 mm; a different thickness changes the light, so redo UV_WFAC and ALS_WFAC.'],
           ['Hardware', '4 \u00d7 M2 self-tapping screws (1.7 mm pilots), 3 mm rod with 2 nuts, neutral-cure silicone for the ring only']], [110, 358]),
      Image('UV housing v4 cable path.png', width=300, height=300 * 431 / 766)]
s += bl(['<b>Wiring:</b> the chain is XIAO, BMP580, gland 3, UV housing, SHT41. The LTR390 board has two STEMMA QT ports, one for each cable, and each enters its own gland. Thread the bare end up through the gland and nut, plug the other end in, and splice with solder and adhesive-lined heat-shrink.',
         '<b>Assembly:</b> print body up, supports on the plate only, and pull them out through the window and gland holes. Drop the locknuts into the pockets, screw the glands up from below, plug in the cables, set the board under the window, tighten the nuts and leave a slack loop. Bed the PTFE on silicone and screw the ring down evenly.',
         '<b>Mounting:</b> clamp it just above the box (about 510 to 530 mm up the mast), window up, and check the kit arm (about 30 mm above) does not shade it.'])
s += [Paragraph('4.3 Mast layout and other printed parts', H2),
      Paragraph('The box-to-mast clamp is a 38.1 mm tall split collar with a flat plate carrying four M3 holes (40 mm \u00d7 20 mm) that the box screws to; print it upright with a brim and seal the screw holes. The SHT41 bracket is 22.8 mm tall and fits the shield\u2019s 18 mm bore. Heights are my layout, not a to-scale model: arm about 560 mm, UV housing 510\u2013530, box 380\u2013500, shield 327\u2013385, rain gauge 140\u2013250.', P),
      Image('assembly_render.png', width=420, height=420 * 290 / 468),
      tbl([['Cable', 'Route', 'Gland'],
           ['Wind', 'Down the mast from the arm, clipped, then up into the gland with a drip loop (about 550 mm)', '1'],
           ['Rain', 'Up from the rain gauge, clipped, then up into the gland (about 430 mm)', '2'],
           ['I2C to UV housing', 'Up the box side to the housing gland (about 250 mm)', '3'],
           ['I2C to SHT41', 'Out of the housing\u2019s second gland, down the mast, under the shield clamp and up through the base (about 335 mm; a 400 mm lead barely reaches, so measure first)', 'housing'],
           ['12 V', 'From the supply up to the box', '4']], [90, 316, 62]),
      Paragraph('Clip cables to the mast about every 150 mm, and loop each cable down past its gland and up into it.', P),
      Paragraph('4.4 Board vise', H2),
      Paragraph('A printed vise grips only the two short ends of the perfboard, so nothing on the board face or long sides is covered. It screws to the box plate with four #10 screws and works well (printed with supports).', P),
      Image('Perfboard vise render.png', width=170, height=170 * 1157 / 620),
      tbl([['Part', 'Details'],
           ['Base', 'Fixed jaw, rails and bolt block, 110 \u00d7 88 mm. File: Perfboard_vise_base_v4_two_bolts.stl'],
           ['Sliding jaw', 'Rides the rails. File: Perfboard_vise_slider_wide_slot.stl'],
           ['Slots', 'Both jaws have a 1/4 in (6.35 mm) slot, floor 2 mm below the board, so edge solder clears it. Jaws overlap the board 2.5 mm, so keep parts 3 mm from the short edges. The board must be 50 mm wide or less and takes about 4 mm of length variation.'],
           ['Hardware', '2 \u00d7 M4 \u00d7 30 mm bolts 26 mm apart, each with a nut in its slot and a jam nut. Four 5.5 mm ear holes with 10.5 mm counterbores for #10 screws, about 44 \u00d7 72 mm apart.']], [90, 378]),
      Paragraph('<b>Fitting:</b> retract the jaw, tilt one end under the fixed lip, lower the other, push the jaw in and tighten both bolts alternately, then the jam nuts. <b>Printing:</b> PETG, 0.2 mm layers, 4 walls, about 25% infill, with supports under the lips; clear the slots with a blade.', P)]

# ---------------------------------------------------------------- 5 firmware
s += [PageBreak(), Paragraph('5. Firmware, dashboard and calibration', H),
      Paragraph('5.1 Setup', H2),
      Paragraph('One Arduino sketch (weather_station.ino with config.h, wx_math.h, dashboard.h, types.h) for the XIAO ESP32-C3. It serves a dashboard from the station itself, with no app or cloud account. In the Arduino IDE install the <b>esp32 package by Espressif Systems</b>, choose board <b>XIAO_ESP32C3</b>, set <b>USB CDC On Boot</b> to Enabled, and install the libraries Adafruit SHT4x, Adafruit BMP5xx and Adafruit LTR390. Edit config.h and upload over USB-C; later updates can go over Wi-Fi. If the compiler reports WebServer.h missing, the wrong board is selected.', P),
      Paragraph('5.2 What it does', H2)]
s += bl(['<b>Wind:</b> counts closures each second (2.4 km/h per closure per second). Reports current speed, a 2 minute average, and the highest 3 second average of the last hour as gust.',
         '<b>Direction:</b> median of 64 ADC reads matched to the 16 vane positions (your calibration table once set), accepted after two matching reads; the 2 minute direction is a speed-weighted vector average.',
         '<b>Rain:</b> 0.2794 mm per tip in one-minute buckets, with a daily total (reset at local midnight) and a running total saved to flash every 5 minutes.',
         '<b>SHT41, BMP580, LTR390:</b> temperature and humidity every 2 s (a 1 s heater pulse at most every 10 min above 95% humidity); sea-level pressure with a 3 hour trend; light and UV every 5 s. Dew point and feels-like are derived.',
         '<b>Tides:</b> every 6 hours it downloads NOAA predictions for Mattapoisett Harbor (station 8447531) and shows the next four tides and a 36 hour curve. These are predictions, need internet, and the height now is interpolated. Change TIDE_STATION for another place.',
         '<b>Network:</b> joins your Wi-Fi, starts a WeatherStation hotspot after 60 s without it, announces weatherstation.local and accepts password-protected OTA updates. A missing sensor shows as missing instead of stopping the station.'])
s += [Paragraph('5.3 Dashboard and settings', H2),
      Paragraph('Open http://weatherstation.local on a phone on your Wi-Fi (if .local fails, use the IP address from the Serial Monitor or your router) and add it to the home screen. It shows temperature, feels-like, dew point, humidity, pressure and trend, wind with direction arrow, rain, UV and light, a tide card, a wind compass with a 24 hour wind rose, and 24 hour charts. Tap a chart to cycle 24, 12, 6, 3 and 1 hour views; hold to read exact values. A button switches units. The history is kept in memory and is lost on reboot; the SD card on the touch display (section 7) is the planned long-term store.', P),
      tbl([['Address', 'Returns'],
           ['/', 'The dashboard'],
           ['/api/current', 'All current readings as JSON in SI units'],
           ['/api/history', 'Last 24 hours, one point per 5 minutes'],
           ['/api/debug', 'Raw vane voltage and resistance and pulse counts'],
           ['/vane', 'Vane calibration page (admin login)']], [110, 358]),
      Paragraph('<b>Settings in config.h:</b> Wi-Fi and passwords, time zone, ALTITUDE_M, TIDE_STATION and TIDE_NAME, VANE_OFFSET_DEG (only until the vane is calibrated), ANEMO_KMH_PER_HZ and RAIN_MM_PER_TIP, UV_WFAC and ALS_WFAC, TEMP_OFFSET_C and RH_OFFSET. Your Wi-Fi details stay in config_local.h, which is not in the repository.', P),
      Paragraph('5.4 Wind vane calibration', H2),
      Paragraph('The vane gives 16 voltages that differ slightly from the datasheet, so the firmware has a calibration page. It is saved in flash and survives updates and Wi-Fi changes.', P)]
s += nl(['Open http://weatherstation.local/vane and sign in as admin with your OTA password. The live pin voltage in mV shows at the top.',
         'Point the vane at north with a compass app, wait a second, and tap N. The button then shows the recorded mV.',
         'Repeat for the other 15 directions. When all 16 are recorded the dashboard uses your values and no north offset is needed.',
         'If two directions show nearly the same mV (the closest pair differ by about 28 mV), the ADC cannot separate them; the ADS1115 option fixes that.'])

# ---------------------------------------------------------------- 6 status
s += [Paragraph('6. Status and open items', H),
      Paragraph('<b>Working:</b> all sensors read on the dashboard (temperature, humidity, pressure, wind speed, rain, direction, UV and light), the vane is calibrated on the mounted station, and the board runs from 12 V. The mast hardware, shield, UV housing v4 and board vise are printed and fit. The SHT41 and UV boards are silicone-conformal-coated, with the sensor chips left clear.', P),
      Paragraph('<b>Live check, Dec 24, 2026, 12:06 pm</b> (gusty south wind, raining):', P),
      Image('live_dashboard.jpg', width=300, height=300 * 915 / 1201),
      tbl([['Reading', 'Value'],
           ['Temperature / humidity / dew point', '13.2 \u00b0C (55.8 \u00b0F), 95 %, 12.4 \u00b0C'],
           ['Pressure (sea level) / box temperature', '1014.1 mb, 14.6 \u00b0C'],
           ['Wind now / 2 min average / gust', '5.3 / 6.2 / 10.9 m/s, from S (184\u00b0)'],
           ['Rain today / last hour', '6.98 mm (0.27 in) / 2.79 mm'],
           ['Light / UV / Wi-Fi', '111 lux / 0.0 (overcast) / \u221254 dBm']], [230, 238]),
      Spacer(1, 6),
      Paragraph('<b>Open items, in order:</b>', P)]
s += nl(['Compare temperature, humidity and pressure with a reference, and wind speed with a handheld anemometer (2.4 km/h per Hz is the nominal datasheet value).',
         'Check Wi-Fi range from the mast (the XIAO antenna must be fitted and clear of metal).',
         'Hose-test the shield and check the SHT41 bracket fit.',
         'Calibrate the UV and light window factors on a clear day.',
         'PCB (ordered Dec 28): on arrival, verify the JST footprint, R-78HB pinout and cable order before the first run, then build one board and test it; test the ADS1115 option.',
         'Confirm DigiKey part numbers and stock (the BMP580 is new).'])
s += [Paragraph('Photos', H2)]
row = Table([[photo('photos/mast.jpg', 150, 2016 / 1512), photo('photos/shield.jpg', 150, 2016 / 1512)],
             [Paragraph('Mast on the bench: sensors on top, rain gauge on its arm, box on its plate.', Cap), Paragraph('Printed shield and clamp arm in white PETG.', Cap)]], colWidths=[230, 230])
row.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
row2 = Table([[photo('photos/board_early_c.jpg', 200, 772 / 1000), photo('photos/board_front_c.jpg', 120, 1000 / 807), photo('photos/board_back_c.jpg', 120, 1000 / 759)],
              [Paragraph('Power section built first.', Cap), Paragraph('Finished board, front.', Cap), Paragraph('Back: point-to-point wiring. Check for solder bridges before powering.', Cap)]], colWidths=[230, 130, 130])
row2.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
s += [row, Spacer(1, 6), row2]

# ---------------------------------------------------------------- 7 display
s += [Paragraph('7. Next: indoor touch display', H),
      Paragraph('An indoor touchscreen shows the readings, charts them, logs them to an SD card and uploads them to a free cloud service so they can be read away from home. The firmware is in firmware/display. The panel, SD card and USB-C supply have been ordered (Dec 28, 2026). The firmware is written but has not been compiled or run on the hardware yet.', P)]
s += bl(['<b>Hardware:</b> Elecrow CrowPanel ESP32 7.0 in HMI, model DIS08070H (ESP32-S3, 800 \u00d7 480 capacitive touch, microSD slot), about $30 to $60 depending on the seller. Do not buy the \u201cAdvance\u201d model. It needs only USB power. No Pi is needed. Hardware revisions differ, so note the revision printed on the back; the panel pins live in one file (display_config.h) that may need adjusting.',
         '<b>Screens:</b> Now (tiles and wind compass; tap to swap units), Charts (six series, 1 h to 24 h from the station and 7 d from the SD log, touch or drag to read values) and Status.',
         '<b>Data:</b> the display reads /api/current every 5 s and /api/history every 5 min, and writes a CSV row each minute plus an hourly file for the 7 day chart.',
         '<b>Away from home:</b> it uploads once a minute to a free ThingSpeak channel (8 fields in US units: temperature \u00b0F, humidity, pressure mbar, wind average mph, gust mph, direction, rain today in, UV). The channel is read from any phone or computer while signed in. No data is uploaded when the display is off or the internet is down. Tailscale is not available on an ESP32.',
         '<b>Frame:</b> a wooden frame you build yourself. The panel module is about 153.84 \u00d7 85.63 mm (listing figure; measure the real board). Use a 1/4 in front plate with a window slightly smaller than the active area, a ring of 3/4 \u00d7 1 in strips about 1-1/2 in deep, and a screwed 1/4 in back plate. Rest the panel against the front plate on 1/8 in foam pads with small glued blocks behind it, so nothing presses on the glass. Cut a notch for the USB-C cable, a slot to reach the microSD card, and vent slots at the top of the back plate. Measure the board thickness and port positions before cutting.',
         '<b>Setup:</b> create the ThingSpeak channel, put the Wi-Fi details and write key in config_local.h, insert a FAT32 microSD card, and upload with the Arduino IDE or PlatformIO (firmware/display/README.md).'])
s += [Paragraph('Parts (prices approximate, not checked)', H2),
      tbl([['Item', 'Notes', 'Each'],
           ['Elecrow CrowPanel ESP32 7.0 in HMI', 'ESP32-S3 N4R8, 800 \u00d7 480, GT911 touch', 'about $45\u201360'],
           ['microSD card', '8 to 32 GB, FAT32', 'about $8'],
           ['USB-C supply', '5 V, 1 A or more', 'about $8'],
           ['Wooden frame', 'Plywood or hardwood, foam, screws (self-built)', 'about $15'], ['ThingSpeak', 'Free tier', '$0']], [190, 190, 88]),
      Paragraph('<b>Total:</b> about $60 to $90 with the frame. An old Android tablet showing http://weatherstation.local is a $0 alternative, but it cannot log or upload.', P)]

def footer(c, d):
    c.setFont('Helvetica', 8.5); c.setFillGray(0.4); c.drawRightString(letter[0] - 72, 28, 'Rev 1 build manual \u00b7 %d' % d.page)
SimpleDocTemplate('manual.pdf', pagesize=letter, leftMargin=72, rightMargin=72, topMargin=60, bottomMargin=50,
                  title='Weather station build 12/19/26', author='Aidan Thayer').build(s, onFirstPage=footer, onLaterPages=footer)
