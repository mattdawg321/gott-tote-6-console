# Gott Tote 6 lunch console

A bolt-together tray for a Gott Tote 6 (model 1806). The cooler drops into the deep bay. Two 12 oz cans sit in front of that, with a wallet tray centered between them. A low bridge with a hand hole connects the two, and a back plate plus a side ear give you something to belt to a bench seat.

This is an original model matched to that layout. It is not the Farm Sip Supreme part and it does not carry their name or part number.

## Will the cooler fit

Published outside sizes for the 1806 disagree. The explicit ones are:

| Listing | Outside size | Result |
| --- | --- | --- |
| 10.5 in long × 7.5 in wide × 9 in tall | fits, with room to spare |
| 11 in long × 8 in wide × 9 in tall | fits, 5 mm (0.20 in) per side |
| 10.5 × 9 × 7.75, sides not labeled | fits if the 9 in figure is the height |

The pocket is **289.4 × 213.2 mm (11.39 × 8.39 in)** inside, corners rounded to 16 mm. Walls are 76 mm tall, so they grab the bottom 3 inches of the cooler.

Tape the base of your cooler before the long print. If either side is bigger than the pocket, change `POCKET_L` / `POCKET_W` at the top of `make_console.py` and rerun it. A loose fit is already built in. A tight one is not.

Cans are sized for a standard 12 oz can (66 mm). The bores are 73 mm across and 48 mm deep. The wallet tray is 112 × 78 mm and 18 mm deep.

## Overall size

About 25 in long, 8.8 in wide at the bay, 10.2 in across the back plate. Too long for one piece on a normal printer, so it is split.

## What to print

- Printer bed 250 mm or bigger: everything in `stl/bed-250mm/`. The back plate is the only part split in half.
- Bed around 220 mm (Ender 3 and similar): `stl/bed-220mm/`. Bay, cup pod, and back plate are split left/right.

| Part | Prints |
| --- | --- |
| `01_bay_rear` | flat, pocket facing up |
| `02_bay_front` | flat, pocket facing up. Has the belt ear. |
| `03_bridge` | flat |
| `04_cup_pod` | flat, cups facing up |
| `05_skirt_left` / `05_skirt_right` | rotate so the 8 mm thickness is the Z height |

No supports. PETG if it lives in a truck cab. 0.20 mm layers, 4 walls, 25% gyroid infill. The pocket floor is only 5 mm, so the extra walls matter more than infill.

## Hardware

M4 × 16 mm button-head screws and nylon locknuts.

- 250 mm set: 16 screws
- 220 mm set: 23 screws (the extras stitch the left/right splits)

Heads go in the counterbores. Nuts go on the underside. Assemble it on a bench, then set it on the seat.

Order: bay rear to bay front, bridge onto the bay, cup pod onto the bridge, back plate onto the rear wall. The left/right halves (220 mm set, and the skirt on both) stitch along the center of the floor.

## Changing a size

`make_console.py` is the whole model. The fit numbers are the first block. Run:

```bash
python3 make_console.py
```
