// Photo-based Framework Laptop 16 “Free A Type C” recreation.
// The enclosure envelope follows Framework's 30 x 32 x 6.8 mm reference.
// Connector bodies, port openings, board features, and latch details are
// adjustable placeholders, not tooling CAD. See MEASUREMENTS.md.
$fn = 48;

// Envelope and shell walls.
card_w = 30;
card_d = 32;
card_h = 6.8;
wall = 1.2;
floor = 0.8;
face_wall = 1.5;    // outboard face plate at y = 0
lid_gap = 0.25;
cover_t = 0.8;

// Port openings on the outboard face, left to right as seen by the user.
// Positions are scaled from reference/fw16-fats1-side.jpeg (see MEASUREMENTS.md).
usb_c_x = 1.8;
usb_c_w = 9.0;
usb_c_h = 3.26;
usb_a_x = 13.5;
usb_a_w = 14.0;
usb_a_h = 5.12;
port_center_z = card_h / 2;

// Host USB-C plug placeholder through the inboard wall (y = card_d).
host_cut_w = 9.4;
host_cut_h = 3.2;
host_tongue_len = 4.2;

// Main board placeholder, following the Framework 26 x 30 x 0.8 mm envelope.
pcb_w = 26;
pcb_d = 30;
pcb_t = 0.8;
pcb_x = (card_w - pcb_w) / 2;
pcb_y = 1;
pcb_z = 3.05;
boss_x = 3.7;       // Framework reference boss positions
boss_y = 10.5;
boss_r = 2.3;

// The FPC exits the right side wall and routes to the FW16 Mid Plate.
show_fpc = true;
fpc_w = 5.0;
fpc_t = 0.18;
fpc_exit_y = 22;

// Render the loose parts spaced out for inspection. Set false for installed view.
exploded = true;
show_board = true;
show_connectors = true;
show_cover = true;
part = "assembly"; // assembly, shell, cover, pcb, or connectors

module port_void(x, width, height) {
    translate([x, -0.1, port_center_z - height / 2])
        cube([width, face_wall + 0.2, height]);
}

module host_void() {
    translate([(card_w - host_cut_w) / 2, card_d - wall - 0.1,
               port_center_z - host_cut_h / 2])
        cube([host_cut_w, wall + 0.2, host_cut_h]);
}

module usb_c_shell(x = usb_c_x, y = 0, z = port_center_z) {
    // Simplified metal shell and opening, oriented toward -Y.
    color("#9fa4a8")
        translate([x + 0.05, y + 0.4, z - usb_c_h / 2 + 0.05])
            cube([usb_c_w - 0.1, 8.9, usb_c_h - 0.1]);
    color("#282b2e")
        translate([x + 0.9, y + 0.32, z - 1.0])
            cube([usb_c_w - 1.8, 0.15, 2.0]);
}

module usb_a_shell(x = usb_a_x, y = 0, z = port_center_z) {
    color("#9fa4a8")
        translate([x + 0.3, y + 0.4, z - usb_a_h / 2 + 0.05])
            cube([usb_a_w - 0.6, 13.5, usb_a_h - 0.1]);
    color("#25282b")
        translate([x + 1.2, y + 0.32, z - 1.8])
            cube([usb_a_w - 2.4, 0.15, 3.6]);
}

module usb_c_host_plug() {
    // Placeholder for the host plug that mates with the laptop slot.
    // The tongue extends past the 32 mm card datum into the laptop connector.
    body_w = 8.9;
    body_h = 2.6;
    body_start = 8.5;           // inside the card, measured from y = card_d
    y_f = card_d + host_tongue_len;
    x0 = (card_w - body_w) / 2;
    z0 = port_center_z - body_h / 2;
    color("#9fa4a8")
        difference() {
            translate([x0, card_d - body_start, z0])
                cube([body_w, body_start + host_tongue_len, body_h]);
            translate([x0 + 0.6, y_f - 4.4, z0 + 0.55])
                cube([body_w - 1.2, 4.5, body_h - 1.1]);
        }
    color("#d8d8d8")
        translate([x0 + 1.5, y_f - 4.2, port_center_z - 0.3])
            cube([body_w - 3.0, 4.3, 0.6]);
}

