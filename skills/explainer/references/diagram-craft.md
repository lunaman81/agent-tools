# Diagram and animation craft

Status: implemented

Polish is in details a viewer never notices: a box that fades in on the word that names it, a label that never touches a line, nothing under the captions. These practices come from the approved reference videos.

## One picture per chapter, built up

- **Fixed positions.** Give every box one place for the whole chapter and reveal it with `G(S.on(k), ...)`. Never move a box to make room later; plan the final picture first, then decide the order of reveals.
- **Grow, do not replace.** Each spoken line adds one thing: a box, an arrow, a result. The viewer watches the system assemble.
- **Cause before effect.** The request appears, then the arrow, then the answer. Use `packet()` to show something travelling once the path exists.
- **Something on screen at once.** Reveal the first element on line 0. Empty first seconds read as dead air.
- **Same thing, same place, same colour** across chapters when it reappears (for example, the Mac always on the right in teal).
- **Hold.** The last line of a chapter should leave a stable picture for about a second (the build adds a 1.1 s pause).

## Keep text and lines apart

- Arrows run between box edges, never through a box or a label. Converging arrows get separate entry points.
- Labels on an arrow sit above it, clear of the arrowhead.
- Boxes fit their content. A `sub` line must fit inside its box with room to spare; mono text renders wider than you expect.
- Several notes on one picture go in a side column, not stacked on the boxes they describe.
- Each annotation points at the part it is about. Check every arrow against the facts.

## Frame zones (1200 x 720 stage)

- Heading at the top left (`head()` draws it at y 52-90). Diagram between y 100 and 600. The phone view crops everything below y 610, and desktop captions sit over the bottom of the stage.
- At least 40 px from the left and right edges. Fill the width; do not leave half the stage empty for a whole chapter.
- Text at 17 px or larger; titles 22-30 px.

## Lint, then look

`check.cjs` catches overlapping labels, sideways scroll and missing hover detail. It cannot judge balance, rhythm or whether the motion explains the idea. Look at every chapter screenshot in `checks/`, and at the final article diagrams, before showing anyone.
