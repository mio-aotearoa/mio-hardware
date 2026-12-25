# Framework O₂ and CO₂ Expansion Card (`fwair-o2-co2`)

An all-in-one Framework expansion card (`30 × 32 mm` footprint) that logs
room-air CO₂ (`Sensirion STCC4` + `SHT40`) and O₂ (`EC Sense ES1-O2-25-01` +
`TI TLV2333` analog front-end) over USB via an `RP2354A`, reusing 17/21 BOM
lines already purchased in LCSC order `SO2612206381` (including straddle-mount
USB-C plug `P1` YWF `PTCMW-H16B-023` `C54829850`).

Both variants below use the exact same `ES1-O2-25-01` bare cell and the
JLCPCB in-stock **Harwin `M50-3150542` (`C6293298`, `1.27 mm 2×5P H = 2.20 mm`
dual-entry / bottom-entry SMD female header)**, and both pass strict
`make check` with **0 ERC errors, 0 DRC errors, 0 unconnected items, and 0
schematic parity errors**.

## Variants

| Variant | Folder | PCBs to fab | Below card floor (`Z < 0`) | Total height | Lid roof over socket | Best for |
| --- | --- | --- | ---: | ---: | ---: | --- |
| **Two-PCB recessed** *(Option A)* | [two-pcb/](two-pcb/card-plan.md) | 2 (`0.8 mm` main + `0.6 mm` `o2-bridge`) | **`1.95 mm`** | **`8.75 mm`** | `0.15 mm` (PA6T top; live pins `0.75 mm` below roof) | **Guaranteed clearance** above Framework's ~2.8–3.0 mm rubber feet on any slot |
| **Single-PCB direct** | [single-pcb/](single-pcb/card-plan.md) | **1** (`0.8 mm` main only) | **`2.75 mm`** | **`9.55 mm`** | **`0.75 mm`** (solid lid roof; live pins `1.25 mm` below roof) | **Simplest single-board build** (verify your laptop desk gap ≥ `2.9 mm` first) |

## Quick build & check commands

```sh
# Two-PCB recessed variant (1.95 mm below card floor)
cd fwair-o2-co2/two-pcb/pcb
make check && make fab

# Single-PCB direct variant (2.75 mm below card floor)
cd fwair-o2-co2/single-pcb/pcb
make check && make fab
```

Generated fabrication outputs go to each variant's git-ignored `pcb/build/fab/`
folder and are never committed.

## Shared BOM summary

- **Already owned (`SO2612206381`, 17 lines):** `U1` `RP2354A` (`C41378174`),
  `U2` `AP2127K-3.3TRG1` (`C156285`), `Y1` `ABM8-272-T3` (`C20625731`), `P1`
  YWF `PTCMW-H16B-023` (`C54829850`), `D1` `TPD2EUSB30DRTR-TP` (`C2844720`),
  `C7` 0603 10 µF (`C96446`), and all 0402 resistors & capacitors.
- **To buy (main PCB, 4 active parts):** `U3` `STCC4-D-R3` (`C49191471`, Taobao),
  `U4` `SHT40-AD1B-R3`/`-R2` (`C2848306`/`C2909890`, Taobao), `U5`
  `TLV2333IDGKR` (`C527573`, LCSC/Taobao), `L1` `AOTA-B201610S3R3-101-T`
  (`C42411119`, LCSC — do **not** substitute `muRata C98035`).
- **To buy (O₂ socket, JLCPCB SMT in stock):**
  - 1× **Harwin `M50-3150542`** (**LCSC/JLCPCB `C6293298`**, `1.27 mm 2×5P
    H = 2.20 mm` dual-entry / bottom-entry SMD female header with `2× Ø0.55 mm`
    locating pegs; Footprint includes `2× Ø0.70 mm` peg NPTH + `3× Ø0.58 mm`
    pin pass-through NPTH).
  - Global/Taobao pegless drop-ins on the same pads: GCT `BD050-10-A-0-0500-L-D`,
    Taobao `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插` / `双面插` (avoid top-entry
    `U型` like `C56779460`).
- **To buy (O₂ sensor, Taobao):**
  - Bare **EC Sense `ES1-O2-25-01`** (`ES1-O2-25%`, `11.5 × 11.5 × 5.8 mm`,
    **not** `ES4-O2-25%`). Never solder directly to the sensor pins; trim pins
    and plug into the socket after reflow.
- **Assembly rule:** Both `STCC4` and `SHT40` require **no-clean solder paste
  only — never wash or ultrasonically clean** the assembled PCB.

![EC Sense ES1-O2-25-01 bare O2 sensor](images/es1-o2-25-01.png)
![EC Sense ES1-O2-25-01 side and pin view](images/es1-o2-25-01-pins.png)

## Measurement limits

| Channel | Sensor | Specified range | Notes |
| --- | --- | --- | --- |
| CO₂ | Sensirion `STCC4` + `SHT40` | 400–5,000 ppm | Thermal conductivity — valid in ambient air; readings shift if background O₂ changes. Weekly 400 ppm ASC baseline. |
| O₂ | EC Sense `ES1-O2-25-01` | 0–25% vol. | Biased 3-electrode cell (−400 to −600 mV, 100 Ω load, −40 to −55 µA in air). Confirm bias polarity & `1.75 mm` pin-row edge offset on a physical sample before ordering final PCBs. |

## Shared documentation

- [O₂ sensor options survey](o2-sensor-options.md): comparison of retail,
  OEM, MEMS, and optical O₂ sensor options with manufacturer/distributor links.
- [External references consulted](references.md): all datasheets, drawings,
  APIs, and rejected candidates checked during the design.
- [Two-PCB design plan](two-pcb/card-plan.md) & [fit model](two-pcb/mechanical/card-fit.scad).
- [Single-PCB design plan](single-pcb/card-plan.md) & [fit model](single-pcb/mechanical/card-fit.scad).
- [Earlier board review](board-review.md) & [stock-shell clearance study](clearance.scad).