// Adapted from Framework Computer's parametric Expansion Card OpenSCAD model.
// Nirav Patel, 2021; licensed CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
module framework_rail(make_printable = true) {
    rail_depth = 0.81;
    rail_flat_h = 0.32;
    mirror([0, 1, 0]) {
        bottom_angle = 43.54;
        difference() {
            union() {
                translate([rail_depth, 0, -rail_flat_h])
                    rotate([0, 180 + bottom_angle, 0])
                        cube([2, card_d - 1.5, 2]);
                translate([-2 + rail_depth, 0, -rail_flat_h])
                    cube([2, card_d - 1.5, rail_flat_h]);
            }
            translate([-5 + rail_depth, 0, 0])
                cube([5, card_d - 1.5, 5]);
        }

        pyramid_b = 3.23 * sqrt(2);
        pyramid_t = 1.75 * sqrt(2);
        pyramid_h = 1.0;
        pyramid_inset = 1.8;
        pyramid_step = 3.06;

        translate([-1.75 / 2 + pyramid_inset, 0, -1.75 / 2])
            rotate([-90, 0, 0]) rotate([0, 0, 45]) {
                cylinder(r1 = pyramid_b / 2, r2 = pyramid_t / 2, h = pyramid_h, $fn = 4);
                cylinder(r = pyramid_t / 2, h = pyramid_step + pyramid_h, $fn = 4);
                translate([-0.1, 0.1, 0])
                    cylinder(r = pyramid_t / 2, h = pyramid_step + pyramid_h, $fn = 4);
            }

        latch_l = 2.67;
        latch_d = pyramid_inset;
        latch_h = 2.85;
        latch_wall = 1.39;
        translate([0, latch_wall, -latch_h])
            cube([latch_d, latch_l, latch_h]);
        if (make_printable)
            translate([latch_d, latch_wall + latch_l, -latch_h])
                rotate([0, 0, -135]) translate([0, -latch_l, 0])
                    cube([latch_d * 2, latch_l, latch_h]);
    }
}

module shell() {
    difference() {
        cube([card_w, card_d, card_h]);

        // Main cavity is open on top, leaving a floor and an outboard face wall.
        translate([wall, face_wall, floor])
            cube([card_w - 2 * wall, card_d - face_wall - wall, card_h]);

        port_void(usb_c_x, usb_c_w, usb_c_h);
        port_void(usb_a_x, usb_a_w, usb_a_h);
        host_void();

        // Framework rail and latch profile, mirrored for both card sides.
        translate([0, card_d, 4.25]) framework_rail(true);
        translate([card_w, card_d, 4.25])
            mirror([1, 0, 0]) framework_rail(true);

        // Expansion-card lock-pin clearance at the inboard end.
        translate([card_w - 4.3, card_d - 2.8, -0.1])
            cylinder(d = 2.0, h = card_h + 0.2);

        // FPC exits the side wall without crossing the latch-pin clearance.
        translate([card_w - wall - 0.1, fpc_exit_y, floor + 0.5])
            cube([wall + 0.2, fpc_w, 0.65]);
    }
    // PCB standoff bosses at the Framework reference positions.
    for (bx = [boss_x, card_w - boss_x])
        translate([bx, boss_y, 0])
            difference() {
                cylinder(r = boss_r, h = pcb_z);
                translate([0, 0, 0.4])
                    cylinder(r = 0.75, h = pcb_z);
            }
}

module pcb() {
    // Mounting holes match the shell bosses.
    color("#16853b")
        difference() {
            translate([pcb_x, pcb_y, pcb_z]) cube([pcb_w, pcb_d, pcb_t]);
            for (bx = [boss_x, card_w - boss_x])
                translate([bx, boss_y, pcb_z - 0.1])
                    cylinder(d = 2.4, h = pcb_t + 0.2);
        }
}

// PCB laid flat at z = 0 for standalone export.
module pcb_flat() {
    translate([0, 0, -pcb_z]) pcb();
}

module fpc() {
    // Illustrative ribbon exiting the side slot toward the Mid Plate area.
    color("#c97828")
        translate([card_w - 0.2, fpc_exit_y + fpc_w, floor + 0.55])
            rotate([0, 0, -90])
                linear_extrude(height = fpc_t)
                    polygon(points = [
                        [0, 0], [fpc_w, 0], [fpc_w, 6],
                        [fpc_w + 8, 13], [fpc_w + 8, 22], [8, 22],
                        [8, 15], [0, 8]
                    ]);
}

module cover() {
    // Inset lid that drops into the top of the shell with lid_gap clearance.
    lid_w = card_w - 2 * (wall + lid_gap);
    lid_d = card_d - face_wall - wall - 2 * lid_gap;
    translate([wall + lid_gap, face_wall + lid_gap, card_h - cover_t])
        cube([lid_w, lid_d, cover_t]);
}

module connector_set() {
    usb_c_shell();
    usb_a_shell();
    usb_c_host_plug();
}

module model() {
    color("#b9b9b9") shell();
    if (show_board) pcb();
    if (show_connectors) connector_set();
    if (show_fpc) fpc();
    if (show_cover) {
        if (exploded)
            translate([0, 0, 10]) color("#d0d0d0") cover();
        else
            color("#d0d0d0") cover();
    }
}

if (part == "assembly") model();
else if (part == "shell") color("#b9b9b9") shell();
else if (part == "cover") color("#d0d0d0") cover();
else if (part == "pcb") pcb_flat();
else if (part == "connectors") connector_set();
