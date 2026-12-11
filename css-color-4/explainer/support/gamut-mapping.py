#!/usr/bin/env python3
"""Generate ../images/gamut-mapping.svg

Top row: ten sRGB colors with the same Oklch lightness and chroma,
evenly spaced in hue. Their chroma is then tripled, which puts all of
them outside sRGB, and they are brought back in two ways:
with the CSS Color 4 Ray Trace gamut mapping algorithm (middle row)
and by clipping the gamma-encoded sRGB components (bottom row).

Usage: python gamut-mapping.py
"""

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the repository
from swatches import (
    encode, hex_color, linear_srgb_to_oklab, oklch_to_linear_srgb,
    oklch_to_srgb, srgb_to_oklab, svg_start, write_svg,
)

OUTPUT = Path(__file__).resolve().parent.parent / "images" / "gamut-mapping.svg"

LIGHTNESS = 0.75
CHROMA = 0.13  # about the most that all ten hues can have, inside sRGB
BOOST = 3
HUES = range(0, 360, 36)


def clip(rgb):
    return tuple(min(max(c, 0.0), 1.0) for c in rgb)


def cast_ray(start, end):
    """Where the ray from start towards end meets the surface of the
    linear-light RGB cube, or None. Follows "cast a ray" in CSS Color 4.
    """
    tnear, tfar = -math.inf, math.inf
    direction = []
    for a, b in zip(start, end):
        d = b - a
        direction.append(d)
        if d != 0:
            t1, t2 = (0 - a) / d, (1 - a) / d
            tnear = max(min(t1, t2), tnear)
            tfar = min(max(t1, t2), tfar)
        elif a < 0 or a > 1:
            return None

    length = max(abs(d) for d in direction)
    magnitude = max(abs(c) for c in (*start, *end))
    if length <= magnitude * 1e-12 or tnear > tfar or tfar < 0:
        return None
    if tnear < 0:
        tnear = tfar
    if math.isinf(tnear):
        return None
    return tuple(a + d * tnear for a, d in zip(start, direction))


def ray_trace(L, C, h):
    """CSS Color 4 Ray Trace gamut mapping of an Oklch color to sRGB.
    Returns gamma-encoded sRGB.
    """
    if L >= 1:
        return (1.0, 1.0, 1.0)
    if L <= 0:
        return (0.0, 0.0, 0.0)

    anchor = clip(oklch_to_linear_srgb(L, 0, h))
    current = oklch_to_linear_srgb(L, C, h)

    if not all(0 <= c <= 1 for c in current):
        low, high = 1e-12, 1 - 1e-12
        last = current
        for i in range(4):
            if i > 0:
                # back onto the path of constant lightness and hue
                _, a, b = linear_srgb_to_oklab(current)
                current = oklch_to_linear_srgb(L, math.hypot(a, b), h)
            intersection = cast_ray(anchor, current)
            if intersection is None:
                current = last
                break
            if i > 0 and all(low < c < high for c in current):
                anchor = current
            current = last = intersection

    return tuple(encode(c) for c in clip(current))


def naive_clip(L, C, h):
    """Clamp each gamma-encoded sRGB component to [0, 1]."""
    # The transfer function is increasing and maps 0 to 0 and 1 to 1,
    # so clamping before encoding gives the same result, and avoids
    # raising a negative number to a fractional power.
    return tuple(encode(c) for c in clip(oklch_to_linear_srgb(L, C, h)))


def oklch_labels(rgb):
    """Lightness, chroma and hue of a gamma-encoded sRGB color."""
    L, a, b = srgb_to_oklab(rgb)
    hue = round(math.degrees(math.atan2(b, a))) % 360
    return [f"L {L:.0%}", f"C {math.hypot(a, b):.3f}", f"H {hue}°"]


def build_rows():
    boosted = CHROMA * BOOST
    for h in HUES:
        if all(0 <= c <= 1 for c in oklch_to_linear_srgb(LIGHTNESS, boosted, h)):
            raise ValueError(f"hue {h} is still inside sRGB after boosting chroma")

    return [
        (
            f"Inside sRGB: oklch({LIGHTNESS:.0%} {CHROMA} H)",
            [oklch_to_srgb(LIGHTNESS, CHROMA, h) for h in HUES],
        ),
        (
            f"Chroma × {BOOST}, then Ray Trace gamut mapped to sRGB",
            [ray_trace(LIGHTNESS, boosted, h) for h in HUES],
        ),
        (
            f"Chroma × {BOOST}, then clipped in gamma-encoded sRGB",
            [naive_clip(LIGHTNESS, boosted, h) for h in HUES],
        ),
    ]


def build_svg(rows):
    width, height = 932, 530
    svg = svg_start(
        width, height,
        "Gamut mapping compared with clipping",
        f"Three rows of ten colors, evenly spaced in Oklch hue. The first row is inside sRGB. "
        f"The other rows have {BOOST} times the chroma, which is outside sRGB, and are brought "
        f"back inside it: the second by Ray Trace gamut mapping, which keeps lightness and hue, "
        f"the third by clipping, which changes both.",
    )

    for n, (heading, colors) in enumerate(rows):
        y = 30 + 170 * n
        svg.append(f'  <text x="30" y="{y}" font-size="18" font-weight="bold">{heading}</text>')
        for i, color in enumerate(colors):
            x = 30 + 88 * i
            svg.append(f'  <rect x="{x}" y="{y + 14}" width="80" height="80" fill="{hex_color(color)}"/>')
            for line, label in enumerate(oklch_labels(color)):
                svg.append(
                    f'  <text x="{x + 40}" y="{y + 110 + 15 * line}" '
                    f'font-size="12" text-anchor="middle">{label}</text>'
                )

    return svg


if __name__ == "__main__":
    write_svg(OUTPUT, build_svg(build_rows()))
