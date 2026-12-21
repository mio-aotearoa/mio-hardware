// Salvaged MagSafe 3 receptacle after removing the Apple flex.
// X is centered on the contact row. The mating face is Y=0, with the body
// toward +Y. Z=0 is the bottom of the mounting flange.
// Dimensions are photo-derived fit estimates. The rear termination pattern
// and internal construction are unknown and are omitted.

module magsafe_donor_no_flex(
    body_width = 25,
    body_depth = 17,
    body_height = 3.3,
    hole_spacing = 13.25,
    hole_d = 2.7,
    hole_y = 2.5
) {
    face_width = body_width + 0.5;
    slot_width = 13.5;
    slot_height = 1.25;
    flange_width = max(body_width - 4, hole_spacing + hole_d + 2);
    flange_depth = 5.5;
    flange_thickness = 0.8;
    face_depth = 1.25;
    contact_pitch = 2.4;
    contact_height = body_height / 2;

    difference() {
        union() {
            translate([-body_width / 2, flange_depth - 0.25, 0])
                cube([body_width, body_depth - flange_depth + 0.25, body_height]);
            translate([-flange_width / 2, 0.8, 0])
                cube([flange_width, flange_depth - 0.8, flange_thickness]);
            translate([-face_width / 2, 0, 0])
                cube([face_width, face_depth, body_height]);
            for (x = [-body_width / 2, body_width / 2 - 2.15])
                translate([x, face_depth - 0.1, 0])
                    cube([2.15, flange_depth - face_depth + 0.25, body_height]);
        }

        for (x = [-hole_spacing / 2, hole_spacing / 2])
            translate([x, hole_y, -0.1])
                cylinder(d=hole_d, h=body_height + 0.2, $fn=40);

        hull()
            for (x = [-(slot_width - slot_height) / 2, (slot_width - slot_height) / 2])
                translate([x, 0.9, contact_height])
                    rotate([90, 0, 0])
                        cylinder(d=slot_height, h=1, $fn=32);
    }

    for (i = [-2:2])
        translate([i * contact_pitch, 0.65, contact_height])
            rotate([-90, 0, 0])
                cylinder(d=0.7, h=0.35, $fn=24);
}

magsafe_donor_no_flex();
