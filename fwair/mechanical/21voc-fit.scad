use <../../magnetic-charging/design/framework_expansion_card_reference.scad>

base = [30.0, 32.0, 6.8];
side_wall = 1.5;
pcb_gap = 0.5;
pcb = [26.0, 30.0, 0.8];
pcb_h = 3.05;
usb_c_r = 1.315;
usb_c_w = 5.86 + usb_c_r * 2;
usb_c_h = 2.2;
rail_h = 4.25;
boss_y = 10.5;
boss_x = 3.7;

show_shell = true;
show_lid = true;
show_pcb = true;
sensor_size = [18, 15, 3];
sensor_origin = [6, 3];
// Approximate sensing-can center from the module pin image; the photo is not
// a dimensioned drawing.
sensor_air_offset = [14.7, 11.0];
sensor_slot_clearance = 1.0;
sensor_slot_clearance_top = 0.5;
vent_center = [
    sensor_size[0] > 0 ? sensor_origin[0] + sensor_air_offset[0] : 15,
    sensor_size[1] > 0 ? sensor_origin[1] + sensor_air_offset[1] : 13
];
vent_count_x = 5;
vent_count_y = 4;
vent_pitch = 2.0;
vent_diameter = 1.2;
relief_support_width = 0.5;
sensor_cradle_clearance = 0.4;
// Top and bottom module edges carry the 2.54 mm edge pads; keep the rails
// clear so wires can be soldered there. The open left edge is the 2.0 mm
// through-hole pin edge.
sensor_pin_edge_clearance = 0.2;
sensor_cradle_width = 0.6;
sensor_cradle_height = 1.2;

module sensor_cradle() {
    cradle_z = side_wall;
    cradle_y0 = sensor_origin[1] - sensor_pin_edge_clearance - sensor_cradle_width;
    cradle_y1 = sensor_origin[1] + sensor_size[1] + sensor_pin_edge_clearance;
    cradle_x1 = sensor_origin[0] + sensor_size[0] + sensor_cradle_clearance;

    if (sensor_size[0] > 0 && sensor_size[1] > 0 && sensor_size[2] > 0) {
        translate([
            sensor_origin[0] + sensor_cradle_clearance,
            cradle_y0,
            cradle_z
        ])
            cube([
                sensor_size[0] - sensor_cradle_clearance * 2,
                sensor_cradle_width,
                sensor_cradle_height
            ]);
        translate([
            sensor_origin[0] + sensor_cradle_clearance,
            cradle_y1,
            cradle_z
        ])
            cube([
                sensor_size[0] - sensor_cradle_clearance * 2,
                sensor_cradle_width,
                sensor_cradle_height
            ]);
        translate([
            cradle_x1,
            sensor_origin[1],
            cradle_z
        ])
            cube([
                sensor_cradle_width,
                sensor_size[1],
                sensor_cradle_height
            ]);
    }
}

module ventilated_lid() {
    difference() {
        expansion_card_lid();
        for (row = [0 : vent_count_y - 1]) {
            for (column = [0 : vent_count_x - 1]) {
                translate([
                    vent_center[0] + (column - (vent_count_x - 1) / 2) * vent_pitch,
                    vent_center[1] + (row - (vent_count_y - 1) / 2) * vent_pitch,
                    -0.1
                ])
                    cylinder(h = base[2] + 0.2, d = vent_diameter, $fn = 24);
            }
        }
    }
}

module pcb_with_sensor_relief() {
    union() {
        difference() {
            translate([2, 0, pcb_h]) cube(pcb);
            if (sensor_size[0] > 0 && sensor_size[1] > 0)
                translate([
                    sensor_origin[0] - sensor_slot_clearance,
                    sensor_origin[1] - sensor_slot_clearance,
                    pcb_h - 0.1
                ])
                    cube([
                        sensor_size[0] + sensor_slot_clearance * 2,
                        sensor_size[1] + sensor_slot_clearance + sensor_slot_clearance_top,
                        pcb[2] + 0.2
                    ]);
            for (x = [boss_x, base[0] - boss_x])
                translate([x, boss_y, pcb_h - 0.1])
                    cylinder(h = pcb[2] + 0.2, d = 2.2, $fn = 48);
        }
        if (sensor_size[0] > 0 && sensor_size[1] > 0) {
            let (
                slot_left = sensor_origin[0] - sensor_slot_clearance,
                slot_right = sensor_origin[0] + sensor_size[0] + sensor_slot_clearance,
                support_y0 = max(sensor_origin[1] - sensor_slot_clearance, boss_y - 4.0),
                support_y1 = min(sensor_origin[1] + sensor_size[1] + sensor_slot_clearance, boss_y + 4.0)
            )
                if (support_y1 > support_y0) {
                    translate([slot_left, support_y0, pcb_h])
                        cube([relief_support_width, support_y1 - support_y0, pcb[2]]);
                    translate([slot_right - relief_support_width, support_y0, pcb_h])
                        cube([relief_support_width, support_y1 - support_y0, pcb[2]]);
                }
        }
    }
}

module fit_assembly() {
    rotate([-90, 0, 0])
        translate([0, -base[1], 0]) {
            if (show_shell)
                color([0.72, 0.75, 0.78])
                    expansion_card_base(
                        open_end = true,
                        make_printable = false,
                        pcb_mount = "boss"
                    );

            if (show_lid)
                color([0.80, 0.83, 0.86]) ventilated_lid();

            if (show_pcb)
                color([0.08, 0.35, 0.12])
                    pcb_with_sensor_relief();

            color([0.72, 0.50, 0.18]) sensor_cradle();

            if (sensor_size[0] > 0 && sensor_size[1] > 0 && sensor_size[2] > 0)
                color([0.90, 0.18, 0.12, 0.8])
                    translate([
                        sensor_origin[0],
                        sensor_origin[1],
                        side_wall
                    ])
                        cube(sensor_size);
        }
}

// Print mode: set print_part to "base" or "lid" with -D print_part="...".
// Empty print_part keeps the fit assembly view.
print_part = "";

if (print_part == "base") {
    // Base shell with integrated sensor cradle, flat on the floor.
    union() {
        expansion_card_base(open_end = true, make_printable = true, pcb_mount = "boss");
        sensor_cradle();
    }
} else if (print_part == "lid") {
    // Ventilated lid, flipped so its outer face rests on the bed at z = 0.
    mirror([0, 0, 1]) translate([0, 0, -base[2]]) ventilated_lid();
} else {
    fit_assembly();
}
