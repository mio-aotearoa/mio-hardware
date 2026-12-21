// MagSafe Expansion Card fit-check, Rev 0.4
// Printable mechanical study using Framework's 2021 OpenSCAD card shell.
// Donor-board sizes below are photo-estimate study values, not caliper
// measurements. Replace them after the measurement checklist is filled in.

base = [30.0, 32.0, 6.8];
side_wall = 1.5;
pcb_h = 3.05;
pcb_thickness = 0.8;
pcb_width = 26.0;
usb_c_r = 1.315;
usb_c_w = 5.86 + usb_c_r * 2;
usb_c_h = 2.2;
boss_x = 3.7;
hole_d = 2.2;

use <framework_expansion_card_reference.scad>

// export_part: assembly, print_plate, base, lid, dummy_pcb, dummy_donor,
// base_print, lid_print, dummy_pcb_print, dummy_donor_print
export_part = "assembly";
explode_lid = 4.0;
// assembly_candidate: flex_tail, rigid_tongue
assembly_candidate = "flex_tail";

// Allow the full flange-to-rear photo projection while keeping the
// laptop-side rails, plug and PCB datums. The exposed end grows forward.
donor_board_width = 25.0;
donor_board_depth = 17.0;
donor_board_thickness = 3.3;
front_extension = 5.0;
// Midpoints of the remeasured estimates. Use 16.3 for the earlier spacing
// when printing a comparison gauge. Check the flange before using screws.
donor_hole_spacing = 13.25;
donor_hole_d = 2.7;
// The donor proxy sits on a raised seat, so it stays centred in the cavity
// and has 0.25 mm to the lid above.
donor_seat_height = 0.25;
// Generous trial opening. Photo pin-slot is ~14.3 mm, but plug size and
// face height are still unmeasured, so the fit-check stays oversized.
port_opening_width = 20.0;
port_opening_height = 5.2;
front_gap = 0.20;
pcb_gap_after_donor = 0.40;
interconnect_width = 14.0;  // Flex coupon outline width.
interconnect_row_spacing = 5.0;
interconnect_end_margin = 2.0;
interconnect_proxy_thickness = 0.20;
rigid_tongue_width = 13.7;
rigid_tongue_trial_overlap = 1.3;
j1_donor_edge_offset = 2.2;
// Corner notches at the USB-C end clear the shell latch ribs.
// The ribs reach 0.5 mm inward over about y = 27.0-30.5 mm.
pcb_notch_depth = 0.8;
pcb_notch_y = 26.5;

cavity_floor = side_wall;
cavity_ceiling = base[2] - side_wall;
cavity_height = cavity_ceiling - cavity_floor;
front_y = -front_extension;
donor_y = front_y + side_wall + front_gap;
pcb_y = donor_y + donor_board_depth + pcb_gap_after_donor;
pcb_length = (base[1] - side_wall) - pcb_y;
j1_card_y = pcb_y + j1_donor_edge_offset;
pcb_x = (base[0] - pcb_width) / 2;
donor_x = (base[0] - donor_board_width) / 2;
donor_z = cavity_floor + donor_seat_height;
// Stock Framework bosses at y=10.5 fall inside this donor bay.
pcb_boss_y = pcb_y + 3.0;
donor_hole_y = donor_y + 2.5;
// Provisional locating posts for the dummy donor. Caliper the flange
// before settling the post spacing, hole dimensions, and fasteners.
donor_post_d = donor_hole_d - 0.2;
donor_pilot_d = 1.5;
donor_pilot_bottom = 0.8;
// Posts run from the cavity floor through the donor board thickness, so the
// donor board can slide over them and be retained by screws from above.
donor_post_height = donor_z + donor_board_thickness - cavity_floor;
// The lid gets two pockets for the screw heads. Donor top is at 5.05 mm and
// the pocket ceiling is at 6.2 mm, so heads up to 1.1 mm tall fit.
lid_underside = base[2] - side_wall;
screw_head_clearance_d = 4.2;
screw_head_clearance_depth = 0.9;
// Simple front bezel frame around the trial opening. It is a study proxy,
// not a finished latch or fastener design.
bezel_margin = 1.5;
bezel_depth = 1.0;

module oval_cutout(width, height, depth) {
    hull() {
        translate([-(width - height) / 2, 0, 0])
            rotate([-90, 0, 0]) cylinder(d=height, h=depth, $fn=48);
        translate([(width - height) / 2, 0, 0])
            rotate([-90, 0, 0]) cylinder(d=height, h=depth, $fn=48);
    }
}

module relocated_pcb_bosses() {
    boss_radius = 2.3;
    for (x = [boss_x, base[0] - boss_x])
        translate([x, pcb_boss_y, 0])
            boss(boss_radius, false, true);
}

