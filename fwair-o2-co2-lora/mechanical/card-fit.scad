// Fit model for the single-PCB STM32U585/U575 + 915 MHz LoRa + O2 + CO2
// Framework Expansion Card (fwair-o2-co2-lora).
// Dimensions in millimeters.
//
// Key hardware heights & lid reliefs (PCB Z = 3.05..3.85, flat lid Z = 5.30..6.80):
// - U1 STM32U585CIU6 / U575CIU6 (UFQFPN-48, 7.0 x 7.0 x 0.6 mm): 0.85 mm under flat lid.
// - U6 Semtech SX1262 (QFN-24, 4.0 x 4.0 x 0.9 mm): 0.55 mm under flat lid.
// - J2 Hirose U.FL-R-SMT-1 (2.6 x 2.6 x 1.25 mm; mated plug ~2.0 mm, top Z = 5.85 mm):
//   0.80 mm lid relief pocket (0.70 mm roof, 0.25 mm vertical clearance) + pigtail channel
//   to the exposed-end SMA female bulkhead mount (FrameTastic style).
// - J1 Harwin M50-3150542 (2.20 mm, top Z = 6.05 mm):
//   0.95 mm lid relief pocket (0.55 mm roof, 0.20 mm vertical clearance).
// - SW1 Omron B3U-1000P (1.60 mm, top Z = 5.45 mm):
//   0.40 mm lid relief pocket (1.10 mm roof, 0.25 mm vertical clearance) + 2.2 mm pinhole.
// - D2 XL-3210RGBC-YG side-view RGB LED (1.00 mm nom, 1.25 mm max): shines out open Y = 0 end.
//
// Case frame: X = 0..30 (width), Y = 0..32 (Y = 0 exposed end, Y = 32 USB-C end),
// Z = 0..6.8 (Z = 0 card floor, Z = 6.8 bay roof). Main PCB: Z = 3.05..3.85.
use <../../magnetic-charging/design/framework_expansion_card_reference.scad>

base = [30.0, 32.0, 6.8];
side_wall = 1.5;
pcb = [26.0, 30.0, 0.8];
pcb_h = 3.05;
boss_x = 3.7;
boss_y = 10.5;

pcb_x0 = 2.0;
pcb_y0 = 0.0;
pcb_top = pcb_h + pcb[2]; // 3.85 mm
floor_z = side_wall;
lid_z = base[2] - side_wall; // 5.30 mm

hole_pos = [[boss_x, boss_y], [base[0] - boss_x, boss_y]];
hole_d = 2.2;

// 1.0 mm horizontal thermal-relief slots isolating the sensor island from MCU + LoRa PA.
slot_y0 = 12.0;
slot_h = 1.0;
slot_spans = [[3.2, 10.8], [19.2, 26.8]];

// ---- Direct B.Cu ES1-O2-25-01 + F.Cu bottom-entry 1.27 mm SMD header --------
hdr_ctr = [15.00, 10.115];
hdr_size = [6.86, 3.40, 2.20];
pin_row_y = 10.75;
pin_xs = [12.46, 15.00, 17.54];
pin_hole_d = 0.65;
peg_xs = [15.00 - 1.905, 15.00 + 1.905];
peg_hole_d = 0.70;

es1_ctr = [15.00, 6.75];
es1_body = [11.5, 11.5, 4.8];
es1_tabs = [12.5, 5.0, 0.9];
es1_tab_z = 1.5;
es1_boss_d = 6.0;
es1_boss_h = 1.0;
es1_mem_d = 5.0;
es1_bottom_z = pcb_h - es1_body[2] - es1_boss_h; // -2.75 mm

shroud_x0 = 8.05;
shroud_x1 = 21.95;
shroud_y0 = 0.00;
shroud_y1 = 13.70;
shroud_z0 = es1_bottom_z; // -2.75 mm

// ---- Sensors on sensor island F.Cu ------------------------------------------
stcc4_ctr = [5.00, 2.90];
stcc4_size = [3.0, 4.0, 1.2];
sht40_ctr = [5.00, 6.80];
sht40_size = [1.5, 1.5, 0.5];

