// Fit model for the all-in-one Framework O2 and CO2 expansion card (rev B, Option A).
// Dimensions in millimeters. Uses the Framework reference card body:
// 30 x 32 x 6.8 mm upper card shell with a 26 x 30 x 0.8 mm main PCB and a
// recessed ES1-O2-25-01 O2 sensor protruding 1.95 mm below Z = 0 (total 8.75 mm,
// staying ~0.85-1.05 mm above the Framework laptop's ~2.8-3.0 mm rubber feet).
//
// Case frame: X = 0..30 (width), Y = 0..32 (Y = 0 is the exposed end,
// Y = 32 is the USB-C plug end), Z = 0..6.8 (Z = 0 card floor, Z = 6.8 lid top).
// Main PCB occupies X = 2..28, Y = 0..30, Z = 3.05..3.85. F.Cu faces the lid.
use <../../../magnetic-charging/design/framework_expansion_card_reference.scad>

// Framework reference dimensions.
base = [30.0, 32.0, 6.8];
side_wall = 1.5;
pcb = [26.0, 30.0, 0.8];
pcb_h = 3.05;
boss_x = 3.7;
boss_y = 10.5;

// ---- Card and board ---------------------------------------------------------
pcb_x0 = 2.0;
pcb_y0 = 0.0;
pcb_top = pcb_h + pcb[2]; // 3.85 mm
floor_z = side_wall;
lid_z = base[2] - side_wall; // 5.30 mm

// Framework mounting holes (case frame), M2.
hole_pos = [[boss_x, boss_y], [base[0] - boss_x, boss_y]];
hole_d = 2.2;

// ---- Recessed ES1-O2-25-01 U-cutout & F.Cu socket bridge -------------------
// Main PCB front U-cutout: case X = 8.00..20.90 (12.90 mm), Y = 0.00..12.90.
// Bridge PCB (0.60 mm FR4, 16.0 x 3.8 mm wing arms + 8.4 x 6.0 mm center island)
// sits flat on main PCB F.Cu (Z = 3.85..4.45), holding one JLCPCB in-stock
// Harwin M50-3150542 (LCSC C6293298) 1.27 mm 2x5P H = 2.20 mm dual-entry SMD
// female header whose insulated PA6T top sits at Z = 6.65 mm (0.15 mm below the
// 6.80 mm bay roof; live trimmed ES1 pins at Z = 6.05 mm stay recessed 0.60 mm
// inside the housing and 0.75 mm below the bay roof).
cutout_x0 = 8.00;
cutout_x1 = 20.90;
cutout_y1 = 12.90;
cutout_r = 0.80;

bridge_ctr = [14.45, 10.90];
bridge_wings = [16.0, 3.8, 0.6];
bridge_island_ctr = [14.45, 10.25];
bridge_island = [8.4, 6.0, 0.6];
hdr_ctr = [14.45, 10.265]; // Row 1 (pins 1, 5, 9) sits on case Y = 10.90
hdr_size = [6.86, 3.40, 2.20]; // Harwin M50-3150542 (C6293298) 1.27mm 2x5P H=2.20mm dual-entry SMD socket

// EC Sense ES1-O2-25-01 (Datasheet V1.4 Page 3):
//   main square body: 11.5 x 11.5 x 4.8 mm (Z = -0.95..+3.85)
//   side tabs:        12.5 x 5.0 x 1.5 mm at sensor back (Z = +2.35..+3.85)
//   inlet boss:       D = 6.0 mm, h = 1.0 mm (Z = -1.95..-0.95)
//   white membrane:   D = 5.0 mm at Z = -1.95 mm
//   pin row offset:   1.75 mm from rear edge (body center 4.00 mm forward of pins)
es1_ctr = [14.45, 6.90];
es1_body = [11.5, 11.5, 4.8];
es1_tabs = [12.5, 5.0, 1.5];
es1_boss_d = 6.0;
es1_boss_h = 1.0;
es1_mem_d = 5.0;
es1_bottom_z = pcb_top - es1_body[2] - es1_boss_h; // -1.95 mm

// Bottom protective shroud (1.0 mm wall around square body, flush with D6 boss at Z = -1.95)
shroud_x0 = 7.50;
shroud_x1 = 21.40;
shroud_y0 = 0.00;
shroud_y1 = 13.85;
shroud_z0 = es1_bottom_z; // -1.95 mm (0 mm extra thickness beyond the D6 inlet boss)

