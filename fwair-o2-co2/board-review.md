# Board review of the O2 and CO2 card

Reviewed on 23 December 2026. Files: `pcb/o2-co2-card.kicad_pcb`,
`pcb/o2-co2-card.kicad_sch`, `pcb/o2-co2-card.kicad_dru`,
`pcb/o2-co2.pretty/`, and the datasheets listed in
[card-plan.md](card-plan.md#sources).

## Checks that passed

- `cd pcb && make check` gives 0 ERC violations, 0 DRC violations, 0
  unconnected items, and 0 schematic-parity issues. The BOM has 26 rows and
  every row has an LCSC part number.
- The board is 26.05 x 30.05 mm as drawn (26 x 30 mm plus the 0.05 mm line
  width), 0.8 mm thick, 4 copper layers.
- H1 and H2 sit at (128.7, 146.5) and (151.3, 146.5): case (3.7, 10.5) and
  (26.3, 10.5), as the Framework reference gives.
- The two thermal slots are at x 128.2-135.8 and 144.2-151.8, y 144.0-145.0:
  case X 3.2-10.8 and 19.2-26.8 at Y 12.0-13.0, 1.0 mm wide. This matches
  the slot table in `card-plan.md`. The rails are 1.2 mm and the center
  bridge is 8.4 mm.
- Part positions match the placement table in `card-plan.md`: U3 at 140.0,
  150.8; U4 at 140.0, 147.4; U5 at 133.5, 142.0; J1 pads at 131-137, y 154.0;
  U1 at 148.6, 133.68; L1 on the bottom side.
- Pin maps match the datasheets. STCC4: 1 SCL, 2 SDA_C, 3 ADDR (GND, so
  0x64), 4 VSS, 5 SDA, 6 VDDIO, 7 VDD, 8 SCL_C. SHT40: 1 SDA, 2 SCL, 3 VDD,
  4 VSS. RP2354A: pin 27 GPIO16 (CO2_SDA), pin 28 GPIO17 (CO2_SCL), pin 40
  GPIO26/ADC0 (O2_ADC).
- The SHT40 sits on the STCC4 SDA_C/SCL_C bus with no extra pull-ups, as the
  STCC4 datasheet asks. The 2.2 kOhm pull-ups are only on the CO2 bus.
- The SHT40 footprint matches the KiCad library, and its F.Cu rule area
  blocks copper under the sensor except at the four pads.
- The design rules match the JLCPCB capability page read on 23 December 2026:
  inner track and space 0.09 mm, pad-to-track 0.1 mm, SMD pad-to-pad 0.15 mm,
  copper-to-routed-edge 0.2 mm, via hole 0.2 mm with 0.35 mm pad,
  hole-to-hole 0.2 / 0.45 / 0.5 mm.
- The placement file lists 57 parts (23 bottom, 34 top) and includes L1. The
  test pads TP1 to TP10 carry the nets that `README.md` lists.

## Problems

### 1. The O2 gain clips before the top of the range

The ES1 datasheet gives 0.23 nA/ppm +/- 0.04 and a range of 0-25 % vol. At
25 % the cell current is 0.23 nA/ppm x 250,000 ppm = 57.5 uA (47.5 to
67.5 uA over the sensitivity tolerance).

R18 is 30 kOhm and O2_VBIAS is 1.65 V (R12/R13, equal 10 kOhm). The largest
current the stage can pass is (3.3 - 1.65) V / 30 kOhm = 55 uA, and less
with op-amp headroom. So the ADC input clips below 25 %.

At 0.23 nA/ppm that limit is about 23.9 % vol. At 0.27 nA/ppm it is about
20.4 % vol., which is at air level. A cell at the high end of the
sensitivity range cannot show air, let alone 25 %.

A feedback resistor of about 20 to 22 kOhm covers 0 to 25 % with margin:
67.5 uA x 22 kOhm = 1.49 V, so the output stays between 0.16 V and 3.14 V.

`card-plan.md` and `README.md` present 0-25 % vol. as the channel range, so
the resistor value and that text disagree.

### 2. The O2 bias sign is not proven

The datasheet gives a bias of -400 mV to -600 mV. The card sets O2_VBIAS to
1.65 V and O2_VRE to 1.18 V (R14 18 kOhm, R15 10 kOhm). That puts the
working electrode 470 mV above the reference electrode. If "bias" means the
working electrode is below the reference electrode, the R14/R15 divider is
inverted.

The magnitude is in range, 470 mV is between 400 and 600 mV. Only the sign
is open. Do not connect a bare cell until the vendor confirms it.

### 3. Inner-layer copper under the SHT40

The SHT4x datasheet says "There shall be no copper under the sensor other
than at the pin pads." The footprint rule area enforces this on F.Cu only.

The O2_CE net runs on In2.Cu under the sensor body, at about (140.51,
146.75). Add a rule area for the inner and bottom layers if the rule is read
to cover all layers.

### 4. Dead-end copper

DRC reports 11 dangling track ends and 2 dangling vias. Most are 0.05 to
0.07 mm stubs left from via fan-out. One is longer: O2_ADC runs on F.Cu from
(152.57, 142.13) to (151.50, 143.20) and connects to nothing.

None of these break connectivity, but remove them before an order. They add
copper beside the sensor and no function.

### 5. The thermal slots are at the fab limit

The slots are 1.0 mm wide. JLCPCB lists 1.0 mm as the minimum non-plated
slot width, and it does not support slots with square corners. The corners
of these slots are square in the board file, so the fab will round them
with its router bit.

Either widen the slots to about 1.2 mm or draw them with round ends. The
1.0 mm width matches the fit model, so widening also changes
`mechanical/card-fit.scad` and the slot text in `card-plan.md`.

### 6. No copper pour

The board has no zones and no GND pour. All GND is tracks. The base fwair
card is the same, so this is a design choice, not a defect. It does make the
"keep the top and bottom copper planes out from under the sensors" line in
`card-plan.md` moot.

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
