# Reading sizes from Toyota's fastener numbers

Checked against sizes that the catalog itself prints. Anything not listed here stays unknown.

- **`91xxx-CDDLL`, hexagon bolts: thread diameter `DD` and length under the head `LL`, in mm.** `C` is the strength class: a digit (`6` is 6T), or a letter in newer numbers, which nobody explains.
  - Sources: a Toyota forklift repair manual ([retold here](https://toyotaspace.com/toyota-forklift-bolt-torque-chart/)), and a [list of measured bolts](https://overlandmetric.com/pages/toyota-hardware-database).
  - Checked: 91612-61045 is printed in the catalog as `10-1.25PX45-30`: M10x1.25, 45 long, with 30 of thread. The list has 91611-B0845 as M8 × 45.
  - Lengths over 99 don't fit two digits. Don't read those.
- **`90105-DDxxx`, special bolts: only the diameter.** The rest is a serial number. Checked: 90105-08164 is printed as `8-1.00PX23-15`, 90105-12208 as `12-1.25PX29.5-23`. **Numbers with a letter there (`90105-W0201`) say nothing.**
- **`90177`, `90178`, `90179` nuts and `90119` bolts: probably the diameter too.** Seen on parts that fit it, not checked. Mark it `estimated`.
- **The first four digits say what it is**: 9155 flange bolt, 9167 flange bolt with a washer, 9161 hex bolt with a spring washer, 9162 and 9163 with a flat one, 9321 and 9331 pan head screws, 9356 self-tapping, 9413 hex nut, 9415 flange nut. From measured bolts and shops' names, collected in `factory/facts.json`. **Unknown**: 9151, 9164, 93229, 94185.
- **Screws, `93xxx-CD0LL`**: `D` is the thread's diameter, `LL` the length. Checked: 93219-14008 is M4 x 8. **Nuts, `94xxx-CDDxx`**: `DD`. Checked: 94130-61200 is M12.
- **Clips, `90467-DDxxx`: `DD` isn't the hole, and not always the stem.** 90467-10183 fits a 7 mm hole, 90467-09050 too. Take sizes from shops.
- **Hose clamps, probably**: 96136-42501 is for 25 mm, 96111-10650 for 65. One case fits, so `estimated`.
- **The pitch is never in the number.** M6x1.0 is safe: Toyota's torque table knows no other. **M8 isn't**: the table says 1.25, and the caliper bolts of this car have 1.0. M10 and M12 are usually 1.25.
- **In the catalog's notes**, `*8-1.00PX23-15` means M8, pitch 1.0, length 23, of which 15 is thread. `query` shows notes.
- **Wrench sizes aren't in the number either.** JIS says 12 mm for M8, but this car's caliper slide bolts (90105-08164, M8) take 14, as its owner found while working on it. What fitted the car beats the standard.
- **On drawings, `(4)` after a number means four of them**, and ※1 and ※2 are explained at the bottom.
