// Photo-based Framework Laptop 16 “Free A Type C” recreation.
// The enclosure envelope follows Framework's 30 x 32 x 6.8 mm reference.
// Connector bodies and latch details are adjustable placeholders, not tooling CAD.
$fn = 40;

card_w = 30;
card_d = 32;
card_h = 6.8;
wall = 1.2;
floor = 0.9;
clearance = 0.25;

// Port openings as seen from the laptop's outside edge, left to right.
usb_c_x = 1.8;
usb_c_w = 9.2;
usb_c_h = 3.4;
usb_a_x = 13.0;
usb_a_w = 14.0;
usb_a_h = 5.2;
port_center_z = card_h / 2;
face_wall = 1.5;

// Main board is a visual placeholder; adjust to the actual PCB and components.
pcb_w = 26;
pcb_d = 27.5;
pcb_t = 0.8;
pcb_x = (card_w - pcb_w) / 2;
pcb_y = 2.2;
pcb_z = 2.8;

// The FPC leaves through the right side and routes to the FW16 Mid Plate.
show_fpc = true;
fpc_w = 5.0;
fpc_t = 0.18;
fpc_exit_y = 22;
fpc_length = 22;

// Render the loose parts spaced out for inspection. Set false for installed view.
exploded = true;
show_board = true;
show_connectors = true;
show_cover = true;
part = "assembly"; // assembly, shell, cover, pcb, or connectors

module port_void(x, width, height, depth) {
    translate([x, -0.1, port_center_z - height / 2])
        cube([width, depth + 0.1, height]);
}

module usb_c_shell(x = usb_c_x, y = 0, z = port_center_z) {
    // Simplified metal shell and insulator; the opening is oriented toward -Y.
    color("#9fa4a8")
        translate([x, y + 3.0, z - usb_c_h / 2])
            cube([usb_c_w, 8.5, usb_c_h]);
    color("#282b2e")
        translate([x + 1.1, y + 2.8, z - 1.0])
            cube([usb_c_w - 2.2, 0.25, 2.0]);
}

module usb_a_shell(x = usb_a_x, y = 0, z = port_center_z) {
    color("#9fa4a8")
        translate([x, y + 2.7, z - usb_a_h / 2])
            cube([usb_a_w, 13.5, usb_a_h]);
    color("#25282b")
        translate([x + 1.0, y + 2.5, z - 1.8])
            cube([usb_a_w - 2.0, 0.25, 3.6]);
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

        // Main cavity is open on top, leaving a floor and a front port wall.
        translate([wall, face_wall, floor])
            cube([card_w - 2 * wall, card_d - face_wall - wall, card_h]);

        port_void(usb_c_x, usb_c_w, usb_c_h, face_wall + 0.2);
        port_void(usb_a_x, usb_a_w, usb_a_h, face_wall + 0.2);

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
}

module pcb() {
    color("#16853b")
        translate([pcb_x, pcb_y, pcb_z]) cube([pcb_w, pcb_d, pcb_t]);
    // Mounting holes are visual references only; placement must follow PCB CAD.
    for (x = [pcb_x + 2.4, pcb_x + pcb_w - 2.4])
        for (y = [pcb_y + 2.4, pcb_y + pcb_d - 2.4])
            color("#d0d0d0") translate([x, y, pcb_z + pcb_t])
                cylinder(d = 1.2, h = 0.12);
}

module fpc() {
    color("#c97828")
        translate([card_w - 0.15, fpc_exit_y, floor + 0.55])
            rotate([0, 0, 90])
                linear_extrude(height = fpc_t)
                    polygon(points = [
                        [0, 0], [fpc_w, 0], [fpc_w, 6],
                        [fpc_w + 8, 13], [fpc_w + 8, fpc_length], [8, fpc_length],
                        [8, 15], [0, 8]
                    ]);
}

module cover() {
    cover_wall = 0.9;
    cover_clearance = clearance;
    difference() {
        cube([card_w, card_d, cover_wall]);
        translate([wall + cover_clearance, wall + cover_clearance, -0.1])
            cube([card_w - 2 * (wall + cover_clearance),
                  card_d - 2 * (wall + cover_clearance), cover_wall + 0.2]);
    }
    // Narrow side skirts slide over the tray and are retained by the latch pin.
    for (x = [0, card_w - cover_wall])
        translate([x, 0, -card_h + cover_wall])
            cube([cover_wall, card_d, card_h - cover_wall]);
}

module connector_set() {
    usb_c_shell();
    usb_a_shell();
}

module model() {
    color("#b9b9b9") shell();
    if (show_board) pcb();
    if (show_connectors) connector_set();
    if (show_fpc) fpc();
    if (show_cover) {
        if (exploded)
            translate([0, 0, card_h + 1.0]) color("#d0d0d0") cover();
        else
            translate([0, 0, card_h - 0.9]) color("#d0d0d0") cover();
    }
}

if (part == "assembly") model();
else if (part == "shell") color("#b9b9b9") shell();
else if (part == "cover") translate([0, 0, card_h - 0.9]) cover();
else if (part == "pcb") translate([0, 0, -pcb_z]) pcb();
else if (part == "connectors") connector_set();
