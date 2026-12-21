# Framework Card PCB Placement Plan

## Rev A target

Use the RP2354A firmware target and the Framework USB-C plug card interface.
The existing bench BOM is not the card PCB BOM: its USB-C receptacle and
2.54 mm sensor header are for bench bring-up and do not belong on the final
card board.

This is the electrical and placement definition for the first card revision.
The native KiCad project has a routed board
(`fwair/pcb/fwair-21voc-card.kicad_pcb`: 4 layers, 0.8 mm, 51 footprints) and
a schematic (`fwair/pcb/fwair-21voc-card.kicad_sch`) showing the carrier and
its separately wired 21VOC module. The USB-C plug shield pads (SH) are tied to GND.
`build_board.py` generates the outline, placement, and unrouted board; the
saved board is fully routed. `build_schematic.py` regenerates the schematic
and its companion symbol library from the board. Copper clearance, edge
clearance, hole, hole-to-hole, track-width, and unconnected-item DRC checks pass
with 0 violations. Silkscreen graphics and reference fields were removed to
clear overlap/clipping warnings; the footprint mismatch warning is disabled
because board footprints were intentionally edited. The board is ready for a
fabrication review, not a final order: confirm the 21VOC sensor orientation and
physical pad locations on the purchased module, measure startup current, and
specify plugged/filled vias for the 0.35/0.2 mm via in U1 pad 54 / C9 pad 1.
Several 0.2 mm drill vias may also add a JLCPCB via surcharge.

The Ai-Thinker module manual
specifies an 18 × 15 × 3 mm module, a 3.3 V supply, and less than 40 mW power
(under 12.2 mA at 3.3 V). It does not specify startup-current behavior.

The Framework reference envelope is a 26 × 30 × 0.8 mm PCB inside a 30 × 32 ×
6.8 mm card body. The Framework KiCad template spans X=127–153 mm and
Y=127–157 mm. In the case model, its PCB occupies X=2–28 mm and Y=0–30 mm;
the native KiCad Y axis is reversed relative to the case model. Thus the case
relief at X=5–25 mm and Y=2–18.5 mm (1.0 mm X margins and 1.0/0.5 mm Y margins
around the module) maps to KiCad X=130–150 mm and Y=138.5–155 mm.
The template's mounting holes at (128.7, 146.5) and (151.3, 146.5) map to case
boss centers (3.7, 10.5) and (26.3, 10.5).
Run `fwair/pcb/generate_fab.sh` to generate Gerbers, drill files, BOM, and
placement files under `fwair/pcb/fab/`. Those generated files are ignored by
git; the hand-written order notes are in `fwair/pcb/fab/README.md`.

## Mounting orientation

The carrier's F.Cu faces the lid and B.Cu faces the case floor. Mount the
carrier on the two bosses with M2 screws through H1 (128.7, 146.5) and H2
(151.3, 146.5). The 21VOC sits in the 20 × 16.5 mm through-cut relief and
connects to J3 with four short wires.
The can-up orientation puts the sensing can below the lid vents. For a
can-down installation, the can needs clearance and an air path below the
module. The current enclosure provides an air path above the module.

## Functional blocks

```text
Framework USB-C plug
    ├── USB D+ / D− ── ESD protection ── RP2354A USB
    ├── VBUS ── current measurement link ── 3.3 V regulator ── RP2354A
    └── GND ─────────────────────────────── sensor and RP2354A

RP2354A UART0 TX/RX ── 4-wire sensor connection ── 21VOC module
```

## 21VOC soldering views

Both views look down from the lid side. To go from can up to can down,
turn the module over left-to-right so its side notch moves to the left.
The pad IDs below are assigned in the can-up view and stay with the physical
pads when the module is flipped. Use the [module photo](../../references/21VOC-pins.png)
for the edge-pad functions. Page 2 of the manual gives the 2.54 mm pitch and
15 mm row spacing. Its numbered pin table applies to the 2.0 mm through-hole row.

```text
21VOC facing up                     21VOC facing down
       A1   A2   A3   A4                   A4   A3   A2   A1
       TXD  VCC  NC   NC                   NC   NC   VCC  TXD
┌───────●────●────●────●───────┐    ┌───────●────●────●────●───────┐
│ ○                         ┌──┘    └──┐                         ○ │
│                           └──┐    ┌──┘                           │
│ ○                    ▣ can   │    │                            ○ │
└───────●────●────●────●───────┘    └───────●────●────●────●───────┘
       RXD  NC   NC   GND                  GND  NC   NC   RXD
       B1   B2   B3   B4                   B4   B3   B2   B1
```

| 21VOC edge pad | Module signal | Carrier solder pad | Carrier signal |
| --- | --- | --- | --- |
| A1 | TXD | J3.2 | RP2354A UART0 RX |
| A2 | VCC | J3.4 | 3.3 V via R9 |
| B1 | RXD | J3.3 | RP2354A UART0 TX |
| B4 | GND | J3.1 | GND |

