// Rev 0.1 concept study (legacy). Open-front packaging study only; it keeps the
// unmeasured 26 x 6 x 3.3 mm donor proxy and 18 x 4.4 mm opening proxy.
// Current mechanical work is in magsafe_fit_check.scad (Rev 0.3).
base = [30.0, 32.0, 6.8];
side_wall = 1.5;
pcb_gap = 0.5;
pcb = [26.0, 24.0, 0.8];
pcb_h = 3.05;
usb_c_r = 1.315;
usb_c_w = 5.86 + usb_c_r * 2;
usb_c_h = 2.2;
rail_h = 4.25;
boss_y = 10.5;
boss_x = 3.7;
hole_d = 2.2;

use <framework_expansion_card_reference.scad>

show_shell = true;
show_lid = true;
explode_lid = 4.0;
export_view = "assembly";

donor_board_width_placeholder = 26.0;
donor_board_thickness_placeholder = 3.3;
donor_board_depth_placeholder = 6.0;
port_opening_width_placeholder = 18.0;
port_opening_height_placeholder = 4.4;

module donor_board_proxy() {
    translate([
        (base[0] - donor_board_width_placeholder) / 2,
        0.5,
        (base[2] - donor_board_thickness_placeholder) / 2
    ])
        cube([
            donor_board_width_placeholder,
            donor_board_depth_placeholder,
            donor_board_thickness_placeholder
        ]);
}

module mag_safe_bezel_proxy() {
    difference() {
        translate([0, -0.8, 0]) cube([base[0], 1.0, base[2]]);
        translate([
            (base[0] - port_opening_width_placeholder) / 2,
            -1.0,
            (base[2] - port_opening_height_placeholder) / 2
        ])
            cube([port_opening_width_placeholder, 1.5, port_opening_height_placeholder]);
    }
}

module custom_pcb() {
    difference() {
        translate([
            (base[0] - pcb[0]) / 2,
            base[1] - side_wall - pcb[1],
            pcb_h
        ])
            cube(pcb);

        for (x = [boss_x, base[0] - boss_x])
            translate([x, boss_y, pcb_h - 0.1])
                cylinder(d=hole_d, h=pcb[2] + 0.2, $fn=32);
    }
}

module flex_proxy() {
    translate([
        base[0] / 2 - 2.5,
        donor_board_depth_placeholder - 0.4,
        pcb_h + pcb[2]
    ])
        cube([5.0, 3.0, 0.12]);
}

module usb_c_plug_proxy() {
    translate([
        (base[0] - usb_c_w) / 2,
        base[1],
        usb_c_r + usb_c_h - usb_c_r
    ])
        cube([usb_c_w, 7.7, usb_c_r * 2]);
}

module assembly() {
    rotate([-90, 0, 0]) translate([0, -base[1], 0]) {
        if (show_shell)
            color([0.70, 0.73, 0.78, 0.28])
                expansion_card_base(open_end=true, make_printable=true, pcb_mount="boss");

        if (show_lid)
            translate([0, 0, explode_lid])
                color([0.72, 0.75, 0.80, 0.78]) expansion_card_lid();

        color([0.12, 0.48, 0.30]) custom_pcb();
        color([0.79, 0.43, 0.14, 0.78]) donor_board_proxy();
        color([0.95, 0.68, 0.16]) flex_proxy();
        color([0.76, 0.77, 0.79]) usb_c_plug_proxy();
        color([0.20, 0.24, 0.29]) mag_safe_bezel_proxy();
    }
}

module layout_drawing() {
    color([0.25, 0.28, 0.32])
        difference() {
            square([base[0], base[1]]);
            translate([side_wall, side_wall])
                square([base[0] - side_wall * 2, base[1] - side_wall * 2]);
        }

    color([0.79, 0.43, 0.14])
        translate([
            (base[0] - donor_board_width_placeholder) / 2,
            0.5
        ])
            square([donor_board_width_placeholder, donor_board_depth_placeholder]);

    color([0.12, 0.48, 0.30])
        translate([
            (base[0] - pcb[0]) / 2,
            base[1] - side_wall - pcb[1]
        ])
            square([pcb[0], pcb[1]]);

    color([0.95, 0.68, 0.16])
        translate([base[0] / 2 - 2.5, donor_board_depth_placeholder + 0.2])
            square([5.0, 3.0]);

    color([0.76, 0.77, 0.79])
        translate([(base[0] - usb_c_w) / 2, base[1]])
            square([usb_c_w, 7.7]);

    color([0.12, 0.14, 0.17]) {
        translate([0, -4.0]) text("MAGSAFE OUTSIDE", size=1.6);
        translate([1.5, 2.2]) text("DONOR BOARD PROXY", size=1.25);
        translate([1.5, 18.0]) text("CUSTOM PCB 26 x 24", size=1.35);
        translate([1.5, 33.5]) text("FRAMEWORK USB-C PLUG", size=1.4);
        translate([33.0, 22.0]) text("Body: 30 x 32 mm", size=1.4);
        translate([33.0, 19.5]) text("Thickness: 6.8 mm", size=1.4);
        translate([33.0, 15.0]) text("Orange = donor proxy", size=1.3);
        translate([33.0, 12.5]) text("26 x 6 x 3.3 mm", size=1.3);
        translate([33.0, 10.0]) text("unmeasured fit target", size=1.3);
        translate([33.0, 8.0]) text("Yellow = flex route", size=1.3);
    }
}

if (export_view == "layout")
    layout_drawing();
else
    assembly();