vent_ctr = [5.00, 5.00];
vent_cols = 3;
vent_rows = 3;
vent_pitch = 2.0;
vent_d = 1.4;

// ---- RGB LED D2, BOOT0 switch SW1, U.FL J2, and exposed-end SMA mount -------
d2_ctr = [15.00, 0.95];
d2_size = [3.20, 1.50, 1.25];

sw1_ctr = [22.20, 28.20];     // KiCad (147.20, 128.80)
sw1_size = [3.00, 2.50, 1.60];
sw1_hole_d = 2.2;

ufl_ctr = [4.35, 21.00];      // KiCad (129.35, 136.00)
ufl_size = [3.00, 3.00, 2.00]; // mated IPEX MHF-I height ~2.0 mm

// External 915 MHz SMA female bulkhead tab at exposed Y = 0 right corner (clear of D2 & STCC4)
sma_ctr_x = 25.80;
sma_ctr_z = 3.40;
sma_hole_d = 6.50;            // 1/4-36 SMA bulkhead thread clearance
sma_flange_w = 8.40;
sma_flange_t = 2.20;
sma_gap = 6.0; // space outside the PCB edge for the cable termination
sma_front = -sma_gap - sma_flange_t;

top_parts = [
    ["U1 STM32U585CIU6", [23.60, 19.45], [7.0, 7.0, 0.6]],
    ["U6 SX1262",        [12.75, 17.00], [4.0, 4.0, 0.9]],
    ["Y1 32MHz TCXO",    [17.55, 14.65], [2.0, 1.6, 0.8]],
    ["U7 PE4259",        [4.45,  15.30], [2.1, 2.0, 1.0]],
    ["U2 AP2112K-3.3",   [6.40,  25.80], [2.9, 2.8, 1.3]],
    ["D1 TPD2EUSB30",    [15.00, 20.60], [1.2, 0.8, 0.5]],
    ["C7 0603 10uF",     [6.10,  28.55], [1.6, 0.8, 0.9]],
    ["U5 TLV2333",       [24.20, 6.30],  [3.0, 3.0, 1.1]],
];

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

// ---- Height budget ----------------------------------------------------------
echo(card_upper_mm = base);
echo(total_height_mm = base[2] - shroud_z0);
echo(below_card_floor_mm = -shroud_z0);
echo(pcb_to_lid_mm = lid_z - pcb_top);
echo(stm32u5_top_to_lid_mm = lid_z - (pcb_top + 0.6));
echo(sx1262_top_to_lid_mm = lid_z - (pcb_top + 0.9));
echo(ufl_mated_top_z_mm = pcb_top + ufl_size[2]);
echo(lid_wall_over_ufl_mm = base[2] - (lid_z + 0.80));
echo(sw1_top_z_mm = pcb_top + sw1_size[2]);
echo(lid_wall_over_sw1_mm = base[2] - (lid_z + 0.40));
echo(socket_top_z_mm = pcb_top + hdr_size[2]);
echo(lid_wall_over_socket_mm = base[2] - (lid_z + 0.95));

