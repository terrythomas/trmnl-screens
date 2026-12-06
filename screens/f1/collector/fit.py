"""How the Poster lays out a circuit outline on each device: the angle and weather-box slot that draw it largest,
its width and where the north arrow goes (spec: Outline angle, weather slot and north arrow; ADR-0011, ADR-0013).

The numbers in DEVICES are measured from the Poster CSS in src/full.liquid. Change either and bump LAYOUT,
so cached outlines are laid out again.
"""

import math

LAYOUT = 2
# The longer side of a drawn outline, in path units.
SIZE = 1000
# No outline turns further than this from north-up, and it only turns if that makes it this much larger.
MAX_TURN, MIN_GAIN = 90, 1.2
# Per device, in CSS px: the outline area above the tickets (w, h) and the smallest name block in its top-left
# corner (name_w, name_h); the line width; the name's capital size and the location's text size, for estimating
# their widths; the weather box (weather_w, weather_h) and its gap from the name block; the north arrow's radius
# (its box at any angle), the white gap it keeps and the search step. h leaves room for the tickets' weather line.
DEVICES = {
    "x": {"w": 968, "h": 570, "name_w": 416, "name_h": 252, "line": 14, "caps": 104, "text": 22,
          "weather_w": 240, "weather_h": 100, "weather_gap": 24, "arrow": 64, "gap": 30, "step": 8},
    "og": {"w": 760, "h": 347, "name_w": 276, "name_h": 167, "line": 9, "caps": 68, "text": 16,
           "weather_w": 150, "weather_h": 66, "weather_gap": 16, "arrow": 39, "gap": 16, "step": 6},
}
# Where the weather box can go: right of the name block, level with its top, or under it, level with its left
# edge. Ties go to the first.
SLOTS = ("below", "right")


def layout(coordinates: list[list[float]], name: str, location: str) -> dict:
    """The outline as the payload carries it: per device, a path turned to that device's angle, with its weather
    slot, width and arrow."""
    line = _dense(coordinates)
    turned = {a: _normalise(_project(line, a)) for a in range(-MAX_TURN, MAX_TURN + 1)}
    return {dev: _device(coordinates, turned, _box(d, name, location)) for dev, d in DEVICES.items()}


def _device(coordinates, turned, box):
    def scale(angle, slot):
        return _scale(turned[angle], box, _blocks(box, slot))

    best = max(((a, s) for s in SLOTS for a in turned), key=lambda c: (round(scale(*c), 9), -abs(c[0]), -SLOTS.index(c[1])))
    upright = max(SLOTS, key=lambda s: (round(scale(0, s), 9), -SLOTS.index(s)))
    angle, slot = best if scale(*best) >= scale(0, upright) * MIN_GAIN else (0, upright)
    s = scale(angle, slot)

    pts = _normalise(_project(coordinates, angle))
    w, h = max(x for x, _ in pts), max(y for _, y in pts)
    area_w, area_h = box["w"] - box["line"], box["h"] - box["line"]
    # The template anchors the outline to the bottom-right corner of the area, at this share of its width.
    placed = [(area_w - w * s + x * s, area_h - h * s + y * s) for x, y in pts]
    north = _arrow(placed, box, area_w, area_h, _blocks(box, slot))
    return {"d": "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z", "w": round(w), "h": round(h),
            "angle": angle, "slot": slot, "width": round(s * w / area_w * 100, 2),
            "north": [round(north[0] / area_w * 100, 2), round(north[1] / area_h * 100, 2)] if north else None}


def _blocks(box, slot):
    """What the outline keeps clear of, as rectangles from the area's top-left corner (width, height): the name
    block, and the space from that corner to the far corner of the weather box in its slot."""
    name_w, name_h, gap = box["name_w"], box["name_h"], box["weather_gap"]
    if slot == "right":
        return [(name_w, name_h), (name_w + gap + box["weather_w"], box["weather_h"])]
    return [(name_w, name_h), (box["weather_w"], name_h + gap + box["weather_h"])]


