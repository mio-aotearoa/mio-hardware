# Agent Rules

- Get tools with nix commands when they are not on PATH. For example, run `nix-shell -p kicad` or `nix shell nixpkgs#kicad` for `kicad-cli`, and `nix-shell -p openscad` for `openscad`. A tool may also exist in `/nix/store` already; search the store before installing.

- Do not commit fabrication outputs that are easy to regenerate from source files (Gerbers, drill files, placement/BOM exports, and fabrication zip archives). Keep generated outputs out of git by adding their paths or patterns to `.gitignore`, and document the regeneration command instead. Hand-written order notes and source files may be committed.
