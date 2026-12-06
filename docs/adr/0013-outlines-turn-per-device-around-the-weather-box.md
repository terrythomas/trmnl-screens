# Outlines turn per device, around the weather box

The F1 screen now shows the track weather in a box beside the name block, so the circuit outline has to fit around it as well. The box has two slots, right of the name block or under it, and the collector picks the slot together with the outline's angle: whichever pair draws the outline largest. Across the 2026 calendar the box costs nothing for 22 of 23 circuits; only Silverstone gets a little smaller on the X.

The same change lets each device choose its own angle, instead of one angle scored on both. The X's outline area is wide and the OG's is wider still, so a track can fit best sideways on one and upright on the other: Las Vegas is 25% larger sideways on the OG but 9% smaller on the X, so a shared angle kept it upright on both. Now the X keeps Las Vegas upright and the OG turns it. The rule is otherwise ADR-0011's: at most a quarter-turn, and only when that draws the outline at least 20% larger.

The cost is that the X and the OG can show the same track at different angles, and the payload carries two paths per circuit instead of one (about 2 KB more). This refines [ADR-0011](0011-outlines-rotate-to-fit.md).

## Considered Options

- **One angle for both devices**: one path, the same picture on each, but several tracks smaller than they could be on one device (Las Vegas, Brazil and Qatar on the OG).
- **A fixed weather corner**: simpler, but the corner that suits one track is in the way on another; with the slot chosen per device, the box almost never costs outline size.
- **Weather in the tickets only**: no fit change, but no room in the tickets for the time at the circuit.