// ---- Sensors on the left wing F.Cu ------------------------------------------
// STCC4 (rot 0 deg): 3.0 x 4.0 x 1.2 mm metal-cap LGA. SHT40: 1.5 x 1.5 x 0.5 mm DFN.
stcc4_ctr = [5.00, 2.90];
stcc4_size = [3.0, 4.0, 1.2];
sht40_ctr = [5.00, 6.80];
sht40_size = [1.5, 1.5, 0.5];

// Vent grille in the lid directly above STCC4 and SHT40 on the left wing.
vent_ctr = [5.00, 5.00];
vent_cols = 3;
vent_rows = 3;
vent_pitch = 2.0;
vent_d = 1.4;

// Reused RP2354A MCU block (locked BOM from order SO2612206381) and right-wing O2 AFE.
top_parts = [
    ["U1 RP2354A", [23.60, 23.32], [7.0, 7.0, 0.9]],
    ["L1 3.3uH", [24.45, 28.55], [2.0, 1.6, 1.0]],
    ["Y1 crystal", [11.60, 18.20], [3.2, 2.5, 0.8]],
    ["U2 AP2127K-3.3", [6.20, 25.60], [2.9, 2.8, 1.3]],
    ["D1 TPD2EUSB30", [15.00, 20.65], [1.2, 0.8, 0.5]],
    ["C7 0603 10uF", [6.00, 28.45], [1.6, 0.8, 0.9]],
    ["U5 TLV2333", [24.45, 6.10], [3.0, 3.0, 1.1]],
];

// USB-C plug at the insertion end (case frame): YWF PTCMW-H16B-023 (LCSC C54829850,
// Drawing P-TCM-007 Rev A0), straddle-mount for 0.80 mm PCB.
plug_ctr = [15.0, 31.125];
plug_size = [8.25, 8.19, 2.40];
plug_z0 = 2.25;
plug_rear_ctr = [15.0, 25.335];
plug_rear_size = [8.55, 3.39, 3.65];
plug_rear_z0 = 3.45 - 3.65 / 2;
plug_open = [8.3, 2.5];
plug_wall_depth = 1.7;
plug_notch = [8.90, 6.36];
plug_tongue = [6.45, 1.00];

// ---- Height budget (echoed for verification) --------------------------------
echo(card_upper_mm = base);
echo(total_height_mm = base[2] - shroud_z0);
echo(below_card_floor_mm = -shroud_z0);
echo(pcb_to_lid_mm = lid_z - pcb_top);
echo(stcc4_top_to_lid_mm = lid_z - (pcb_top + stcc4_size[2]));
echo(sht40_top_to_lid_mm = lid_z - (pcb_top + sht40_size[2]));
echo(rp2354a_top_to_lid_mm = lid_z - (pcb_top + 0.9));
echo(bridge_top_z_mm = pcb_top + bridge_wings[2]);
echo(socket_top_z_mm = pcb_top + bridge_wings[2] + hdr_size[2]);
echo(bay_roof_over_socket_mm = base[2] - (pcb_top + bridge_wings[2] + hdr_size[2]));
echo(es1_body_bottom_z_mm = pcb_top - es1_body[2]);
echo(es1_inlet_bottom_z_mm = es1_bottom_z);

// ---- Card parts -------------------------------------------------------------
module card_lid() {
    difference() {
        expansion_card_lid();
        // Vent grille over STCC4 and SHT40 on the left sensor wing
        for (r = [0 : vent_rows - 1], c = [0 : vent_cols - 1])
            translate([
                vent_ctr[0] + (c - (vent_cols - 1) / 2) * vent_pitch,
                vent_ctr[1] + (r - (vent_rows - 1) / 2) * vent_pitch,
                lid_z - 0.1
            ])
                cylinder(d = vent_d, h = side_wall + 0.2, $fn = 24);
        // 0.40 mm internal relief pocket over PTCMW-H16B-023 rear housing (max Z = 5.35 mm)
        translate([plug_rear_ctr[0] - 4.5, plug_rear_ctr[1] - 2.0, lid_z - 0.1])
            cube([9.0, 4.0, 0.5]);
        // Localized 1.40 mm internal relief pocket over the 6.86 x 3.40 mm insulated PA6T
        // Harwin M50-3150542 header (reaches Z = 6.65 mm; 0.60 mm bridge PCB stays below Z = 5.30 mm)
        translate([hdr_ctr[0] - hdr_size[0] / 2 - 0.30,
                   hdr_ctr[1] - hdr_size[1] / 2 - 0.30,
                   lid_z - 0.1])
            cube([hdr_size[0] + 0.60, hdr_size[1] + 0.60, 1.50]);
    }
}

