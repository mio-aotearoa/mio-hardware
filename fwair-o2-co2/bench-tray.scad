// Bench assembly and printable open tray. Dimensions in millimeters.
view = "assembly"; // [assembly, tray]
carrier_size = [48, 58, 1.6];
carrier_origin = [4, 4];
carrier_holes = [[3,3], [45,3], [3,55], [45,55]];
co2_size = [25.4, 25.4, 1.6];
co2_origin = [64, 5];
o2_size = [40, 30, 12];
o2_origin = [60, 33];

tray_size = [105, 67, 2.4];
standoff_height = 5;
standoff_diameter = 6;
pilot_diameter = 2.2;
stop_clearance = 0.6;
stop_height = 2.0;

module carrier_hole_pattern() {
    for (p = carrier_holes)
        translate([carrier_origin[0]+p[0], carrier_origin[1]+p[1], tray_size[2]])
            children();
}

module corner_stops(origin, size) {
    for (x = [0, 1], y = [0, 1]) {
        corner_x = origin[0] + (x == 0 ? -stop_clearance-1.6 : size[0]+stop_clearance);
        corner_y = origin[1] + (y == 0 ? -stop_clearance-1.6 : size[1]+stop_clearance);
        translate([corner_x, origin[1]+(y == 0 ? 0 : size[1]-5), tray_size[2]])
            cube([1.6, 5, stop_height]);
        translate([origin[0]+(x == 0 ? 0 : size[0]-5), corner_y, tray_size[2]])
            cube([5, 1.6, stop_height]);
    }
}

module tray() {
    difference() {
        union() {
            cube(tray_size);
            carrier_hole_pattern()
                cylinder(d=standoff_diameter, h=standoff_height, $fn=36);
            corner_stops(co2_origin, co2_size);
            corner_stops(o2_origin, o2_size);
        }
        carrier_hole_pattern()
            translate([0,0,-0.1])
                cylinder(d=pilot_diameter, h=standoff_height+0.2, $fn=28);
    }
}

module carrier() {
    z = tray_size[2]+standoff_height;
    color([0.06,0.31,0.23]) difference() {
        translate([carrier_origin[0],carrier_origin[1],z]) cube(carrier_size);
        carrier_hole_pattern()
            translate([0,0,standoff_height-0.1])
                cylinder(d=2.7, h=carrier_size[2]+0.2, $fn=32);
    }
    translate([carrier_origin[0],carrier_origin[1],z+carrier_size[2]]) {
        // Pico 2 pin 1 is [20,4]. Its USB connector faces carrier Y=0.
        color([0.08,0.38,0.27]) translate([18.39,2.7,2.54]) cube([21,51,1]);
        color([0.16,0.17,0.19])
            for (x = [20,37.78]) translate([x-1.27,2.73,0]) cube([2.54,50.8,2.54]);
        color([0.73,0.75,0.78]) translate([24.89,1.4,3.54]) cube([8,6,2.6]);
        color([0.19,0.19,0.20])
            for (y = [4,19]) translate([6.73,y-1.27,0]) cube([2.54,10.16,2.54]);
        color([0.81,0.61,0.23])
            for (y = [4,19], i = [0:3])
                translate([8-0.32,y+i*2.54-0.32,2.54]) cube([0.64,0.64,5.5]);
    }
}

module sensor_modules() {
    color([0.72,0.14,0.16])
        translate([co2_origin[0],co2_origin[1],tray_size[2]]) cube(co2_size);
    // Package envelopes, with the compensation sensor beside the CO2 sensor.
    translate([co2_origin[0],co2_origin[1],tray_size[2]+co2_size[2]]) {
        color([0.73,0.75,0.78]) translate([10,12,0]) cube([4,3,1.2]);
        color([0.16,0.16,0.17]) translate([15.5,12.7,0]) cube([1.5,1.5,0.5]);
        color([0.9,0.9,0.87]) translate([0.5,9,0]) cube([5,6,3]);
    }
    translate([o2_origin[0],o2_origin[1],tray_size[2]]) {
        color([0.09,0.35,0.27]) cube([o2_size[0],o2_size[1],1.6]);
        color([0.18,0.19,0.20]) translate([20,8,1.6]) cube([12.5,11.5,o2_size[2]-2.6]);
        color([0.68,0.70,0.71]) translate([26.25,13.75,o2_size[2]-1])
            cylinder(d=6, h=1, $fn=40);
        color([0.9,0.9,0.87]) translate([1,10,1.6]) cube([6,8,4]);
    }
}

color([0.55,0.59,0.64]) tray();
if (view == "assembly") {
    carrier();
    sensor_modules();
}