// ---- Card parts -------------------------------------------------------------
module card_lid() {
    difference() {
        expansion_card_lid();
        // 3x3 CO2/RH vent grille over STCC4 and SHT40
        for (r = [0 : vent_rows - 1], c = [0 : vent_cols - 1])
            translate([
                vent_ctr[0] + (c - (vent_cols - 1) / 2) * vent_pitch,
                vent_ctr[1] + (r - (vent_rows - 1) / 2) * vent_pitch,
                lid_z - 0.1
            ])
                cylinder(d = vent_d, h = side_wall + 0.2, $fn = 24);
        // 0.40 mm relief pocket over PTCMW-H16B-023 rear housing
        translate([plug_rear_ctr[0] - 4.5, plug_rear_ctr[1] - 2.0, lid_z - 0.1])
            cube([9.0, 4.0, 0.5]);
        // 0.95 mm relief pocket over J1 Harwin M50-3150542 (0.20 mm clearance, 0.55 mm roof)
        translate([hdr_ctr[0] - hdr_size[0] / 2 - 0.35,
                   hdr_ctr[1] - hdr_size[1] / 2 - 0.35,
                   lid_z - 0.1])
            cube([hdr_size[0] + 0.70, hdr_size[1] + 0.70, 1.05]);
        // 0.80 mm relief pocket over J2 mated U.FL plug + shallow coax routing slot toward exposed end
        translate([ufl_ctr[0] - ufl_size[0] / 2 - 0.60,
                   ufl_ctr[1] - ufl_size[1] / 2 - 0.60,
                   lid_z - 0.1])
            cube([ufl_size[0] + 1.20, ufl_size[1] + 1.20, 0.90]);
        translate([ufl_ctr[0] - 1.1, 1.0, lid_z - 0.1])
            cube([2.2, ufl_ctr[1] - 1.0, 0.50]);
        // 0.40 mm relief pocket + pinhole over BOOT0 switch SW1 (0.25 mm clearance, 1.10 mm roof)
        translate([sw1_ctr[0] - sw1_size[0] / 2 - 0.35,
                   sw1_ctr[1] - sw1_size[1] / 2 - 0.35,
                   lid_z - 0.1])
            cube([sw1_size[0] + 0.70, sw1_size[1] + 0.70, 0.50]);
        translate([sw1_ctr[0], sw1_ctr[1], lid_z - 0.1])
            cylinder(d = sw1_hole_d, h = side_wall + 0.2, $fn = 24);
    }
}

module card_pcb() {
    color([0.06, 0.31, 0.23])
        union() {
            difference() {
                translate([pcb_x0, pcb_y0, pcb_h]) cube(pcb);
                translate([plug_ctr[0] - plug_notch[0] / 2, pcb[1] - plug_notch[1], pcb_h - 0.1])
                    cube([plug_notch[0], plug_notch[1] + 0.2, pcb[2] + 0.2]);
                for (h = hole_pos)
                    translate([h[0], h[1], pcb_h - 0.1])
                        cylinder(d = hole_d, h = pcb[2] + 0.2, $fn = 32);
                for (px = pin_xs)
                    translate([px, pin_row_y, pcb_h - 0.1])
                        cylinder(d = pin_hole_d, h = pcb[2] + 0.2, $fn = 20);
                for (px = peg_xs)
                    translate([px, hdr_ctr[1], pcb_h - 0.1])
                        cylinder(d = peg_hole_d, h = pcb[2] + 0.2, $fn = 20);
                for (s = slot_spans)
                    translate([s[0] + slot_h / 2, slot_y0 + slot_h / 2, pcb_h - 0.1])
                        hull() {
                            cylinder(d = slot_h, h = pcb[2] + 0.2, $fn = 24);
                            translate([s[1] - s[0] - slot_h, 0, 0])
                                cylinder(d = slot_h, h = pcb[2] + 0.2, $fn = 24);
                        }
            }
            translate([plug_ctr[0] - plug_tongue[0] / 2, pcb[1] - plug_notch[1], pcb_h])
                cube([plug_tongue[0], plug_tongue[1], pcb[2]]);
        }
}

module o2_socket_and_sensor() {
    color([0.12, 0.12, 0.14])
        translate([hdr_ctr[0] - hdr_size[0] / 2, hdr_ctr[1] - hdr_size[1] / 2, pcb_top])
            cube(hdr_size);

    color([0.18, 0.51, 0.35]) {
        translate([es1_ctr[0] - es1_body[0] / 2, es1_ctr[1] - es1_body[1] / 2, pcb_h - es1_body[2]])
            cube(es1_body);
        translate([es1_ctr[0] - es1_tabs[0] / 2, es1_ctr[1] - es1_tabs[1] / 2, pcb_h - es1_tab_z - es1_tabs[2]])
            cube(es1_tabs);
        translate([es1_ctr[0], es1_ctr[1], es1_bottom_z])
            cylinder(d = es1_boss_d, h = es1_boss_h, $fn = 36);
    }
    color([0.95, 0.95, 0.93])
        translate([es1_ctr[0], es1_ctr[1], es1_bottom_z - 0.02])
            cylinder(d = es1_mem_d, h = 0.04, $fn = 36);
}