module card_pcb() {
    color([0.06, 0.31, 0.23])
        union() {
            difference() {
                translate([pcb_x0, pcb_y0, pcb_h]) cube(pcb);
                // PTCMW-H16B-023 board-edge recess notch
                translate([plug_ctr[0] - plug_notch[0] / 2, pcb[1] - plug_notch[1], pcb_h - 0.1])
                    cube([plug_notch[0], plug_notch[1] + 0.2, pcb[2] + 0.2]);
                // Recessed ES1-O2-25-01 front U-cutout with R = 0.80 mm rear internal fillets
                hull() {
                    translate([cutout_x0 + cutout_r, cutout_y1 - cutout_r, pcb_h - 0.1])
                        cylinder(r = cutout_r, h = pcb[2] + 0.2, $fn = 24);
                    translate([cutout_x1 - cutout_r, cutout_y1 - cutout_r, pcb_h - 0.1])
                        cylinder(r = cutout_r, h = pcb[2] + 0.2, $fn = 24);
                    translate([cutout_x0, -0.2, pcb_h - 0.1])
                        cube([cutout_x1 - cutout_x0, 0.4, pcb[2] + 0.2]);
                }
                for (h = hole_pos)
                    translate([h[0], h[1], pcb_h - 0.1])
                        cylinder(d = hole_d, h = pcb[2] + 0.2, $fn = 32);
            }
            // 6.45 x 1.00 mm straddle tongue inside USB-C notch (Drawing P-TCM-007)
            translate([plug_ctr[0] - plug_tongue[0] / 2, pcb[1] - plug_notch[1], pcb_h])
                cube([plug_tongue[0], plug_tongue[1], pcb[2]]);
        }
}

module o2_bridge_and_sensor() {
    // 0.60 mm bridge PCB sitting flat on main PCB F.Cu (Z = 3.85..4.45)
    color([0.08, 0.38, 0.26]) {
        translate([bridge_ctr[0] - bridge_wings[0] / 2,
                   bridge_ctr[1] - bridge_wings[1] / 2,
                   pcb_top])
            cube(bridge_wings);
        translate([bridge_island_ctr[0] - bridge_island[0] / 2,
                   bridge_island_ctr[1] - bridge_island[1] / 2,
                   pcb_top])
            cube(bridge_island);
    }

    // 1.27 mm 2x5P H = 2.15 mm dual-entry / bottom-entry SMD female header (Z = 4.45..6.60)
    color([0.12, 0.12, 0.14])
        translate([hdr_ctr[0] - hdr_size[0] / 2,
                   hdr_ctr[1] - hdr_size[1] / 2,
                   pcb_top + bridge_wings[2]])
            cube(hdr_size);

    // EC Sense ES1-O2-25-01 plugged upward into bridge sockets, gas inlet facing down
    color([0.18, 0.51, 0.35]) {
        // Main 11.5 x 11.5 x 4.8 mm square body (Z = -0.95..+3.85)
        translate([es1_ctr[0] - es1_body[0] / 2,
                   es1_ctr[1] - es1_body[1] / 2,
                   pcb_top - es1_body[2]])
            cube(es1_body);
        // Side tabs: 12.5 x 5.0 x 1.5 mm at back of sensor (Z = +2.35..+3.85)
        translate([es1_ctr[0] - es1_tabs[0] / 2,
                   es1_ctr[1] - es1_tabs[1] / 2,
                   pcb_top - es1_tabs[2]])
            cube(es1_tabs);
        // Circular D6.0 x 1.0 mm inlet boss (Z = -1.95..-0.95)
        translate([es1_ctr[0], es1_ctr[1], es1_bottom_z])
            cylinder(d = es1_boss_d, h = es1_boss_h, $fn = 36);
    }
    // White D5.0 mm gas-permeable membrane flush at Z = -1.95 mm
    color([0.95, 0.95, 0.93])
        translate([es1_ctr[0], es1_ctr[1], es1_bottom_z - 0.02])
            cylinder(d = es1_mem_d, h = 0.04, $fn = 36);
}

