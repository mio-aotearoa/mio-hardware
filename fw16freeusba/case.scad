// Separate case export for the photo-based FATS concept.
// Select part = "shell" or "cover" before export.
use <dual_usb_expansion.scad>

card_h = 6.8;
part = "shell";

if (part == "shell") {
    shell();
} else if (part == "cover") {
    translate([0, 0, card_h - 0.9]) cover();
}
