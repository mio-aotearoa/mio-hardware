// Separate case export for the photo-based FATS concept.
// Select part = "shell", "cover", or "pcb" before export.
use <dual_usb_expansion.scad>

part = "shell";

if (part == "shell") {
    shell();
} else if (part == "cover") {
    cover();
} else if (part == "pcb") {
    pcb_flat();
}