module card_components() {
    color([0.73, 0.75, 0.78])
        translate([stcc4_ctr[0] - stcc4_size[0] / 2, stcc4_ctr[1] - stcc4_size[1] / 2, pcb_top])
            cube(stcc4_size);
    color([0.90, 0.90, 0.87])
        translate([sht40_ctr[0] - sht40_size[0] / 2, sht40_ctr[1] - sht40_size[1] / 2, pcb_top])
            cube(sht40_size);
    color([0.96, 0.96, 0.94])
        translate([d2_ctr[0] - d2_size[0] / 2, d2_ctr[1] - d2_size[1] / 2, pcb_top])
            cube(d2_size);
    color([0.22, 0.22, 0.25])
        translate([sw1_ctr[0] - sw1_size[0] / 2, sw1_ctr[1] - sw1_size[1] / 2, pcb_top])
            cube(sw1_size);
    // Hirose U.FL + mated plug envelope
    color([0.85, 0.72, 0.25])
        translate([ufl_ctr[0] - ufl_size[0] / 2, ufl_ctr[1] - ufl_size[1] / 2, pcb_top])
            cube(ufl_size);
    color([0.16, 0.17, 0.19])
        for (p = top_parts)
            translate([p[1][0] - p[2][0] / 2, p[1][1] - p[2][1] / 2, pcb_top])
                cube(p[2]);
    color([0.73, 0.75, 0.78])
        translate([plug_ctr[0] - plug_size[0] / 2, plug_ctr[1] - plug_size[1] / 2, plug_z0])
            cube(plug_size);
    color([0.10, 0.10, 0.12])
        translate([plug_rear_ctr[0] - plug_rear_size[0] / 2, plug_rear_ctr[1] - plug_rear_size[1] / 2, plug_rear_z0])
            cube(plug_rear_size);
    o2_socket_and_sensor();
}

print_part = ""; // [assembly, base, lid]
show_shell = true;

module case_base(make_printable) {
    difference() {
        union() {
            expansion_card_base(open_end = true, make_printable = make_printable, pcb_mount = "boss");
            // Bottom protective shroud around ES1-O2-25-01
            translate([shroud_x0, shroud_y0, shroud_z0])
                cube([shroud_x1 - shroud_x0, shroud_y1 - shroud_y0, side_wall - shroud_z0]);
            translate([shroud_x0, shroud_y0, side_wall])
                cube([shroud_x1 - shroud_x0, 1.0, pcb_h - side_wall]);
            // The rear of the bulkhead must clear the PCB and lid at Y=0.
            translate([sma_ctr_x - sma_flange_w / 2, sma_front, 0])
                cube([sma_flange_w, sma_flange_t, base[2]]);
            translate([base[0] - side_wall, -sma_gap - 0.5, 0])
                cube([side_wall, sma_gap + 2.0, floor_z]);
            translate([base[0] - 0.9, -sma_gap - 0.5, 0])
                cube([0.9, sma_gap + 0.5, base[2]]);
        }
        // Internal O2 sensor pocket
        translate([es1_ctr[0] - es1_body[0] / 2 - 0.20,
                   es1_ctr[1] - es1_body[1] / 2 - 0.20,
                   pcb_h - es1_body[2] - 0.15])
            cube([es1_body[0] + 0.40, es1_body[1] + 0.40, 5.05]);
        translate([es1_ctr[0] - es1_tabs[0] / 2 - 0.20,
                   es1_ctr[1] - es1_tabs[1] / 2 - 0.20,
                   pcb_h - es1_tab_z - es1_tabs[2] - 0.30])
            cube([es1_tabs[0] + 0.40, es1_tabs[1] + 0.40, 4.90]);
        translate([es1_ctr[0], es1_ctr[1], shroud_z0 - 0.1])
            cylinder(d = es1_boss_d + 0.40, h = es1_boss_h + 0.20, $fn = 48);
        // SMA female bulkhead clearance hole (1/4-36 thread)
        translate([sma_ctr_x, sma_front - 0.2, sma_ctr_z])
            rotate([-90, 0, 0])
                cylinder(d = sma_hole_d, h = sma_flange_t + 2.0, $fn = 40);
        // USB-C plug opening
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
    mirror([0, 0, 1]) translate([0, 0, -base[2]]) card_lid();
} else {
    assembly();
}