module card_components() {
    // CO2 and humidity/temperature sensors on left wing F.Cu.
    color([0.73, 0.75, 0.78])
        translate([stcc4_ctr[0] - stcc4_size[0] / 2, stcc4_ctr[1] - stcc4_size[1] / 2, pcb_top])
            cube(stcc4_size);
    color([0.90, 0.90, 0.87])
        translate([sht40_ctr[0] - sht40_size[0] / 2, sht40_ctr[1] - sht40_size[1] / 2, pcb_top])
            cube(sht40_size);

    // MCU block and right-wing O2 analog front-end envelopes.
    color([0.16, 0.17, 0.19])
        for (p = top_parts)
            translate([p[1][0] - p[2][0] / 2, p[1][1] - p[2][1] / 2, pcb_top])
                cube(p[2]);

    // USB-C plug (PTCMW-H16B-023 mating shell + rear plastic housing).
    color([0.73, 0.75, 0.78])
        translate([plug_ctr[0] - plug_size[0] / 2, plug_ctr[1] - plug_size[1] / 2, plug_z0])
            cube(plug_size);
    color([0.10, 0.10, 0.12])
        translate([plug_rear_ctr[0] - plug_rear_size[0] / 2, plug_rear_ctr[1] - plug_rear_size[1] / 2, plug_rear_z0])
            cube(plug_rear_size);

    o2_bridge_and_sensor();
}

// ---- Views ------------------------------------------------------------------
print_part = ""; // [assembly, base, lid]
show_shell = true;

// Framework reference base with integrated bottom protective shroud (Z = -1.95..+1.50)
// cradling the recessed ES1-O2-25-01 and leaving the D6.0 mm inlet boss flush at Z = -1.95.
module case_base(make_printable) {
    difference() {
        union() {
            expansion_card_base(open_end = true, make_printable = make_printable,
                                pcb_mount = "boss");
            // Protective bottom shroud around the ES1-O2-25-01 sensor (clear of H1/H2 bosses)
            translate([shroud_x0, shroud_y0, shroud_z0])
                cube([shroud_x1 - shroud_x0, shroud_y1 - shroud_y0, side_wall - shroud_z0]);
            // Front closure wall below the PCB across the U-cutout (protects sensor front)
            translate([shroud_x0, shroud_y0, side_wall])
                cube([shroud_x1 - shroud_x0, 1.0, pcb_h - side_wall]);
        }
        // Internal sensor pocket through card floor into shroud (0.20 mm clearance around 11.5 mm body,
        // full height up to PCB underside so the front closure wall has uniform thickness)
        translate([es1_ctr[0] - es1_body[0] / 2 - 0.20,
                   es1_ctr[1] - es1_body[1] / 2 - 0.20,
                   pcb_top - es1_body[2]])
            cube([es1_body[0] + 0.40, es1_body[1] + 0.40, 4.10]);
        // Circular bottom inlet aperture (D = 6.40 mm) flush with the D6.0 mm boss at Z = -1.95
        translate([es1_ctr[0], es1_ctr[1], shroud_z0 - 0.1])
            cylinder(d = es1_boss_d + 0.40, h = es1_boss_h + 0.20, $fn = 48);
        // Plug end-wall cutout for PTCMW-H16B-023 8.25 x 2.40 mm mating shell
        translate([plug_ctr[0] - plug_open[0] / 2,
                   base[1] - plug_wall_depth,
                   plug_z0 + (plug_size[2] - plug_open[1]) / 2])
            cube([plug_open[0], plug_wall_depth + 1.0, plug_open[1]]);
    }
}

module assembly() {
    if (show_shell)
        color([0.72, 0.75, 0.78]) case_base(false);
    color([0.80, 0.83, 0.86]) card_lid();
    card_pcb();
    card_components();
}

if (print_part == "base") {
    case_base(true);
} else if (print_part == "lid") {
    // Ventilated lid, flipped so its outer face rests on the bed at Z = 0.
    mirror([0, 0, 1]) translate([0, 0, -base[2]]) card_lid();
} else {
    assembly();
}