module donor_seat() {
    translate([donor_x, donor_y, cavity_floor])
        cube([donor_board_width, donor_board_depth, donor_seat_height]);
}

module donor_mounting_posts() {
    for (x = [base[0] / 2 - donor_hole_spacing / 2,
              base[0] / 2 + donor_hole_spacing / 2])
        translate([x, donor_hole_y, cavity_floor])
            cylinder(d=donor_post_d, h=donor_post_height, $fn=32);
}

module front_bezel() {
    bw = min(port_opening_width + bezel_margin * 2, base[0]);
    bh = min(port_opening_height + bezel_margin * 2, base[2]);
    // Extend slightly into the front wall to avoid a coplanar shared face.
    bd = bezel_depth + 0.1;
    difference() {
        translate([base[0] / 2 - bw / 2, front_y - bezel_depth,
                  base[2] / 2 - bh / 2])
            cube([bw, bd, bh]);
        translate([base[0] / 2 - port_opening_width / 2, front_y - bezel_depth - 0.1,
                  base[2] / 2 - port_opening_height / 2])
            cube([port_opening_width, bd + 0.2, port_opening_height]);
    }
}

module fit_check_base() {
    difference() {
        union() {
            difference() {
                union() {
                    expansion_card_base(open_end=false, make_printable=true, pcb_mount="");
                    if (front_extension > 0)
                        translate([0, front_y, 0])
                            cube([base[0], front_extension + 0.1, base[2]]);
                }

                if (front_extension > 0)
                    translate([side_wall, front_y + side_wall, cavity_floor])
                        cube([base[0] - 2 * side_wall, front_extension + 0.1, base[2]]);

                translate([base[0] / 2, front_y - 0.2, base[2] / 2])
                    oval_cutout(port_opening_width, port_opening_height, side_wall + 0.6);
            }

            relocated_pcb_bosses();
            donor_seat();
            donor_mounting_posts();
            front_bezel();
        }

        // Blind screw pilots through the posts, seat, and base floor.
        for (x = [base[0] / 2 - donor_hole_spacing / 2,
                  base[0] / 2 + donor_hole_spacing / 2])
            translate([x, donor_hole_y, donor_pilot_bottom])
                cylinder(d=donor_pilot_d,
                         h=donor_z + donor_board_thickness - donor_pilot_bottom,
                         $fn=24);
    }
}

module fit_check_lid() {
    difference() {
        union() {
            expansion_card_lid();
            if (front_extension > 0)
                translate([side_wall + 0.25, front_y + side_wall + 0.25, lid_underside])
                    cube([base[0] - 2 * side_wall - 0.5, front_extension + 0.1, side_wall]);
        }
        // Clearance pockets for the donor retaining screw heads.
        for (x = [base[0] / 2 - donor_hole_spacing / 2,
                  base[0] / 2 + donor_hole_spacing / 2])
            translate([x, donor_hole_y, lid_underside - 0.1])
                cylinder(d=screw_head_clearance_d,
                         h=screw_head_clearance_depth + 0.1, $fn=32);
    }
}

module dummy_pcb() {
    difference() {
        translate([pcb_x, pcb_y, pcb_h])
            cube([pcb_width, pcb_length, pcb_thickness]);

        for (x = [boss_x, base[0] - boss_x])
            translate([x, pcb_boss_y, pcb_h - 0.1])
                cylinder(d=hole_d, h=pcb_thickness + 0.2, $fn=32);

        // Corner notches at the USB-C end clear the shell latch ribs.
        for (x = [pcb_x, pcb_x + pcb_width - pcb_notch_depth])
            translate([x, pcb_notch_y, pcb_h - 0.1])
                cube([pcb_notch_depth, pcb_y + pcb_length - pcb_notch_y + 0.1,
                      pcb_thickness + 0.2]);
    }
}

module dummy_donor() {
    difference() {
        union() {
            translate([donor_x, donor_y, donor_z])
                cube([donor_board_width, donor_board_depth, donor_board_thickness]);

            // Receptacle nose sized from the unofficial 14.2 x 3.3 mm listing.
            translate([
                base[0] / 2,
                donor_y + 1.0,
                base[2] / 2
            ])
                rotate([90, 0, 0])
                    hull() {
                        translate([-(14.2 - 3.3) / 2, 0, 0])
                            cylinder(d=3.3, h=donor_y - front_y + 1.4, $fn=40);
                        translate([(14.2 - 3.3) / 2, 0, 0])
                            cylinder(d=3.3, h=donor_y - front_y + 1.4, $fn=40);
                    }

        }

        for (x = [base[0] / 2 - donor_hole_spacing / 2, base[0] / 2 + donor_hole_spacing / 2])
            translate([x, donor_hole_y, donor_z - 0.1])
                cylinder(d=donor_hole_d, h=donor_board_thickness + 0.2, $fn=24);
    }
}

