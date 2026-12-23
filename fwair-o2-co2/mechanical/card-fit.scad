// Fit model for the Framework O2 and CO2 expansion card (rev A).
// Dimensions in millimeters. Uses the Framework reference card body:
// 30 x 32 x 6.8 mm card with a 26 x 30 x 0.8 mm PCB.
//
// Case frame: X = 0..30 (width), Y = 0..32 (Y = 0 is the exposed end,
// Y = 32 is the USB-C plug end), Z = 0..6.8 (Z = 0 floor, Z = 6.8 lid top).
// The PCB occupies X = 2..28, Y = 0..30, Z = 3.05..3.85. F.Cu faces the lid.
use <../../magnetic-charging/design/framework_expansion_card_reference.scad>

// Framework reference dimensions. "use" does not import variables, so repeat
// the values that the reference file uses.
base = [30.0, 32.0, 6.8];
side_wall = 1.5;
pcb = [26.0, 30.0, 0.8];
pcb_h = 3.05;
boss_x = 3.7;
boss_y = 10.5;

// ---- Card and board ---------------------------------------------------------
pcb_x0 = 2.0;
pcb_y0 = 0.0;
pcb_top = pcb_h + pcb[2];
floor_z = side_wall;
lid_z = base[2] - side_wall;

// Framework mounting holes (case frame), M2.
hole_pos = [[boss_x, boss_y], [base[0] - boss_x, boss_y]];
hole_d = 2.2;

// ---- Sensors on the PCB top face -------------------------------------------
// STCC4: 4.0 x 3.0 x 1.2 mm metal-cap LGA. SHT40: 1.5 x 1.5 x 0.5 mm DFN.
stcc4_ctr = [15.0, 6.2];
stcc4_size = [4.0, 3.0, 1.2];
sht40_ctr = [15.0, 9.6];
sht40_size = [1.5, 1.5, 0.5];

// Vent grille in the lid above both sensing openings.
vent_ctr = [15.0, 7.4];
vent_cols = 3;
vent_rows = 4;
vent_pitch = 2.0;
vent_d = 1.4;

// 1.0 mm thermal-relief slots through the PCB between the sensors and the MCU.
slot_y0 = 12.0;
slot_h = 1.0;
slot_spans = [[3.2, 10.8], [19.2, 26.8]];

// Reused fwair card Rev A MCU block and the new O2 analog front-end (top side).
// Each entry is [label, center XY, size XYZ].
top_parts = [
    ["U1 RP2354A", [23.6, 23.32], [7.0, 7.0, 0.9]],
    ["Y1 crystal", [16.8, 21.0], [3.2, 2.5, 0.8]],
    ["U2 LDO", [6.2, 25.6], [2.9, 2.8, 1.2]],
    ["D1 ESD", [11.9, 24.1], [2.9, 2.8, 1.2]],
    ["D2 LED", [4.8, 22.7], [1.6, 0.8, 0.8]],
    ["U5 O2 AFE", [20.2, 9.7], [3.0, 3.0, 1.1]],
];

// USB-C plug at the insertion end (case frame). The Molex 1054440001 drawing
// gives an 8.25 x 2.40 mm shell, 6.84 mm long, and 9.18 mm from the mating
// face to the rear. The footprint (KiCad 140.0, 129.0) puts the PCB edge at
// case Y = 30.0, so the shell runs from Y = 28.38 to 35.22 and stands 3.2 mm
// past the 32 mm card body. The shell is centred on the board mid-plane, so it
// spans Z = 2.25 to 4.65. The stock base has a round-ended plug slot 8.49 mm
// wide and 2.63 mm tall, centred at Z = 3.515: at the top of this shell it
// leaves only 7.19 mm of width, so it cuts 1 mm into the shell corners. The
// base view cuts a rectangular 8.3 x 2.5 mm opening through that end wall.
plug_ctr = [15.0, 31.8];
plug_size = [8.25, 6.84, 2.40];
plug_z0 = 2.25;
plug_open = [8.3, 2.5];
plug_wall_depth = 1.7; // from the outer face to just inside the end wall