def _box(device, name, location):
    """The device's numbers, with the name block widened to fit this Grand Prix's name and location."""
    first = name.split(" Grand Prix")[0]
    # shortcut: widths are estimated from letter counts (0.62 em per heavy capital, 0.56 em per location
    # letter); measure the rendered text instead if a long name ever clips.
    name_w = max(device["name_w"], round(0.62 * device["caps"] * len(first)) + 24,
                 round(0.56 * device["text"] * len(location)) + 24)
    return {**device, "name_w": name_w}


def _project(coordinates, angle):
    """[lon, lat] points to screen points, north-up then turned clockwise by angle degrees.
    Longitude is scaled by cos(latitude) so the shape is true; y grows downwards."""
    k = math.cos(math.radians(sum(lat for _, lat in coordinates) / len(coordinates)))
    a = math.radians(angle)
    cos, sin = math.cos(a), math.sin(a)
    return [(lon * k * cos + lat * sin, lon * k * sin - lat * cos) for lon, lat in coordinates]


def _normalise(pts):
    left, top = min(x for x, _ in pts), min(y for _, y in pts)
    scale = SIZE / max(max(x for x, _ in pts) - left, max(y for _, y in pts) - top)
    return [((x - left) * scale, (y - top) * scale) for x, y in pts]


def _dense(coordinates, k=4):
    """The closed line with k points per segment, so no corner of the track slips between two points."""
    ring = coordinates if coordinates[0] == coordinates[-1] else [*coordinates, coordinates[0]]
    return [[a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k] for a, b in zip(ring, ring[1:]) for i in range(k)]


def _scale(pts, box, blocks):
    """The largest scale for pts anchored bottom-right in the area that keeps the line out of every block.
    A point clears a block if it sits right of it or below it, and each gives a largest scale directly."""
    area_w, area_h = box["w"] - box["line"], box["h"] - box["line"]  # the line's half-width stays inside
    x1, y1 = max(x for x, _ in pts), max(y for _, y in pts)
    best = min(area_w / x1 if x1 else math.inf, area_h / y1 if y1 else math.inf)
    for block_w, block_h in blocks:
        for x, y in pts:
            right = (area_w - block_w) / (x1 - x) if x < x1 else math.inf
            below = (area_h - block_h) / (y1 - y) if y < y1 else math.inf
            best = min(best, max(right, below))
    return best


def _arrow(line, box, area_w, area_h, blocks):
    """The arrow's centre: outside the circuit, clear of the line and the blocks by the gap, as close to the
    line as that allows; among equally close spots, the one furthest from the blocks. None if nowhere fits."""
    r, gap, step = box["arrow"], box["gap"], box["step"]
    segments = list(zip(line, line[1:] + line[:1]))
    best = None
    for cy in range(r, int(area_h - r) + 1, step):
        for cx in range(r, int(area_w - r) + 1, step):
            to_name = min(math.hypot(max(cx - bw, 0), max(cy - bh, 0)) for bw, bh in blocks) - r
            if to_name < gap:
                continue
            to_line = min(_to_segment(cx, cy, a, b) for a, b in segments) - box["line"] / 2 - r
            if to_line < gap or _inside(cx, cy, segments):
                continue
            key = (round(to_line / 8), -to_name)
            if best is None or key < best[0]:
                best = (key, (cx, cy))
    return best[1] if best else None


def _to_segment(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy) if dx or dy else 0
    t = min(max(t, 0), 1)
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def _inside(px, py, segments):
    """Even-odd ray cast: is the point inside the closed circuit?"""
    crossings = 0
    for (x0, y0), (x1, y1) in segments:
        if (y0 > py) != (y1 > py) and px < x0 + (py - y0) * (x1 - x0) / (y1 - y0):
            crossings += 1
    return crossings % 2 == 1