module interconnect_proxy() {
    // Coupon envelope with one pad row over the donor and the other at J1.
    donor_row_y = j1_card_y - interconnect_row_spacing;
    hull() {
        translate([
            base[0] / 2 - interconnect_width / 2,
            donor_row_y - interconnect_end_margin,
            donor_z + donor_board_thickness
        ])
            cube([interconnect_width, interconnect_end_margin, interconnect_proxy_thickness]);
        translate([
            base[0] / 2 - interconnect_width / 2,
            j1_card_y,
            pcb_h + pcb_thickness
        ])
            cube([interconnect_width, interconnect_end_margin, interconnect_proxy_thickness]);
    }
}

module rigid_tongue_proxy() {
    donor_rear_y = donor_y + donor_board_depth;
    tongue_y = donor_rear_y - rigid_tongue_trial_overlap;
    translate([base[0] / 2 - rigid_tongue_width / 2, tongue_y, pcb_h])
        cube([rigid_tongue_width, pcb_y - tongue_y + 0.1, pcb_thickness]);
}

module assembly() {
    rotate([-90, 0, 0]) translate([0, -base[1], 0]) {
        color([0.70, 0.73, 0.78, 0.35]) fit_check_base();
        translate([0, 0, explode_lid])
            color([0.72, 0.75, 0.80, 0.80]) fit_check_lid();
        color([0.12, 0.48, 0.30]) dummy_pcb();
        if (assembly_candidate == "rigid_tongue") {
            color([0.79, 0.43, 0.14, 0.35]) dummy_donor();
            color([0.12, 0.48, 0.30]) rigid_tongue_proxy();
            // Red shows the donor volume the rigid PCB needs to clear.
            color([0.85, 0.15, 0.10]) intersection() {
                rigid_tongue_proxy();
                dummy_donor();
            }
        } else {
            color([0.79, 0.43, 0.14, 0.85]) dummy_donor();
            color([0.85, 0.72, 0.20]) interconnect_proxy();
        }
    }
}

module dummy_pcb_print() {
    translate([-pcb_x, -pcb_y, -pcb_h]) dummy_pcb();
}

module dummy_donor_print() {
    translate([-donor_x, -front_y + 0.40, -donor_z]) dummy_donor();
}

module lid_print() {
    translate([-1.75, 32.0, 6.8]) rotate([180, 0, 0]) fit_check_lid();
}

module print_plate() {
    rotate([-90, 0, 0]) translate([0, -base[1], 0])
        fit_check_base();

    translate([36, 0, 0])
        lid_print();

    translate([0, 38 + front_extension, 0])
        dummy_pcb_print();

    translate([36, 42 + front_extension, 0])
        dummy_donor_print();
}

echo(str("Rev 0.4 donor ", donor_board_width, " x ", donor_board_depth, " x ", donor_board_thickness));
echo(str("Body length ", base[1] + front_extension,
          ", with bezel ", base[1] + front_extension + bezel_depth));
echo(str("J1 card y=", j1_card_y,
          ", board overhead=", lid_underside - pcb_h - pcb_thickness));
echo(str("PCB ", pcb_width, " x ", pcb_length, " starting at y=", pcb_y));
echo(str("relocated bosses y=", pcb_boss_y));
echo(str("donor posts at y=", donor_hole_y, " spacing=", donor_hole_spacing,
          " pilot=", donor_pilot_d));
echo(str("donor seat top z=", cavity_floor + donor_seat_height,
          " donor top z=", donor_z + donor_board_thickness));
echo(str("lid screw pockets d=", screw_head_clearance_d,
          " depth=", screw_head_clearance_depth));
echo(str("PCB notches ", pcb_notch_depth, " x ",
          pcb_y + pcb_length - pcb_notch_y, " from y=", pcb_notch_y));
echo(str("opening ", port_opening_width, " x ", port_opening_height));
echo(str("bezel ", min(port_opening_width + bezel_margin * 2, base[0]), " x ",
          min(port_opening_height + bezel_margin * 2, base[2])));

if (export_part == "base")
    fit_check_base();
else if (export_part == "lid")
    fit_check_lid();
else if (export_part == "dummy_pcb")
    dummy_pcb();
else if (export_part == "dummy_donor")
    dummy_donor();
else if (export_part == "base_print")
    rotate([-90, 0, 0]) translate([0, -base[1], 0]) fit_check_base();
else if (export_part == "lid_print")
    lid_print();
else if (export_part == "dummy_pcb_print")
    dummy_pcb_print();
else if (export_part == "dummy_donor_print")
    dummy_donor_print();
else if (export_part == "print_plate")
    print_plate();
else
    assembly();
