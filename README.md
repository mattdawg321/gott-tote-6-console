# Gott Tote 6 bench console

A bolt-together tray matched to the black console in the photos. The cooler sits in the tall bin. A hand hole is framed by the low center rails. Two drink wells and a shallow litter bin are on the front pod. A curved hook under the back catches the front of a bench cushion.

The four pieces screw together in the middle. This is an original model of that layout. It does not carry anyone else's name or part number.

## Fit

| | Size |
| --- | --- |
| Cooler pocket | 270 x 219 mm (10.63 x 8.62 in) |
| Bin walls | 88 mm tall, about 3.5 in of grab |
| Overall | 410 x 235 mm (16.1 x 9.25 in) |
| Left well | 80 mm, a Yeti-size tumbler |
| Right well | 66 mm, a normal can or bottle |
| Center bin | shallow pocket for a phone or litter |

A Gott lunch tote about 10.5 in long and 8 in wide drops into the bin and bridges the hand hole. The side rails and the rear floor hold it. Tape the base of your cooler and test the fit before the long print. If it is bigger than the pocket, say so and the pocket gets opened up.

## What to print

Bed 250 mm or bigger: everything in `stl/bed-250mm/`, one file per piece.

Bed around 220 mm: `stl/bed-220mm/`. The wide pieces are split left/right.

| File | How it sits on the bed |
| --- | --- |
| `01_cooler_bay` | flat, bin opening up |
| `02_center_bridge` | flat |
| `03_cup_pod` | flat, cups up |
| `04_seat_hook` | flange down. The curved horn may want a little support at the tip |

No supports on the bay, bridge, or cup pod. PETG if it lives in a truck. 0.20 mm layers, 4 walls, 25% gyroid. The floors are thin, so the extra walls matter more than infill.

## Hardware

- 12 x #8-32 x 1 in screws for the rails. Heads sit in the counterbores. The screws thread into the pilot holes in the mating piece. Don't crank them.
- 2 x #8-32 x 3/4 in screws for the seat hook, up into the bay walls.
- A 220 mm bed also needs one #8-32 x 1 in screw per splice hole (7 extra on that set).

## Assembly

1. Bridge onto the bay. The bridge cap sits on the bay tongue. Six screws.
2. Cup pod onto the bridge. Six screws.
3. Seat hook under the back of the bay. Two short screws.
4. Set the cooler in the bin. Wells point toward you.

## Changing a size

The numbers are the first block in `make_console.py`. Run:

```bash
python3 make_console.py
```
