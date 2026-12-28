# Agent Rules

- Get tools with nix commands when they are not on PATH. For example, run `nix-shell -p kicad` or `nix shell nixpkgs#kicad` for `kicad-cli`, and `nix-shell -p openscad` for `openscad`. A tool may also exist in `/nix/store` already; search the store before installing.

- Check that 3D models render in the KiCad 3D viewer, not only that the model path looks right. This went wrong many times before: a `.step` path was used where the stock library only has `.stpZ`, and other extension or file-name mismatches left parts unrendered. First check if it is a path mismatch. Fix the path to the real file name in the library (on this machine the stock library uses `.stpZ`). Do not add local models to work around a path mismatch. Check the result with `kicad-cli pcb render`.

- Do not commit fabrication outputs that are easy to regenerate from source files (Gerbers, drill files, placement/BOM exports, and fabrication zip archives). Keep generated outputs out of git by adding their paths or patterns to `.gitignore`, and document the regeneration command instead. Hand-written order notes and source files may be committed.