Solder only A1, A2, B1, and B4. Leave the four NC castellations and the
through-hole row bare. The manual specifies a 250 °C iron, up to three
seconds per joint, and low-chlorine rosin flux for hand soldering. Avoid hot
air on the module and keep its sensing openings clear.

The KiCad libraries include `21VOC_Edge_Up` and `21VOC_Edge_Down` as both
symbols and carrier footprints. U3 shows the module in the schematic. J3
holds the four carrier wire pads and the assembly drawing on `F.Fab`.
The drawing depicts the module body, its notch, and both castellated rows
in the cutout. The 3D Viewer shows an approximate fit model in the same
orientation. U3 is excluded from the carrier PCB and assembly exports,
and J3 is excluded from the BOM and placement exports.

The saved project uses can-up. For can-down, replace U3 with the down symbol
and reconnect the four nets by pad ID. In the PCB Editor, change the J3
footprint alone to `fwair:21VOC_Edge_Down`. Set J3's Footprint field in
the schematic to the same library entry. Both orientations use the same
J3 pad positions, numbers, and nets. The change to J3 affects the assembly
drawing and 3D model placement.

## Placement sequence

1. Keep the Framework plug and its required support pads at the insertion end.
2. Place USB ESD protection beside the plug pads and route D+/D− as a short,
   matched pair over a continuous ground reference.
3. Place the RP2354A, crystal, regulator, and their decoupling in the
   insertion-side PCB area. Keep the crystal loop compact and preserve the
   RP2350-family reference power layout.
4. Reserve the exposed end for the sensor. The 18 × 15 mm module sits on the
   case floor under a 20 × 16.5 mm PCB relief, with its sensing can facing the lid
   vents. Keep the MCU, crystal, and regulator out of this airflow path. Route
   four short wires from the module castellations to J3 beside the relief.
5. Add test pads for VBUS, 3V3, GND, UART RX, and UART TX; include a removable
   3V3-to-sensor power link for current measurements.

## Layout gate

The nominal dimensions, power ceiling, pin order, and both pin pitches are now
specified from the manual and module image. Before ordering, confirm pad access
and sensor orientation on the physical board; measure startup and steady current
at 3.3 V; and verify airflow in the card. The preliminary fit model uses a 20 ×
16.5 mm PCB relief at card coordinates X=5–25 mm and Y=2–18.5 mm. Two 0.5 mm
support bridges run beside the Framework mounting holes from Y=142.5 to 150.5
mm. They leave 0.5 mm clearance to the sensor body there and 0.7 mm of PCB
between each hole edge and the sensor body. The hole edge is 0.2 mm from
the relief edge. The longer tabs give tracks room to pass the holes.
The 18 × 15 × 3 mm module sits at X=6–24 mm and Y=3–18 mm on the
case floor from z=1.5 to 4.5 mm, while the PCB occupies z=3.05 to 3.85 mm.
The module therefore passes through the board relief: its top is 0.65 mm above
the PCB top and 0.8 mm below the lid underside (z=5.3 mm). The board does not
support the sensor module; the case floor does.

The fit model is [21voc-fit.scad](../mechanical/21voc-fit.scad). Set
`sensor_face` to `"up"` or `"down"` to view each soldering orientation.
Set `sensor_origin` to explore placement. The three-sided cradle leaves
0.2 mm clearance at the castellated rows and 0.4 mm at the closed side.
Its rails are 0.6 mm wide and rise 1.2 mm from the case floor. The model
uses the manual's module envelope and pad spacing. Substrate thickness,
notch, hole locations, and the sensing-can center are estimated from the
photo. The printable enclosure is for the can-up orientation. Generate
the base and lid from the model and keep the STLs local.

```sh
mkdir -p fwair/mechanical/stl
openscad -o fwair/mechanical/stl/21voc-base.stl -D 'print_part="base"' fwair/mechanical/21voc-fit.scad
openscad -o fwair/mechanical/stl/21voc-lid.stl -D 'print_part="lid"' fwair/mechanical/21voc-fit.scad
```

Treat the output as a preliminary fit check until physical pad access,
sensor orientation, airflow, and print tolerances are confirmed.

The Framework reference CAD and KiCad templates are in the
[ExpansionCards repository](https://github.com/FrameworkComputer/ExpansionCards).
The mechanical model used by the fit file is the in-repository
[Framework expansion card reference](../../magnetic-charging/design/framework_expansion_card_reference.scad),
licensed CC BY 4.0 by its source comments.

The local [Ai-Thinker 21VOC module manual](../../references/383542201021VOC_%E7%BB%BF%E6%9D%BF_%E5%A4%9A%E5%90%88%E4%B8%80%E6%B0%94%E5%91%B3+%E6%B8%A9%E6%B9%BF%E5%BA%A6%E4%BC%A0%E6%84%9F%E5%99%A8%E6%A8%A1%E5%9D%97%E8%AF%B4%E6%98%8E%E4%B9%A6_V01_001.pdf) is the source for the module envelope and electrical summary.
