# Agent Rules

- Do not commit fabrication outputs that are easy to regenerate from source files (Gerbers, drill files, placement/BOM exports, and fabrication zip archives). Keep generated outputs out of git by adding their paths or patterns to `.gitignore`, and document the regeneration command instead. Hand-written order notes and source files may be committed.