// J1: four solder pads for the O2 pod cable at the exposed end.
o2_pads_x = [6.0, 8.0, 10.0, 12.0];
o2_pad_y = 3.0;
o2_pad_size = [1.2, 2.5];

// ---- O2 cell and pod (the cell is outside the card) ------------------------
// EC Sense ES1-O2-25-01: 11.5 x 11.5 x 5.8 mm body, 12.5 mm across the side
// tabs, 3.5 mm pins at 2.54 mm pitch.
es1_size = [11.5, 11.5, 5.8];
es1_tab_size = [12.5, 4.0, 3.0];
es1_pin_length = 3.5;

// Reference envelope for the external pod. Not a print-ready design.
pod_ctr = [44.0, 6.0];
pod_size = [16.5, 16.5, 12.0];
pod_floor = 1.0;
pod_pcb = 0.8;
pod_cell_z = pod_floor + pod_pcb + es1_pin_length;

// ---- Height budget (echoed for the plan) -----------------------------------
echo(card_mm = base);
echo(pcb_mm = pcb);
echo(interior_height_mm = lid_z - floor_z);
echo(pcb_to_lid_mm = lid_z - pcb_top);
echo(pcb_to_floor_mm = pcb_h - floor_z);
echo(stcc4_top_to_lid_mm = lid_z - (pcb_top + stcc4_size[2]));
echo(sht40_top_to_lid_mm = lid_z - (pcb_top + sht40_size[2]));
echo(rp2354a_top_to_lid_mm = lid_z - (pcb_top + 0.9));
echo(es1_body_mm = es1_size[2]);
echo(es1_pins_mm = es1_pin_length);
echo(es1_overall_mm = es1_size[2] + es1_pin_length);
echo(es1_over_card_mm = es1_size[2] + es1_pin_length - base[2]);
echo(es1_over_interior_mm = es1_size[2] + es1_pin_length - (lid_z - floor_z));
echo(es1_floor_seated_top_mm = floor_z + es1_size[2]);

// ---- Card parts -------------------------------------------------------------
module card_lid() {
    difference() {
        expansion_card_lid();
        for (r = [0 : vent_rows - 1], c = [0 : vent_cols - 1])
            translate([
                vent_ctr[0] + (c - (vent_cols - 1) / 2) * vent_pitch,
                vent_ctr[1] + (r - (vent_rows - 1) / 2) * vent_pitch,
                lid_z - 0.1
            ])
                cylinder(d = vent_d, h = side_wall + 0.2, $fn = 24);
    }
}

module card_pcb() {
    color([0.06, 0.31, 0.23])
        difference() {
            translate([pcb_x0, pcb_y0, pcb_h]) cube(pcb);
            for (h = hole_pos)
                translate([h[0], h[1], pcb_h - 0.1])
                    cylinder(d = hole_d, h = pcb[2] + 0.2, $fn = 32);
            // Round ends: the fab routes the slot with a cutter, so the
            // corners come back round. A 0.5 mm radius keeps the 1.0 mm width.
            for (s = slot_spans)
                translate([s[0] + slot_h / 2, slot_y0 + slot_h / 2,
                           pcb_h - 0.1])
                    hull() {
                        cylinder(d = slot_h, h = pcb[2] + 0.2, $fn = 24);
                        translate([s[1] - s[0] - slot_h, 0, 0])
                            cylinder(d = slot_h, h = pcb[2] + 0.2, $fn = 24);
                    }
        }

    // J1 O2 cable pads.
    color([0.86, 0.63, 0.24])
        for (x = o2_pads_x)
            translate([x - o2_pad_size[0] / 2, o2_pad_y - o2_pad_size[1] / 2, pcb_top])
                cube([o2_pad_size[0], o2_pad_size[1], 0.05]);
}

