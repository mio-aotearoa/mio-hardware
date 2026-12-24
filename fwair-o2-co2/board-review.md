# Board review of the O2 and CO2 card

Reviewed on 23 December 2026. Files: `pcb/o2-co2-card.kicad_pcb`,
`pcb/o2-co2-card.kicad_sch`, `pcb/o2-co2-card.kicad_dru`,
`pcb/o2-co2.pretty/`, and the datasheets listed in
[two-pcb/card-plan.md](two-pcb/card-plan.md#sources).

Note: the detailed checklist below is the historical review of the earlier
two-sided routed board (commit `26c0954`). As of 24 December 2026, the board
has been updated to the locked `SO2612206381` BOM (`P1` YWF `PTCMW-H16B-023`,
`U2` Diodes `AP2127K-3.3`, `D1` `TPD2EUSB30DRTR-TP`, `C7` 0603, `U5` TI
`TLV2333`, `ADC_AVDD` RC filter, `R16` moved to WE, `−535 mV` bias) and fully
routed on 4 layers (`F.Cu`/`In1.Cu` solid GND plane/`In2.Cu`/`B.Cu`). Strict
`make check` passes with **0 ERC errors, 0 DRC errors or warnings,
0 unconnected items, and 0 schematic parity errors**, with all 58 placed
components on `F.Cu`. See [two-pcb/card-plan.md](two-pcb/card-plan.md) and [single-pcb/card-plan.md](single-pcb/card-plan.md) for current specs.

## Checks that pass

- `cd pcb && make check` gives 0 ERC violations, 0 DRC violations, 0
  unconnected items, and 0 schematic-parity issues. The BOM has 26 rows and
  every row has an LCSC part number.
- The board is 26.05 x 30.05 mm as drawn (26 x 30 mm plus the 0.05 mm line
  width), 0.8 mm thick, 4 copper layers.
- H1 and H2 sit at (128.7, 146.5) and (151.3, 146.5): case (3.7, 10.5) and
  (26.3, 10.5), as the Framework reference gives.
- The two thermal slots are at x 128.2-135.8 and 144.2-151.8, y 144.0-145.0:
  case X 3.2-10.8 and 19.2-26.8 at Y 12.0-13.0, 1.0 mm wide, with 0.5 mm
  round ends. This matches the slot table in `card-plan.md`. The rails are
  1.2 mm and the center bridge is 8.4 mm.
- Part positions matched the two-sided placement table of that time: U3 at
  140.0, 150.8; U4 at 140.0, 147.4; U5 at 133.5, 142.0; J1 pads at 131-137,
  y 154.0; U1 at 148.6, 133.68; L1 on the bottom side.
- Pin maps match the datasheets. STCC4: 1 SCL, 2 SDA_C, 3 ADDR (GND, so
  0x64), 4 VSS, 5 SDA, 6 VDDIO, 7 VDD, 8 SCL_C. SHT40: 1 SDA, 2 SCL, 3 VDD,
  4 VSS. RP2354A: pin 27 GPIO16 (CO2_SDA), pin 28 GPIO17 (CO2_SCL), pin 40
  GPIO26/ADC0 (O2_ADC).
- The SHT40 sits on the STCC4 SDA_C/SCL_C bus with no extra pull-ups, as the
  STCC4 datasheet asks. The 2.2 kOhm pull-ups are only on the CO2 bus.
- No copper runs under the SHT40 body on any layer, except the four pad
  entry stubs. The footprint rule area covers F.Cu and a board rule area with
  the same shape covers In1, In2, and B.Cu.
- The design rules match the JLCPCB capability page read on 23 December 2026:
  inner track and space 0.09 mm, pad-to-track 0.1 mm, SMD pad-to-pad 0.15 mm,
  copper-to-routed-edge 0.2 mm, via hole 0.2 mm with 0.35 mm pad,
  hole-to-hole 0.2 / 0.45 / 0.5 mm.
- A GND pour fills F.Cu and B.Cu, with island removal on. A fill keepout
  covers the STCC4 cap and the SHT40 rule areas stop the fill there too.
- Every placed part has a 3D body. The STCC4, SHT40, RP2350A, L1, and
  USB-C plug P1 bodies are simple WRL boxes in `pcb/o2-co2.3dshapes/`,
  because the KiCad libraries have no model for those parts. The other parts
  use the stock KiCad models through `${KICAD10_3DMODEL_DIR}`. The local
  footprints in `pcb/o2-co2.pretty/` now carry the same model path, so a part
  re-placed from the library keeps its body. J1, the test pads, and the
  mounting holes have no body, as they are bare copper or holes.
- To confirm the bodies load, run `cd pcb && make models`. It exports the
  board to STEP and names each model file it cannot find. The VRML export does
  not report a missing model, so it cannot serve as the check.
- The stock model names end in `.step`, because KiCad 10 ships STEP files
  only. A system that compresses the stock library to `.stpZ` (Nix, Gentoo
  with the `stpz` flag) cannot open those names, so its 3D viewer drops every
  stock part: the resistors, the capacitors, the LDO, U5, the LED, the crystal
  and the ESD diode. The five local WRL parts still show. `make models`
  reports this case and passes. On a stock KiCad 10 it finds every model.
- The P1 body follows the Molex 1054440001 drawing: steel shell 8.25 × 2.40
  mm and 6.84 mm long, rear body 8.30 × 2.50 mm, and 9.18 mm from the mating
  face to the rear end. With the PCB edge 2.92 mm ahead of the rear end, the
  shell stands 6.26 mm past the PCB edge, so it passes through the card end.
  The earlier body was only 1.86 mm deep, which left the plug inside the card
  and made it look flat. Measure a real plug to confirm the nose length; the
  figure with the cap adds 12.00 mm numbers that this body does not model.
  The stock reference base has a round-ended 8.49 × 2.63 mm slot centred at
  Z = 3.515, so it cuts 1 mm into the corners of this shell. The base view of
  `mechanical/card-fit.scad` now cuts a rectangular 8.3 × 2.5 mm opening
  through the end wall; the stock reference module is unchanged.
- The placement file lists 57 parts, all on the top face, and includes L1. The
  test pads TP1 to TP10 carry the nets that `README.md` lists.

## What the review found and what changed

### 1. The O2 gain clipped before the top of the range

The ES1 datasheet gives 0.23 nA/ppm +/- 0.04 and a range of 0-25 % vol. At
25 % the cell current is 57.5 uA, and 67.5 uA at the top of the sensitivity
tolerance. With R18 = 30 kOhm and O2_VBIAS = 1.65 V, the stage could pass
only 55 uA, so the ADC input clipped below 25 %.

Change: R18 is now 20 kOhm (LCSC C25765). 67.5 uA gives 1.35 V across it, so
the output stays between 0.30 V and 1.65 V. This also covers the 30 % vol.
overload for a typical cell. C28 10 nF is unchanged.

### 2. The O2 bias sign was inverted

The datasheet gives a bias of -400 mV to -600 mV, which for these cells means
the working electrode sits below the reference electrode. The board put it
above: O2_VBIAS 1.65 V, O2_VRE 1.18 V. That is +470 mV.

Sources for the sign: the Honeywell OP19 note says "the sensing electrode held
at 600 mV below the reference electrode", and the SGX AN2 table lists O2 at
-600 mV. Both are linked in `card-plan.md`.

Change: R14 and R15 swapped. R14 is now 10 kOhm (top, from SENSOR_VCC) and
R15 is 18 kOhm (to GND), so O2_VRE = 2.12 V and the working electrode sits
0.47 V below the reference electrode. Both values are in the -400 to -600 mV
band. The TIA output now falls with O2, which matches the SGX note.

### 3. Inner-layer copper under the SHT40

The SHT4x datasheet says "There shall be no copper under the sensor other
than at the pin pads." The footprint rule area enforced this on F.Cu only,
and the O2_CE net ran on In2.Cu under the package.

Change: O2_CE now runs west of the sensor on In2.Cu. A board rule area with
the footprint's own shape (pad entry notches included) covers In1, In2, and
B.Cu. The SHT_SCL via at the pad edge stays in the notch, so it is not
covered.

### 4. Dead-end copper

DRC reported 11 dangling track ends and 2 dangling vias. Most were 0.05 to
0.2 mm crumbs from the base fwair card's fan-out. One was a 5.9 mm O2_ADC
spur from the via at (152.57, 137.76).

Change: the O2_ADC spur and 94 dead stub segments are gone. Four track ends
and three vias remain flagged. Removing any of them breaks a net, because
they connect to a pad by copper overlap and not at an endpoint. `make check`
still passes with 0 unconnected items.

### 5. The thermal slots had square corners

JLCPCB lists 1.0 mm as the minimum non-plated slot width and does not support
slots with square corners.

Change: the slots keep the 1.0 mm width and the same length, but the ends are
round with a 0.5 mm radius. `card-fit.scad` draws the same shape.

### 6. GND pour

The board had no zones and no GND pour, so all GND was tracks. The base fwair
card is the same, and the zones were never added.

Change: a GND zone on F.Cu and B.Cu, filled with thermal reliefs. A rule area
stops the fill under the STCC4 cap, because copper there couples the
thermal-conductivity sensor to the board. The SHT40 rule areas already stop
the fill under that sensor. Island removal is set to always, so the fill has
no floating copper. DRC stays clean.

### Note: U1 thermal via ring

The nine U1 thermal vias have a 0.25 mm hole and a 0.6 mm pad, so the ring is
0.175 mm. JLCPCB recommends 0.20 mm and accepts 0.15 mm as the absolute
minimum. This passes, with less than the recommended ring.

## Not verifiable from text

- The ES1 pin length (3.5 mm), tab width, pin pitch, and the C/S/R contact
  labels come from a drawing image. Confirm them on the drawing.
- The JLCPCB stock count is a dated snapshot.

## Repeat the checks

```sh
cd fwair-o2-co2/pcb
make check
# include the warnings, not only the errors
kicad-cli pcb drc -o /tmp/full-drc.rpt o2-co2-card.kicad_pcb
```
