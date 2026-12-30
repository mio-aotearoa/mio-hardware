# Framework O₂ and CO₂ Expansion Card (`fwair-o2-co2`)

An all-in-one, single-PCB Framework expansion card (`30 × 32 mm` footprint,
`9.55 mm` total height — protruding `2.75 mm` below the card floor `Z = 0`)
that logs room-air CO₂ (`Sensirion STCC4` + `SHT40`) and O₂ (`EC Sense
ES1-O2-25-01` + `TI TLV2333` analog front-end) over USB via an `RP2354A`,
reusing 17/22 BOM lines already purchased in LCSC order `SO2612206381`
(including straddle-mount USB-C plug `P1` YWF `PTCMW-H16B-023` `C54829850`).

The card uses a single `0.80 mm` 4-layer PCB with 100% single-sided SMT on
`F.Cu` (58 placed parts including `J1`, the JLCPCB in-stock **Harwin
`M50-3150542` `C6293298` `1.27 mm 2×5P H = 2.20 mm` dual-entry / bottom-entry
SMD female header**), leaving `0.75 mm` of clearance to the bay roof (`0.70 mm`
solid lid roof; trimmed sensor pins end `1.25 mm` below the bay roof). It
passes strict `make check` with **0 ERC errors, 0 DRC errors, 0 unconnected
items, and 0 schematic parity errors**.

> Verify your Framework laptop's underside desk gap at the intended slot is
> `≥ 2.9 mm` before building (`2.75 mm` nominal protrusion, `2.85 mm` max tol).

## Quick build & check commands

```sh
cd fwair-o2-co2/pcb
make check && make fab
```

Generated fabrication outputs go to git-ignored `pcb/build/fab/` and are never
committed.

## Fabrication order notes

- **PCB:** 4 layers (`F.Cu` / `In1.Cu` / `In2.Cu` / `B.Cu`), `0.80 mm` thick,
  `1 oz` copper, `26 × 30 mm` outline. No controlled-impedance stackup is
  requested (USB is full-speed with 27 Ω series resistors).
- **Finish:** ENIG (flat pads for the 0.4 mm pitch `U1`).
- **Ask JLCPCB to confirm:** the `0.2 mm` wide `U1` pads (their page lists
  `0.25 mm` as the smallest SMD pad) and the `0.223 mm` between `J1`'s pin and
  peg holes. The `0.40 mm` vias carry a small-via surcharge.
- **Routed features (Edge.Cuts):** the USB-C edge notch and the two `1.0 mm`
  wide, round-ended thermal slots. Order the board outline milled.
- **Drills:** 173 plated (`164 × 0.20 mm`, `9 × 0.25 mm`) and 7 non-plated
  (`3 × 0.65 mm`, `2 × 0.70 mm`, `2 × 2.20 mm`). The 9 `0.25 mm` holes are the
  `U1` thermal vias (`0.60 mm` pad) inside the exposed pad; request resin filling
  and copper capping to prevent solder loss.
- **Silkscreen:** no reference labels or graphics. Use `card-plan.md` and the
  assembly files for part locations.
- **Assembly:** single-sided SMT on `F.Cu` (58 placed parts). Order the SMT
  from the BOM and position CSV. Test pads `TP1–TP10`, mounting holes and the
  copper net-tie `JP1` are not in the position file.
- **Post-reflow, by hand:** solder straddle-mount `P1` (pads on both faces),
  then trim the `ES1-O2-25-01` pins to `~2.50 mm` and plug the sensor into
  `J1` from `B.Cu`.
- **Cleaning:** no-clean solder paste only. Never wash or ultrasonically clean
  the board after `STCC4` or `SHT40` is fitted.

## BOM summary

- **Already owned (`SO2612206381`, 17 lines):** `U1` `RP2354A` (`C41378174`),
  `U2` `AP2127K-3.3TRG1` (`C156285`), `Y1` `ABM8-272-T3` (`C20625731`), `P1`
  YWF `PTCMW-H16B-023` (`C54829850`), `D1` `TPD2EUSB30DRTR-TP` (`C2844720`),
  `C7` 0603 10 µF (`C96446`), and all 0402 resistors & capacitors.
- **To buy (main PCB, 4 active parts):** `U3` `STCC4-D-R3` (`C49191471`, Taobao),
  `U4` `SHT40-AD1B-R3`/`-R2` (`C2848306`/`C2909890`, Taobao), `U5`
  `TLV2333IDGKR` (`C527573`, LCSC/Taobao), `L1` `AOTA-B201610S3R3-101-T`
  (`C42411119`, LCSC — do **not** substitute `muRata C98035`).
- **To buy (O₂ socket `J1`, JLCPCB SMT in stock):**
  - 1× **Harwin `M50-3150542`** (**LCSC/JLCPCB `C6293298`**, `1.27 mm 2×5P
    H = 2.20 mm` dual-entry / bottom-entry SMD female header with `2× Ø0.55 mm`
    locating pegs; footprint includes `2× Ø0.70 mm` peg NPTH + `3× Ø0.65 mm`
    pin pass-through NPTH).
  - Global/Taobao pegless drop-ins on the same pads: GCT `BD050-10-A-0-0500-L-D`,
    Taobao `1.27 2*5P 双排 贴片排母 塑高2.1mm 下插` / `双面插` (avoid top-entry
    `U型` like `C56779460`).
- **To buy (O₂ sensor, Taobao):**
  - Bare **EC Sense `ES1-O2-25-01`** (`ES1-O2-25%`, `11.5 × 11.5 × 5.8 mm`,
    **not** `ES4-O2-25%`). Never solder directly to the sensor pins; trim pins
    to `~2.50 mm` and plug into `J1` through the PCB from `B.Cu` after reflow.
- **Assembly rule:** Both `STCC4` and `SHT40` require **no-clean solder paste
  only — never wash or ultrasonically clean** the assembled PCB.

![EC Sense ES1-O2-25-01 bare O2 sensor](images/es1-o2-25-01.png)
![EC Sense ES1-O2-25-01 side and pin view](images/es1-o2-25-01-pins.png)

## Measurement limits

| Channel | Sensor | Specified range | Notes |
| --- | --- | --- | --- |
| CO₂ | Sensirion `STCC4` + `SHT40` | 400–5,000 ppm | Thermal conductivity — valid in ambient air; readings shift if background O₂ changes. Weekly 400 ppm ASC baseline. |
| O₂ | EC Sense `ES1-O2-25-01` | 0–25% vol. | Biased 3-electrode cell (−400 to −600 mV, 100 Ω load, −40 to −55 µA in air). Pin order and bias match the [datasheet V1.4](../ES1-O2-25_-01+Oxygen+Gas+Sensor_Datasheet_V1.4_20250206.pdf). It does not dimension the pin-row edge offset (`1.75 mm`, scaled from the drawing), so confirm that on a physical sample. |

## Documentation

- [Design plan & height budget](card-plan.md) & [OpenSCAD fit model](mechanical/card-fit.scad).
- [O₂ sensor options survey](o2-sensor-options.md): comparison of retail,
  OEM, MEMS, and optical O₂ sensor options with manufacturer/distributor links.
- [External references consulted](references.md): all datasheets, drawings,
  APIs, and rejected candidates checked during the design.
- [Earlier board review](board-review.md) & [stock-shell clearance study](clearance.scad).
