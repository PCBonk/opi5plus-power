// Clamshell enclosure for the ESP32-C3 power/reset module — 3D printable (FDM, PETG recommended)
// Render to STL:  openscad -o enclosure_bottom.stl enclosure.scad  (render with CASE="bottom"/"top")
// Board: 60 x 40 mm (kicad/powerctl.kicad_pcb), M3 holes 3.5 mm from the corners (53 x 33 mm pitch).
// Tallest part: KF301 terminals ~10 mm. Cable glands: 2x PG7 (hole 11 mm) on short sides.
// Left gland: J2 (5V to OPi) + J3 (PWRKEY). Right gland: J1 (5V from PSU).

CASE = "bottom";            // "bottom" | "top"

pcb_x = 60; pcb_y = 40; pcb_h = 12;  // board size; max component height above PCB (KF301 ~10 mm)
hole_in = 3.5;                       // mounting-hole inset from board corner
standoff_h = 5; standoff_d = 6;      // PCB standoffs (THT leads clear the floor)
screw_d = 2.5;                       // pilot hole for M3 self-tapping screw
wall  = 2;                               // wall thickness
lip   = 1.2;                             // lid lip height
gland_d = 11;                            // cable gland hole diameter (PG7)
snap  = 0.6;                             // snap-fit interference

bx = pcb_x + 2*wall + 4;                 // inner extra room
by = pcb_y + 2*wall + 4;
bh = standoff_h + 1.6 + pcb_h + 2;   // standoff + PCB + parts + margin
pcb_ox = wall + (bx - pcb_x) / 2;    // PCB corner, centered in the box
pcb_oy = wall + (by - pcb_y) / 2;

module box_bottom() {
    difference() {
        cube([bx + 2*wall, by + 2*wall, bh + wall]);
        translate([wall, wall, wall]) cube([bx, by, bh + 1]);

        // cable gland holes on short sides (X- and X+ faces)
        for (sx = [0, bx + 2*wall])
            translate([sx, (by + 2*wall)/2, wall + standoff_h + 1.6 + 5]) rotate([0, 90, 0]) cylinder(d=gland_d, h=wall+2);
        // lid snap pockets on long sides
        for (sy = [0, by + 2*wall]) translate([bx/2 + wall, sy, bh + wall - lip]) cube([10, lip+snap, lip], center=false);
    }
    // PCB standoffs at the board's mounting holes
    for (px = [pcb_ox + hole_in, pcb_ox + pcb_x - hole_in]) for (py = [pcb_oy + hole_in, pcb_oy + pcb_y - hole_in])
        translate([px, py, wall - 0.01]) difference() {
            cylinder(d=standoff_d, h=standoff_h, $fn=32);
            translate([0, 0, 1]) cylinder(d=screw_d, h=standoff_h, $fn=24);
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
