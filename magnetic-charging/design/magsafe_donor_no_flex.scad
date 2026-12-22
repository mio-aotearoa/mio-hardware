// Salvaged Apple MagSafe 3 DC-in assembly, part 821-03504 / 821-03838,
// after removing the Apple flex and press connector.
//
// Coordinate contract:
//   X = 0 is the center of the receptacle / contact row.
//   Y = 0 is the mating face, with the assembly extending toward +Y.
//   Z = 0 is the underside of the carrier PCB / mounting ears.
//
// The USB-C-scaled photos show a thin carrier PCB with two front mounting
// holes, a raised MagSafe receptacle shell, a recessed mating slot, and the
// original cable/flex leaving at the rear.  Dimensions are photo-derived
// study values, not caliper measurements.

module magsafe_donor_no_flex(
    body_width = 25.0,
    body_depth = 17.0,
    body_height = 3.3,
    hole_spacing = 13.25,
    hole_d = 2.7,
    hole_y = 2.5
) {
    // The thin carrier/mounting span is 22.6 mm in the top photo.  The
    // raised shell is about 25 mm wide and the measured face is 25.5 mm.
    carrier_width = min(body_width, 22.6);
    carrier_depth = body_depth;
    carrier_thickness = 0.8;
    hole_spacing = min(hole_spacing, carrier_width - hole_d - 1.4);
    hole_y = min(max(hole_y, 2.5), 5.0 - 0.8);

    face_width = min(body_width + 0.5, 26.0);
    face_depth = min(1.25, (body_depth - 3.0) / 3);
    shell_width = body_width;
    shell_depth = min(10.5, body_depth - 3.0);
    shell_top = max(body_height, 3.3);

    slot_width = min(14.3, face_width - 8.0);
    slot_height = min(1.45, max(shell_top - 1.2, 0.5));
    slot_depth = min(1.15, shell_depth / 3);
    contact_pitch = 2.2;
    contact_d = 0.55;

    // Reserve the photographed rear flex/connector exit (10.5–11.5 mm in
    // the photo remeasurement).  The removed Apple flex and its internal
    // terminations remain unmodeled.
    tail_width = min(11.0, carrier_width - 2.0);
    tail_depth = min(4.5, max(body_depth - shell_depth, 0.5));
    tail_z = 0.08;

    difference() {
        union() {
            // Thin carrier PCB running from the front mounting ears to the
            // rear cable/connector exit.
            translate([-carrier_width / 2, 0, 0])
                cube([carrier_width, carrier_depth, carrier_thickness]);

            // Raised metal receptacle shell at the mating face.
            translate([-shell_width / 2, 0, 0])
                cube([shell_width, shell_depth, shell_top]);

            // Slightly wider front face measured in the face photo.  It
            // overlaps the shell body so the assembly remains one solid.
            translate([-face_width / 2, 0, 0])
                cube([face_width, face_depth, shell_top]);

            // Rear cable / press-connector envelope.  It overlaps the carrier
            // board slightly so it is joined into the one exported solid.
            translate([-tail_width / 2, body_depth - tail_depth, tail_z])
                cube([tail_width, tail_depth, carrier_thickness]);
        }

        // Two mounting holes through the full local stack so they remain
        // open from both the top and underside of the exported solid.
        for (x = [-hole_spacing / 2, hole_spacing / 2])
            translate([x, hole_y, -0.1])
                cylinder(d = hole_d, h = shell_top + 0.2, $fn = 40);

        // Recessed horizontal pin-slot in the mating face.
        hull()
            for (x = [-(slot_width - slot_height) / 2,
                      (slot_width - slot_height) / 2])
                translate([x, -0.05, shell_top / 2])
                    rotate([-90, 0, 0])
                        cylinder(d = slot_height, h = slot_depth, $fn = 32);

        // Shallow rear flex/connector exit relief.
        translate([-tail_width / 2, body_depth - tail_depth - 0.05,
                   carrier_thickness - 0.2])
            cube([tail_width, tail_depth + 0.1, 0.4]);
    }

    // Five contact faces recessed in the slot.  They start behind Y=0 and
    // overlap the shell so they fuse without closing the mating opening.
    for (i = [-2:2])
        translate([i * contact_pitch, 0.20, shell_top / 2])
            rotate([-90, 0, 0])
                cylinder(d = contact_d, h = slot_depth - 0.15, $fn = 20);
}

magsafe_donor_no_flex();
