// Section through the existing fwair case and a floor-seated bare ES1-O2.
// Dimensions in mm. The sensor is shown through the roof for comparison.
case_width = 30;
case_height = 6.8;
wall = 1.5;
section_depth = 4;

sensor_width = 12.5; // Includes the side tabs.
sensor_height = 5.8; // Includes the inlet, excludes leads.
lead_pitch = 2.54;
lead_diameter = 0.4;
lead_length = 3.5;

sensor_x = (case_width - sensor_width) / 2;
roof_z = case_height - wall;
internal_height = roof_z - wall;

echo(internal_height_mm = internal_height,
     es1_body_interference_mm = sensor_height - internal_height);

color([0.55, 0.60, 0.67, 0.45]) {
    cube([case_width, section_depth, wall]);
    translate([0, 0, roof_z]) cube([case_width, section_depth, wall]);
    for (x = [0, case_width - wall])
        translate([x, 0, wall]) cube([wall, section_depth, internal_height]);
}

color([0.18, 0.51, 0.35])
    translate([sensor_x, section_depth, wall])
        cube([sensor_width, section_depth, sensor_height]);

color([0.80, 0.62, 0.24])
    for (x = [-lead_pitch, 0, lead_pitch])
        translate([case_width / 2 + x, section_depth * 1.5, wall - lead_length])
            cylinder(d = lead_diameter, h = lead_length, $fn = 16);
