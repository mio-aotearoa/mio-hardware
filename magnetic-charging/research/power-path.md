# MagSafe 3 power-path research

The card needs two interfaces. It must obtain power from the Apple cable through the donor assembly, then act as a USB-C Power Delivery (PD) source to the Framework laptop. The [KiCad interface prototype](../pcb/README.md) captures the laptop-side plug. Keep the donor and laptop power paths isolated until the charging circuit has been designed and verified.

## Donor board and cable evidence

| Source | Finding | Implication for the card |
| --- | --- | --- |
| [Apple orderable parts](https://support.apple.com/en-gb/103935) and [iFixit DC-in board listing](https://www.ifixit.com/products/macbook-pro-14-a2442-a2779-a2918-a2992-and-16-a2485-a2780-a2991-magsafe-3-dc-in-board) | Apple identifies the 14-inch M3 Pro/Max assembly as 923-10116 (space black) or 923-10117 (silver). iFixit lists 821-03504 across several 14-inch and 16-inch models, including A2992. | Record the marking on the actual donor. The listings identify assemblies and compatible models. The flex contacts and mating connector still need to be identified. |
| [Apple MagSafe 3 board replacement procedure](https://support.apple.com/en-gb/103913) | Apple uses two retaining screws, two set screws, and the unpowered MagSafe plug as an alignment aid. | Support the flange and set the final enclosure opening with the real plug seated. The flex should carry no pull-off load. |
| [ChargerLAB cable teardown](https://www.chargerlab.com/quick-easy-latest-teardown-of-apple-usb-c-to-magsafe-3-cable-2-m) | The cable contains electronics at both the USB-C and magnetic ends. | Treat the cable as an active assembly and characterize startup and removal with the intended adapter. |
| [Community continuity observation](https://www.reddit.com/r/apple/comments/qscu93) | A contributor reported that the outer magnetic contacts connect to the shell and contacts 2 and 4 appear paired. They proposed the center contact as sense/data. | Use the suggested contact grouping to guide continuity measurements. The report does not identify a flex pinout or establish that the center contact uses the legacy MagSafe 1-Wire protocol. |
| [USB Charging analyzer trace](https://usbchargingblog.wordpress.com/2022/04/22/apple-140w-usb-c-pd-3-1-epr-power-adapter-part-1-how-it-charges-a-16-inch-macbook-pro-2021/) | With the A2452 adapter, the cable initially requested 5 V/100 mA on USB-C. With a working 2021 16-inch MacBook attached, requests moved to 20 V and then 28 V in EPR mode. A hard reset occurred on disconnect. | These are **upstream USB-C PD requests**. The magnetic contacts still need voltage, current-limit and timing measurements, including what the donor presents when attached without a MacBook. |

## Donor flex options

For the first prototype, keep one complete 821-03504 donor as a known-good reference. If its flex fits and the mating connector is available, use a breakout on the custom board. This preserves the factory joints and lets us measure the original assembly before changing it.

For the compact card, keep the original receptacle and mounting flange and replace the Apple flex with a short custom interconnect if that frees enough space or avoids an unavailable mating connector. First map every receptacle termination to the flex, including shield and sense. Inspect both sides for components and trace where they connect. If any circuitry sits on the portion to be removed, determine what it does before specifying a replacement. Confirm the attachment method and test a modified spare against the intact donor for contact resistance, voltage drop, temperature rise and attach/detach behavior. The enclosure and flange should carry plug forces.

```text
USB-C adapter → Apple MagSafe 3 cable → donor receptacle
    → factory flex or verified custom interconnect
    → input protection and power conversion
    → USB-C PD source and plug → Framework laptop
```

## Laptop-side power source

The exact Framework model and bay set the target. Framework documents 20 V/5 A input on the four ports of the listed Intel Laptop 13 models and recommends 20 V for best performance. Its own 60 W adapter provides a baseline for a 20 V/3 A study. Check the chosen model's input capabilities before setting an output target. [Framework Laptop 13 USB port matrix](https://knowledgebase.frame.work/usb-port-definition-matrix-framework-laptop-13-HkHVUHaTge) · [Framework adapter guidance](https://knowledgebase.frame.work/what-kind-of-power-adapter-can-i-use-with-my-framework-laptop-HJGYHVqCd)

The Molex 105444-0001 plug exposes CC on A5 and VCONN on B5. The PD source must handle attach, default 5 V, negotiated voltage changes, current limits, and VBUS discharge on detach. Check the controller's support for a captive plug and the intended CC/VCONN configuration. Keep the upstream MagSafe voltage off the laptop port until the downstream source controls VBUS. [Molex plug drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105444/1054440001_sd.pdf) · [ST source evaluation manual](https://www.st.com/resource/en/user_manual/um2208-getting-started-with-the-stevalisc003v1-stusb4710-evaluation-board-usb-pd-controller-with-onboard-dcdc-stmicroelectronics.pdf)

| Reference | What to take from it |
| --- | --- |
| [ST STEVAL-ISC003V1](https://www.st.com/en/evaluation-tools/steval-isc003v1.html) | A single DC supply feeds a configurable 20 V/3 A USB-C source through a buck regulator. Use its VBUS monitoring, discharge and regulator-control arrangement as a reference. ST lists the evaluation board as not recommended for new designs. |
| [TI TPS25751 datasheet](https://www.ti.com/lit/ds/symlink/tps25751.pdf) and [PMP41062](https://www.ti.com/tool/PMP41062/) | TI demonstrates a 20 V/5 A output using the TPS25751 and a separate bidirectional buck-boost stage. The design illustrates power-path control and sequencing in a battery application. Review source-mode configuration and converter behavior with the measured DC input before selecting this architecture. |

A buck is viable only if the available loaded input stays high enough above the highest advertised output to cover dropout and input-path losses. A rail that can fall below a required output calls for buck-boost or a lower advertised power profile. At 60 W output, even 95% converter efficiency implies roughly 3.2 W of converter loss. Check thermals, the inductor and other component heights against the 1.45 mm overhead, and the complete power path before committing to 60 W in the current enclosure.

## Required bench evidence

1. Identify the donor revision and mating connector. Build an unpowered continuity map from all five magnetic contacts and shell to the flex.
2. Correlate upstream PD messages with magnetic-side power and sense waveforms during attach, load and detach on a known-working MacBook. Record the same setup with the donor alone.
3. Use that data to set the input range and fault ratings, choose a converter and PD controller, and establish a realistic output power target. Validate source attach, voltage transitions and disconnect with a PD sink tester or electronic load before connecting a Framework laptop.

See the [measurement checklist](measurement-checklist.md) for the mechanical checks and measurements to record.
