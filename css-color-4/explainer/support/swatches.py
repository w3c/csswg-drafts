"""Color conversions and SVG drawing shared by the diagram scripts."""

import math


def encode(c):
    """Linear-light sRGB component to gamma-encoded."""
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def decode(c):
    """Gamma-encoded sRGB component to linear-light."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def cube_root(x):
    return math.copysign(abs(x) ** (1 / 3), x)


def linear_srgb_to_oklab(rgb):
    r, g, b = rgb
    l = cube_root(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = cube_root(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = cube_root(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def srgb_to_oklab(rgb):
    return linear_srgb_to_oklab([decode(c) for c in rgb])


def oklch_to_linear_srgb(L, C, h):
    """The result may be outside the sRGB gamut."""
    a = C * math.cos(math.radians(h))
    b = C * math.sin(math.radians(h))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def oklch_to_srgb(L, C, h):
    """As above, gamma-encoded, for colors which must be inside the gamut."""
    linear = oklch_to_linear_srgb(L, C, h)
    if not all(0 <= c <= 1 for c in linear):
        raise ValueError(f"oklch({L} {C} {h}) is outside the sRGB gamut")
    return tuple(encode(c) for c in linear)


def delta_eok2(color1, color2):
    """deltaEOK2, as defined in CSS Color 4, between two sRGB colors."""
    L1, a1, b1 = srgb_to_oklab(color1)
    L2, a2, b2 = srgb_to_oklab(color2)
    return math.hypot(L1 - L2, 2 * (a1 - a2), 2 * (b1 - b2))


def hex_color(rgb):
    return "#" + "".join(f"{round(c * 255):02x}" for c in rgb)


def svg_start(width, height, title, description):
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'role="img" aria-labelledby="title desc" font-family="system-ui, sans-serif" fill="#222">',
        f'  <title id="title">{title}</title>',
        f'  <desc id="desc">{description}</desc>',
        f'  <rect width="{width}" height="{height}" fill="#fff"/>',
    ]


def swatch_row(y, heading, colors, labels):
    """A heading, then labelled swatches of the given sRGB colors."""
    svg = [f'  <text x="30" y="{y}" font-size="18" font-weight="bold">{heading}</text>']
    for i, (color, label) in enumerate(zip(colors, labels)):
        x = 30 + 130 * i
        svg.append(f'  <rect x="{x}" y="{y + 14}" width="120" height="120" fill="{hex_color(color)}"/>')
        svg.append(f'  <text x="{x + 60}" y="{y + 154}" font-size="13" text-anchor="middle">{label}</text>')
    return svg


def write_svg(path, svg):
    path.write_text("\n".join(svg + ["</svg>"]) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {path}")
