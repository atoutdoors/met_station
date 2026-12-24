// Rev K SHT41 side-mount bracket -- sits on top of the sensor tray, board stands upright
// Sensor faces +Y (away from the wall). Prints flat on its base, no supports.
// VERIFY every value marked (verify) against your board and your printed tray before printing.

$fn = 48;

board_w       = 25.4;   // SHT41 board length (verify)
board_h       = 17.8;   // SHT41 board height (verify)
board_holes   = [[-10.15, 0], [10.15, 0]]; // hole centres from board centre: [along length, along height] (verify)

tray_hole_dx  = 20.3;   // tray hole spacing along X (verify on tray, ~20 mm from the render)
tray_hole_off = 5.4;    // distance from tray centreline to the hole row used (verify, ~5.4 mm from the render)

wall_t   = 3;           // upright thickness
base_t   = 3;           // flange thickness
boss_h   = 3;           // standoff so the board sits off the wall (air behind the sensor)
boss_d   = 5.5;
lift     = 1.5;           // gap between flange top and board bottom edge (clears the connector)
width    = board_w + 4;
flange_l = 10;          // flange depth behind the wall

screw_d  = 2.7;         // M2.5 clearance
pilot_d  = 2.2;         // M2.5 nylon screw into plastic
nut_af   = 5.0;         // M2.5 nut across flats
nut_t    = 2.0;
nut_gap  = 0.15;

wall_h   = base_t + lift + board_h + 0.5;
zc       = base_t + lift + board_h/2;   // board centre height

module bracket() {
  difference() {
    union() {
      translate([-width/2, -flange_l, 0]) cube([width, flange_l + wall_t, base_t]);
      translate([-width/2, 0, 0]) cube([width, wall_t, wall_h]);
      for (h = board_holes)
        translate([h[0], wall_t, zc + h[1]]) rotate([-90, 0, 0]) cylinder(d = boss_d, h = boss_h);
    }
    for (h = board_holes)
      translate([h[0], -0.1, zc + h[1]]) rotate([-90, 0, 0]) cylinder(d = pilot_d, h = wall_t + boss_h + 0.2);
    for (sx = [-1, 1]) {
      translate([sx * tray_hole_dx/2, -tray_hole_off, -0.1]) cylinder(d = screw_d, h = base_t + 0.2);
      translate([sx * tray_hole_dx/2, -tray_hole_off, base_t - nut_t]) cylinder(d = (nut_af + nut_gap)/cos(30), h = nut_t + 0.1, $fn = 6);
    }
  }
}

bracket();
