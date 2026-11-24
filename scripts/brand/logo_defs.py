"""SINDHU logo candidates, hand-built as SVG from plain geometry (no raster generation, no stock imagery).

Everything lives on a 1024 x 1024 grid. Each candidate is a function returning SVG elements (a string) for the MARK only;
`wrap()` puts it in an <svg>. Colours are passed in, so the same geometry gives the full-colour, one-colour and reversed versions.
Construction notes: assets/branding/design_notes.md
"""
import math

GRID = 1024
NAVY, GOLD, PAPER = "#0B1F3A", "#D9A441", "#F5F1E8"       # primary, accent, neutral
INK = "#0B1F3A"


def lum(hexcol):
    """WCAG relative luminance."""
    h = hexcol.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _pt(cx, cy, r, deg):
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))


def s_centerline(cx=512, cy=512, r=136, a0=-12, a1=168, f=lambda x: x):
    """Centre line of the S: two half-turns of radius r (upper circle opens left, lower circle opens right), joined at the middle with a common
    horizontal tangent. a0 = start angle on the upper circle, a1 = end angle on the lower circle (degrees, screen coordinates)."""
    c1 = (cx, cy - r)
    c2 = (cx, cy + r)
    p0 = _pt(*c1, r, a0)
    pm = (cx, cy)
    p1 = _pt(*c2, r, a1)
    d = (f"M{p0[0]:.1f} {p0[1]:.1f}A{r} {r} 0 1 0 {pm[0]} {pm[1]}"
         f"A{r} {r} 0 1 1 {p1[0]:.1f} {p1[1]:.1f}")
    return d


def s_gap(cx=512, cy=512, r=136, a0=-62, a1=118):
    """The same S, trimmed at both ends: this is the split that turns one stroke into two parallel river strokes."""
    return s_centerline(cx, cy, r, a0, a1)


# ---- candidate A: S made of two parallel river strokes ------------------------------------------------------------------
def cand_a(fg, uid="a", detail=True):
    """detail=False drops the split: the solid-S silhouette used at <= 32 px, where a 36-unit gap would be under one pixel."""
    w = 148
    if not detail:
        return f'<path d="{s_centerline()}" fill="none" stroke="{fg}" stroke-width="{w}" stroke-linecap="round"/>'
    return (f'<defs><mask id="{uid}m" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="1024">'
            f'<rect width="1024" height="1024" fill="#fff"/>'
            f'<path d="{s_gap()}" fill="none" stroke="#000" stroke-width="36" stroke-linecap="round"/></mask></defs>'
            f'<path d="{s_centerline()}" fill="none" stroke="{fg}" stroke-width="{w}" stroke-linecap="round" mask="url(#{uid}m)"/>')


# ---- candidate B: river delta, three strokes converging into one -------------------------------------------------------
def cand_b(fg, uid="b", detail=True):
    w = 96
    streams = ("M232 240C232 560 512 520 512 812", "M512 330V812", "M792 240C792 560 512 520 512 812")
    return "".join(f'<path d="{d}" fill="none" stroke="{fg}" stroke-width="{w}" stroke-linecap="round"/>' for d in streams)


# ---- candidate C: rounded square with a negative-space S --------------------------------------------------------------
def cand_c(fg, uid="c", detail=True):
    side, x0, rx = 800, 112, 212
    d = s_centerline(512, 512, 112, -12, 168)
    return (f'<defs><mask id="{uid}m" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="1024">'
            f'<rect width="1024" height="1024" fill="#fff"/>'
            f'<path d="{d}" fill="none" stroke="#000" stroke-width="116" stroke-linecap="round"/></mask></defs>'
            f'<rect x="{x0}" y="{x0}" width="{side}" height="{side}" rx="{rx}" fill="{fg}" mask="url(#{uid}m)"/>')


CANDIDATES = {
    "A_river_S": {"fn": cand_a, "title": "Monogram S from two parallel river strokes"},
    "B_delta": {"fn": cand_b, "title": "Indus delta, three strokes converging"},
    "C_negative_S": {"fn": cand_c, "title": "Rounded square with negative-space S"},
}


def mark(cid, fg, uid=None, detail=True):
    return CANDIDATES[cid]["fn"](fg, uid or cid.split("_")[0].lower(), detail)


def wrap(inner, size=None, bg=None, view=(0, 0, GRID, GRID), title=None):
    w = f' width="{size}" height="{size}"' if size else ""
    t = f"<title>{title}</title>" if title else ""
    b = f'<rect x="{view[0]}" y="{view[1]}" width="{view[2]}" height="{view[3]}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view[0]} {view[1]} {view[2]} {view[3]}"{w}>{t}{b}{inner}</svg>'
