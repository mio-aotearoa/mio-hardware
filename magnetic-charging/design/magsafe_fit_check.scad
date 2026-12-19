// MagSafe Expansion Card fit-check, Rev 0.3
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

// Photo-estimate study envelope. Body width ~24.8 mm, body depth >=10.4 mm.
// 12.0 mm adds about 15% to the foreshortened depth. Thickness is still the
// unofficial 3.3 mm receptacle figure. Face width ~28 mm would not fit in
// the 27 mm cavity; that remains a caliper check.
donor_board_width = 25.0;
donor_board_depth = 12.0;
donor_board_thickness = 3.3;
donor_hole_spacing = 16.3;
donor_hole_d = 3.0;
donor_clearance = 0.20;
// Generous trial opening. Photo pin-slot is ~14.3 mm, but plug size and
// face height are still unmeasured, so the fit-check stays oversized.
port_opening_width = 20.0;
port_opening_height = 5.2;
front_gap = 0.20;
pcb_gap_after_donor = 0.40;
flex_length = 8.0;
flex_width = 8.0;

cavity_floor = side_wall;
cavity_ceiling = base[2] - side_wall;
cavity_height = cavity_ceiling - cavity_floor;
donor_y = side_wall + front_gap;
pcb_y = donor_y + donor_board_depth + pcb_gap_after_donor;
pcb_length = (base[1] - side_wall) - pcb_y;
pcb_x = (base[0] - pcb_width) / 2;
donor_x = (base[0] - donor_board_width) / 2;
donor_z = cavity_floor + (cavity_height - donor_board_thickness) / 2;
// Stock Framework bosses at y=10.5 fall inside this donor bay.
pcb_boss_y = pcb_y + 3.0;
donor_hole_y = donor_y + 2.5;
// Donor-board locating posts at the 16.3 mm study hole spacing. They fit
// inside the 3.0 mm donor holes, with a pilot hole for a retaining screw.
donor_post_d = donor_hole_d - 0.2;
// Posts run from the cavity floor through the donor board thickness, so the
// donor board can slide over them and be retained by screws from above.
donor_post_height = donor_z + donor_board_thickness - cavity_floor;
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

module donor_mounting_posts() {
    for (x = [base[0] / 2 - donor_hole_spacing / 2,
              base[0] / 2 + donor_hole_spacing / 2])
        translate([x, donor_hole_y, cavity_floor])
            difference() {
                cylinder(d=donor_post_d, h=donor_post_height, $fn=32);
                translate([0, 0, side_wall])
                    cylinder(d=1.6, h=donor_post_height, $fn=24);
            }
}

module front_bezel() {
    bw = min(port_opening_width + bezel_margin * 2, base[0]);
    bh = min(port_opening_height + bezel_margin * 2, base[2]);
    // Extend slightly into the front wall to avoid a coplanar shared face.
    bd = bezel_depth + 0.1;
    difference() {
        translate([base[0] / 2 - bw / 2, -bezel_depth,
                  base[2] / 2 - bh / 2])
            cube([bw, bd, bh]);
        translate([base[0] / 2 - port_opening_width / 2, -bezel_depth - 0.1,
                  base[2] / 2 - port_opening_height / 2])
            cube([port_opening_width, bd + 0.2, port_opening_height]);
    }
}

module fit_check_base() {
    union() {
        difference() {
            expansion_card_base(open_end=false, make_printable=true, pcb_mount="");

            translate([
                base[0] / 2,
                -0.2,
                base[2] / 2
            ])
                oval_cutout(port_opening_width, port_opening_height, side_wall + 0.6);

            // Pocket for the photo-estimate donor envelope.
            translate([
                donor_x - donor_clearance,
                donor_y - 0.05,
                donor_z - donor_clearance
            ])
                cube([
                    donor_board_width + donor_clearance * 2,
                    donor_board_depth + 0.15,
                    donor_board_thickness + donor_clearance * 2
                ]);
        }

        relocated_pcb_bosses();
        donor_mounting_posts();
        front_bezel();
    }
}

module fit_check_lid() {
    expansion_card_lid();
}

module dummy_pcb() {
    difference() {
        translate([pcb_x, pcb_y, pcb_h])
            cube([pcb_width, pcb_length, pcb_thickness]);

        for (x = [boss_x, base[0] - boss_x])
            translate([x, pcb_boss_y, pcb_h - 0.1])
                cylinder(d=hole_d, h=pcb_thickness + 0.2, $fn=32);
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
                            cylinder(d=3.3, h=donor_y + 1.4, $fn=40);
                        translate([(14.2 - 3.3) / 2, 0, 0])
                            cylinder(d=3.3, h=donor_y + 1.4, $fn=40);
                    }

        }

        for (x = [base[0] / 2 - donor_hole_spacing / 2, base[0] / 2 + donor_hole_spacing / 2])
            translate([x, donor_hole_y, donor_z - 0.1])
                cylinder(d=donor_hole_d, h=donor_board_thickness + 0.2, $fn=24);
    }
}

module flex_proxy() {
    translate([
        base[0] / 2 - flex_width / 2,
        donor_y + donor_board_depth - 0.2,
        donor_z + donor_board_thickness - 0.05
    ])
        cube([flex_width, flex_length, 0.20]);
}

module assembly() {
    rotate([-90, 0, 0]) translate([0, -base[1], 0]) {
        color([0.70, 0.73, 0.78, 0.35]) fit_check_base();
        translate([0, 0, explode_lid])
            color([0.72, 0.75, 0.80, 0.80]) fit_check_lid();
        color([0.12, 0.48, 0.30]) dummy_pcb();
        color([0.79, 0.43, 0.14, 0.85]) dummy_donor();
        color([0.85, 0.72, 0.20]) flex_proxy();
    }
}

module dummy_pcb_print() {
    translate([-pcb_x, -pcb_y, -pcb_h]) dummy_pcb();
}

module dummy_donor_print() {
    translate([-donor_x, 0.40, -donor_z]) dummy_donor();
}

module lid_print() {
    translate([-1.75, 32.0, 6.8]) rotate([180, 0, 0]) fit_check_lid();
}

module print_plate() {
    rotate([-90, 0, 0]) translate([0, -base[1], 0])
        fit_check_base();

    translate([36, 0, 0])
        lid_print();

    translate([0, 38, 0])
        dummy_pcb_print();

    translate([36, 42, 0])
        dummy_donor_print();
}

echo(str("Rev 0.3 donor ", donor_board_width, " x ", donor_board_depth, " x ", donor_board_thickness));
echo(str("PCB ", pcb_width, " x ", pcb_length, " starting at y=", pcb_y));
echo(str("relocated bosses y=", pcb_boss_y));
echo(str("donor posts at y=", donor_hole_y, " spacing=", donor_hole_spacing));
echo(str("opening ", port_opening_width, " x ", port_opening_height));
echo(str("bezel ", port_opening_width + bezel_margin * 2, " x ", port_opening_height + bezel_margin * 2));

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
