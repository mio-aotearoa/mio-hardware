# O2 and CO2 card — Single-PCB variant

This is the **single-PCB** all-in-one Framework expansion card variant (`30 × 32 mm`
footprint, **`9.55 mm` total height** — protruding **`2.75 mm`** below the card
floor `Z = 0`).

Compared to the [two-PCB recessed variant](../two-pcb/card-plan.md) (`1.95 mm`
protrusion), this variant eliminates the separate `o2-bridge` PCB and front
U-cutout completely:

- **One 4-layer `0.80 mm` PCB**, 100% single-sided SMT (`F.Cu` only — 59 placed
  SMD parts including `J1`).
- **`J1` sits directly on `F.Cu` (`Z = +3.85..+6.05 mm`):** JLCPCB in-stock
  **Harwin `M50-3150542`** (`C6293298`, `1.27 mm 2×5P H = 2.20 mm` dual-entry
  SMD female header, `2× Ø0.70 mm` locating-peg NPTH holes; the `0.70 mm`
  plastic pegs stay `0.10 mm` recessed inside the `0.80 mm` PCB). Pegless
  alternates on the same pads: GCT `BD050-10-A-0-0500-L-D` or Taobao
  `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插`.
- **`ES1-O2-25-01` plugs directly upward against `B.Cu` (`Z = +3.05 mm`)**
  through three `Ø0.58 mm` NPTH bottom-entry holes on Row 1 pins `1 / 5 / 9`
  (`C / S / R` at `2.54 mm` pitch). Trim pins from `3.5 mm` to `~2.50 mm` so
  tips end at `Z = +5.55 mm` (`0.50 mm` recessed inside the PA6T plastic header
  and `1.25 mm` below the `6.80 mm` aluminum bay roof; well past `M50-315`'s
  `0.95 mm` contact point).
- **Trade-off vs. `two-pcb/`:** Protrudes **`2.75 mm`** (`2.85 mm` max tol)
  below `Z = 0` — very close to a Framework 13's `~2.8–3.0 mm` desk gap (fine on
  `≥ 3.0 mm` rear slots / FW16, tight on front slots or soft desk mats). Measure
  your laptop's desk gap at the intended slot first; if `< 2.9 mm`, use
  [two-pcb](../two-pcb/card-plan.md) (`1.95 mm` protrusion).

## Height budget (from [card-fit.scad](mechanical/card-fit.scad))

| Item | Height (mm) | Z span (mm) | Clearance / margin |
| --- | ---: | ---: | --- |
| Main PCB (`0.80 mm` 4-layer) | 0.80 | +3.05 → +3.85 | fixed by owned straddle plug `P1` (`C54829850`) |
| `J1` Harwin `M50-3150542` (`C6293298`) SMD header | 2.20 | +3.85 → +6.05 | **`0.75 mm`** to bay roof (`0.70 mm` solid lid roof + `0.05 mm` gap) |
| Trimmed `ES1-O2-25-01` pins (`~2.50 mm`) | 2.50 | +3.05 → +5.55 | `0.50 mm` inside PA6T housing, `1.25 mm` to bay roof |
| `STCC4` / `SHT40` / `RP2354A` / `U2` / `U5` | ≤ 1.30 | +3.85 → ≤ +5.15 | fits under stock `1.50 mm` lid (`Z = 5.30`) |
| `ES1-O2-25-01` square body (`11.5 × 11.5 mm`) | 4.80 | +3.05 → −1.75 | cradled by `1.0 mm` bottom shroud (`Z = −2.75..−1.75`) |
| `ES1-O2-25-01` `Ø6.0 mm` circular inlet boss | 1.00 | −1.75 → **−2.75** | flush with bottom shroud (`−2.85 mm` max tol) |
| **Total protrusion below card floor (`Z = 0`)** | **2.75** | **0.00 → −2.75** | verify laptop rubber-feet gap ≥ `2.9 mm` |

## Layout highlights

- **Two horizontal `1.0 mm` thermal-relief slots** (`case Y = 12.0–13.0`,
  `X = 3.2–10.8` and `19.2–26.8`) isolate the entire sensor island from `U1`
  (`RP2354A`), leaving an `8.4 mm` center bridge carrying `J1`.
- **`J1`** sits dead-center at `case (15.00, 10.115)` (`KiCad (140.00, 146.885)`),
  Row 1 `Ø0.58 mm` NPTH holes at `case Y = 10.75`, `X = 12.46 / 15.00 / 17.54`
  (`C = O2_CE`, `S = O2_WE_CELL`, `R = O2_RE`) and `2× Ø0.70 mm` locating-peg
  NPTH holes at `case Y = 10.115`, `X = 13.095 / 16.905`.
- **Left side:** `U3` (`STCC4`, rot 0°) at `case (5.00, 2.90)` and `U4` (`SHT40`)
  at `case (5.00, 6.80)` under the `3 × 3` lid vent grille.
- **Right side:** `U5` (`TLV2333`) at `case (24.45, 6.10)` + 13 AFE passives.
- **BOM:** Same 21 locked lines as `two-pcb` (17 owned from order `SO2612206381`,
  4 active ICs/inductor to buy) + **`J1` Harwin `M50-3150542` (`C6293298`,
  JLCPCB SMT in stock)** + bare `ES1-O2-25-01` O₂ cell (Taobao).

## Checks & fabrication

```sh
cd fwair-o2-co2/single-pcb/pcb
make check   # ERC, DRC with parity, BOM, 3D models, one-side check
make fab     # gerbers, drill, schematic PDF, BOM, pos, zip -> build/fab/
```

```sh
# OpenSCAD fit check & STL export (from repo root)
mkdir -p fwair-o2-co2/single-pcb/mechanical/stl
openscad -o fwair-o2-co2/single-pcb/mechanical/stl/o2-co2-base.stl \
    -D 'print_part="base"' fwair-o2-co2/single-pcb/mechanical/card-fit.scad
openscad -o fwair-o2-co2/single-pcb/mechanical/stl/o2-co2-lid.stl \
    -D 'print_part="lid"' fwair-o2-co2/single-pcb/mechanical/card-fit.scad
```

See [../references.md](../references.md) for all datasheets and mechanical
drawings consulted.
