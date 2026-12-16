"""Colour maths for Fixer. Standard library only."""
import math

# Machado, Oliveira and Fernandes (2009), full severity, applied to linear RGB.
CVD = {
    "deutan": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.011820, .042940, .968881)),
    "protan": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
}


def to_linear(hex_):
    out = []
    for i in (1, 3, 5):
        c = int(hex_[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return out


def from_linear(rgb):
    out = "#"
    for c in rgb:
        c = min(1, max(0, c))
        c = 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
        out += "%02X" % round(c * 255)
    return out


def _oklch_to_linear(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + .3963377774 * a + .2158037573 * b) ** 3
    m = (L - .1055613458 * a - .0638541728 * b) ** 3
    s = (L - .0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
            -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)


def oklch(L, C, H):
    """Hex for an OKLCH colour. Out of gamut: give up chroma, keep lightness and hue."""
    while True:
        rgb = _oklch_to_linear(L, C, H)
        if C <= 0 or all(-1e-4 <= c <= 1.0001 for c in rgb):
            return from_linear(rgb)
        C = max(0, C - .001)


def _oklab_linear(rgb):
    r, g, b = rgb
    l = max(0, .4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    m = max(0, .2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = max(0, .0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    return (.2104542553 * l + .7936177850 * m - .0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + .4505937099 * s,
            .0259040371 * l + .7827717662 * m - .8086757660 * s)


def oklab(hex_):
    return _oklab_linear(to_linear(hex_))


def lch(hex_):
    L, a, b = oklab(hex_)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def distance(x, y, cvd=None):
    """Oklab distance, optionally as seen with a colour vision deficiency."""
    def see(h):
        rgb = to_linear(h)
        if cvd:
            rgb = [min(1, max(0, sum(k * c for k, c in zip(row, rgb)))) for row in CVD[cvd]]
        return _oklab_linear(rgb)
    return math.dist(see(x), see(y))


def luminance(hex_):
    return sum(k * c for k, c in zip((.2126, .7152, .0722), to_linear(hex_)))


def contrast(x, y):
    """WCAG 2 contrast ratio."""
    hi, lo = sorted((luminance(x), luminance(y)), reverse=True)
    return (hi + .05) / (lo + .05)


def flatten(over, under):
    """Composite #RRGGBB[AA] over an opaque colour, the way an editor paints it."""
    if len(over) == 7:
        return over
    k = int(over[7:9], 16) / 255
    return "#" + "".join(
        "%02X" % round(int(over[i:i + 2], 16) * k + int(under[i:i + 2], 16) * (1 - k)) for i in (1, 3, 5))
