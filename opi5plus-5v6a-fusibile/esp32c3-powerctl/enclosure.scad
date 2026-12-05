// Clamshell enclosure for the ESP32-C3 power/reset module — 3D printable (FDM, PETG recommended)
// Render to STL:  openscad -o enclosure_bottom.stl enclosure.scad  (render with CASE="bottom"/"top")
// Board: 50 x 30 mm, height with components <= 8 mm. Cable glands: 2x PG7 (hole 11 mm) on short sides.

CASE = "bottom";            // "bottom" | "top"

pcb_x = 60; pcb_y = 40; pcb_h = 9;   // all-in-one PCB (ESP32 MINI module onboard)      // max component height above PCB
wall  = 2;                               // wall thickness
lip   = 1.2;                             // lid lip height
gland_d = 11;                            // cable gland hole diameter (PG7)
snap  = 0.6;                             // snap-fit interference

bx = pcb_x + 2*wall + 4;                 // inner extra room
by = pcb_y + 2*wall + 4;
bh = pcb_h + wall + 2;

module box_bottom() {
    difference() {
        cube([bx + 2*wall, by + 2*wall, bh + wall]);
        translate([wall, wall, wall]) cube([bx, by, bh + 1]);
        // PCB corner holes (mounting bosses)
        for (px = [wall+4, wall+bx-4]) for (py = [wall+4, wall+by-4])
            translate([px, py, -1]) cylinder(d=3, h=wall+2);
        // cable gland holes on short sides (X- and X+ faces)
        for (sx = [0, bx + 2*wall])
            translate([sx, (by + 2*wall)/2, wall + bh/2]) rotate([0, 90, 0]) cylinder(d=gland_d, h=wall+2);
        // lid snap pockets on long sides
        for (sy = [0, by + 2*wall]) translate([bx/2 + wall, sy, bh + wall - lip]) cube([10, lip+snap, lip], center=false);
    }
    // snap hooks on bottom (flex arms) — engage lid
    for (sy = [wall, wall + by]) translate([bx/2 + wall - 5, sy, bh + wall - lip]) cube([10, 1.2, lip]);
}

module box_top() {
    difference() {
        cube([bx + 2*wall, by + 2*wall, lip + wall]);
        translate([wall - snap/2, wall - snap/2, wall]) cube([bx + snap, by + snap, lip + 1]);
    }
}

if (CASE == "bottom") box_bottom(); else box_top();

// Print both:  openscad -D CASE='"bottom"' -o bottom.stl enclosure.scad
//              openscad -D CASE='"top"'    -o top.stl    enclosure.scad
