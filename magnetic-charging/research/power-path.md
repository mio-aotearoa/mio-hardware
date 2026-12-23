# MagSafe 3 power-path research

The card needs two interfaces. It must obtain power from the Apple cable through the donor assembly, then act as a USB-C Power Delivery (PD) source to the Framework laptop. The [KiCad interface prototype](../pcb/README.md) captures the laptop-side plug. Keep the donor and laptop power paths isolated until the charging circuit has been designed and verified.

## Donor board and cable evidence

| Source | Finding | Implication for the card |
| --- | --- | --- |
| [Apple orderable parts](https://support.apple.com/en-gb/103935) and [iFixit DC-in board listing](https://www.ifixit.com/products/macbook-pro-14-a2442-a2779-a2918-a2992-and-16-a2485-a2780-a2991-magsafe-3-dc-in-board) | Apple identifies the 14-inch M3 Pro/Max assembly as 923-10116 (space black) or 923-10117 (silver). iFixit lists 821-03504 across several 14-inch and 16-inch models, including A2992. | Record the marking on the actual donor. The listings identify assemblies and compatible models. Confirm the receptacle-side solder terminations on the actual donor. |
| [Apple MagSafe 3 board replacement procedure](https://support.apple.com/en-gb/103913) | Apple uses two retaining screws, two set screws, and the unpowered MagSafe plug as an alignment aid. | Support the flange and set the final enclosure opening with the real plug seated. The flex should carry no pull-off load. |
| [ChargerLAB cable teardown](https://www.chargerlab.com/quick-easy-latest-teardown-of-apple-usb-c-to-magsafe-3-cable-2-m) | The cable contains electronics at both the USB-C and magnetic ends. | Treat the cable as an active assembly and characterize startup and removal with the intended adapter. |
| [Community continuity observation](https://www.reddit.com/r/apple/comments/qscu93) | A contributor reported that the outer magnetic contacts connect to the shell and contacts 2 and 4 appear paired. They proposed the center contact as sense/data. | Use the suggested contact grouping to guide continuity measurements. The report does not identify a flex pinout or establish that the center contact uses the legacy MagSafe 1-Wire protocol. |
| [USB Charging analyzer trace](https://web.archive.org/web/20220423222115/https://usbchargingblog.wordpress.com/2022/04/22/apple-140w-usb-c-pd-3-1-epr-power-adapter-part-1-how-it-charges-a-16-inch-macbook-pro-2021/) (archived copy; the original page now returns 404) | With the A2452 adapter, the cable initially requested 5 V/100 mA on USB-C. With a working 2021 16-inch MacBook attached, requests moved to 20 V and then 28 V in EPR mode. A hard reset occurred on disconnect. | These are **upstream USB-C PD requests**. The magnetic contacts still need voltage, current-limit and timing measurements, including what the donor presents when attached without a MacBook. |

## Open verification items

- [ ] Load the Reddit thread directly and confirm the contributor's contact grouping. Only search snippets were available during the fact-check.

## Custom direct-solder donor interconnect

Retain the Apple MagSafe receptacle and mounting flange, remove the factory flex, and connect the verified receptacle terminations to J1 on the main PCB with a custom flexible tail in Candidate B. Short insulated leads can stand in for it during bench characterization. No Apple logic-board socket is required. The flange and enclosure carry mating and pull-off loads. Support the interconnect near both ends and check the solder and insulation stack against the 1.45 mm clearance above the PCB.

The [photo measurements](photo-measurements.md#direct-solder-design-remeasurement) suggest a roughly 11 mm-wide factory flex exit and about 2.2 mm pitch between five inner visible spots. J1 provides a similarly sized landing area on the main board. Its numbering is a design choice and has no verified correspondence to the donor's spot order. Keep the two proposed raw-power paths, two proposed returns, sense, and shield separate during mapping. Inspect the factory flex for components before removal and identify their function before committing to the replacement interconnect.

```text
USB-C adapter → Apple MagSafe 3 cable → donor receptacle and flange
    → custom direct-solder interconnect → J1 on the custom PCB
    → input protection and power conversion
    → USB-C PD source and plug → Framework laptop
```

## Board count and package choice

Both candidates place input protection, conversion and the PD source on one rigid main board. Candidate A brings a rigid tongue directly to the donor and needs a measured seating plane and a clear approach to the terminals. Candidate B uses a separate, passive flex tail that accommodates height and position differences. Candidate B is the current electrical layout, with replaceable insulated leads as a bench fixture. The mechanical comparison is in the [Rev 0.4 fit-check](../design/README.md#two-candidates).

At a 17 mm donor study depth, a 32 mm body leaves only **11.4 mm** of rigid PCB depth, about 30% less board area than the **16.4 mm** layout. The default [Rev 0.4 shell](../design/README.md#rev-04-fit-check) adds 5 mm on the exposed end to retain that board area and its laptop-side datums. The roof clearance above the PCB stays **1.45 mm**. Confirm real fit and thermal feasibility before choosing parts or committing to a power rating.

## Laptop-side power source

The exact Framework model and bay set the target. Framework documents 20 V/5 A input on the four ports of the listed Intel Laptop 13 models and recommends 20 V for best performance. Its own 60 W adapter provides a baseline for a 20 V/3 A study. Check the chosen model's input capabilities before setting an output target. [Framework Laptop 13 USB port matrix](https://knowledgebase.frame.work/usb-port-definition-matrix-framework-laptop-13-HkHVUHaTge) · [Framework adapter guidance](https://knowledgebase.frame.work/what-kind-of-power-adapter-can-i-use-with-my-framework-laptop-HJGYHVqCd)

The Molex 105444-0001 plug exposes CC on A5 and VCONN on B5. The PD source must handle attach, default 5 V, negotiated voltage changes, current limits, and VBUS discharge on detach. Check the controller's support for a captive plug and the intended CC/VCONN configuration. Keep the upstream MagSafe voltage off the laptop port until the downstream source controls VBUS. [Molex plug drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf) · [ST source evaluation manual](https://www.st.com/resource/en/user_manual/um2208-getting-started-with-the-stevalisc003v1-stusb4710-evaluation-board-usb-pd-controller-with-onboard-dcdc-stmicroelectronics.pdf)

| Reference | What to take from it |
| --- | --- |
| [ST STEVAL-ISC003V1](https://www.st.com/en/evaluation-tools/steval-isc003v1.html) | A single DC supply feeds a configurable 20 V/3 A USB-C source through a buck regulator. Use its VBUS monitoring, discharge and regulator-control arrangement as a reference. ST lists the evaluation board as not recommended for new designs. |
| [TI TPS25751 datasheet](https://www.ti.com/lit/ds/symlink/tps25751.pdf) and [PMP41062](https://www.ti.com/tool/PMP41062/) | TI demonstrates a 20 V/5 A output using the TPS25751 and a separate bidirectional buck-boost stage. The design illustrates power-path control and sequencing in a battery application. Review source-mode configuration and converter behavior with the measured DC input before selecting this architecture. |

A buck is viable only if the available loaded input stays high enough above the highest advertised output to cover dropout and input-path losses. A rail that can fall below a required output calls for buck-boost or a lower advertised power profile. At 60 W output, even 95% converter efficiency implies roughly 3.2 W of converter loss. Check thermals, the inductor and other component heights against the 1.45 mm overhead, and the complete power path before committing to 60 W in the current enclosure.

## Required bench evidence

1. Identify the donor revision. Map the intact assembly, then verify continuity from each exposed post-removal termination to the five magnetic contacts and shell.
2. Correlate upstream PD messages with magnetic-side power and sense waveforms during attach, load and detach on a known-working MacBook or a verified reference setup. Compare the intact donor and modified spare, then check what the modified donor presents on its own.
3. Use that data to set the input range and fault ratings, choose a converter and PD controller, and establish a realistic output power target. Validate source attach, voltage transitions and disconnect with a PD sink tester or electronic load before connecting a Framework laptop.

See the [measurement checklist](measurement-checklist.md) for the mechanical checks and measurements to record.