module card_components() {
    // CO2 and humidity/temperature sensors.
    color([0.73, 0.75, 0.78])
        translate([stcc4_ctr[0] - stcc4_size[0] / 2, stcc4_ctr[1] - stcc4_size[1] / 2, pcb_top])
            cube(stcc4_size);
    color([0.90, 0.90, 0.87])
        translate([sht40_ctr[0] - sht40_size[0] / 2, sht40_ctr[1] - sht40_size[1] / 2, pcb_top])
            cube(sht40_size);

    // MCU block and O2 analog front-end envelopes.
    color([0.16, 0.17, 0.19])
        for (p = top_parts)
            translate([p[1][0] - p[2][0] / 2, p[1][1] - p[2][1] / 2, pcb_top])
                cube(p[2]);

    // USB-C plug.
    color([0.73, 0.75, 0.78])
        translate([plug_ctr[0] - plug_size[0] / 2, plug_ctr[1] - plug_size[1] / 2, plug_z0])
            cube(plug_size);
}

module wire_path(points, r = 0.35) {
    for (i = [0 : len(points) - 2])
        hull() {
            translate(points[i]) sphere(r = r, $fn = 12);
            translate(points[i + 1]) sphere(r = r, $fn = 12);
        }
}

module o2_pod() {
    color([0.55, 0.59, 0.64])
        translate([pod_ctr[0] - pod_size[0] / 2, pod_ctr[1] - pod_size[1] / 2, 0])
            difference() {
                cube(pod_size);
                // Gas inlet in the pod roof, centered over the cell.
                translate([pod_size[0] / 2 - 3, pod_size[1] / 2, pod_size[2] - 0.9 - 0.1])
                    cylinder(d = 6.0, h = 1.1, $fn = 32);
                // Cable port on the card-facing side.
                translate([-0.1, pod_size[1] / 2 - 2.0, pod_size[2] / 2 - 2.0])
                    cube([2.0, 4.0, 4.0]);
            }
    // Pod carrier PCB and the ES1 cell envelope.
    color([0.06, 0.31, 0.23])
        translate([pod_ctr[0] - 7.5, pod_ctr[1] - 7.5, pod_floor]) cube([15, 15, pod_pcb]);
    color([0.18, 0.51, 0.35]) {
        translate([pod_ctr[0] - es1_size[0] / 2, pod_ctr[1] - es1_size[1] / 2, pod_cell_z])
            cube(es1_size);
        translate([pod_ctr[0] - es1_tab_size[0] / 2, pod_ctr[1] - es1_tab_size[1] / 2, pod_cell_z])
            cube(es1_tab_size);
    }
}

module o2_cable() {
    color([0.20, 0.20, 0.22])
        for (i = [0 : len(o2_pads_x) - 1])
            wire_path([
                [o2_pads_x[i], o2_pad_y, pcb_top + 0.1],
                [o2_pads_x[i], -5.0, 1.2],
                [12.0 + i, -11.0, 0.5],
                [30.0, -11.0 + i * 0.8, 0.5],
                [pod_ctr[0] - pod_size[0] / 2 - 0.5, pod_ctr[1] - 1.5 + i, pod_size[2] / 2]
            ]);
}

// ---- Views ------------------------------------------------------------------
print_part = ""; // [assembly, base, lid]
show_shell = true;

// Stock Framework reference base, opened at the exposed end, with the plug
// end wall cut to clear the 8.25 x 2.40 mm shell.
module case_base(make_printable) {
    difference() {
        expansion_card_base(open_end = true, make_printable = make_printable,
                            pcb_mount = "boss");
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
    o2_cable();
    o2_pod();
}

if (print_part == "base") {
    case_base(true);
} else if (print_part == "lid") {
    // Ventilated lid, flipped so its outer face rests on the bed at Z = 0.
    mirror([0, 0, 1]) translate([0, 0, -base[2]]) card_lid();
} else {
    assembly();
}
