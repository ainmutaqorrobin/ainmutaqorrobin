"""Draws assets/trail.svg and assets/trail-phone.svg, the banner of the README.

To add a stage, edit STAGES and run:

    pip install fonttools
    python assets/make_trail.py MartianMono.ttf

The font is Martian Mono (OFL): https://github.com/google/fonts/tree/main/ofl/martianmono
Letters are drawn as shapes, because an image on GitHub cannot load a font.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

STAGES = [
    ('Feb 2024', 'Angular'),
    ('Jul 2024', 'Next.js'),
    ('Jul 2025', 'Microservices'),
    ('Dec 2025', 'CI/CD'),
    ('Jan 2026', 'AWS'),
    ('Jul 2026', 'My own CLI'),
    ('Now', 'Kubernetes'),
]

INK, LINE, EDGE = '#0f0f0e', '#4a4841', '#2f2e2a'
FG, DIM, ACCENT = '#eceae1', '#a5a196', '#ffb224'
TRAVEL = 4.2  # seconds. Nothing moves for longer than five.
START = 0.5


class Type:
    """Turns text into SVG shapes at one weight."""

    def __init__(self, path, weight):
        self.font = instantiateVariableFont(TTFont(path), {'wght': weight, 'wdth': 100})
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()

    def width(self, text, size):
        units = sum(self.glyphs[self.cmap[ord(c)]].width for c in text)
        return units * size / 1000

    def draw(self, text, x, y, size, fill, anchor='start', cls=''):
        if anchor == 'middle':
            x -= self.width(text, size) / 2
        parts, at = [], 0
        for char in text:
            glyph = self.glyphs[self.cmap[ord(char)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda n: f'{n:g}')
            glyph.draw(pen)
            if pen.getCommands():
                parts.append(f'<path d="{pen.getCommands()}" transform="translate({at} 0)"/>')
            at += glyph.width
        scale = size / 1000
        klass = f' class="{cls}"' if cls else ''
        return (
            f'<g{klass} fill="{fill}"><g transform="translate({x:.2f} {y:.2f}) '
            f'scale({scale:g} {-scale:g})">{"".join(parts)}</g></g>'
        )


def style(axis, distance):
    last = len(STAGES) - 1
    delays = ''.join(
        f'.s{i}{{animation-delay:{START + TRAVEL * i / last:.2f}s}}' for i in range(len(STAGES))
    )
    scale = 'scaleX' if axis == 'X' else 'scaleY'
    return f'''<style>
.dot{{opacity:0}}
.cursor{{animation:blink 1.1s steps(1) 4}}
.lit{{animation:light .45s ease-out both}}
.trail{{transform-box:fill-box;transform-origin:0 0;animation:grow {TRAVEL}s linear {START}s both}}
.dot{{animation:travel {TRAVEL}s linear {START}s}}
{delays}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes light{{from{{opacity:0}}}}
@keyframes grow{{from{{transform:{scale}(0)}}}}
@keyframes travel{{0%{{opacity:1;transform:none}}97%{{opacity:1}}100%{{opacity:0;transform:translate{axis}({distance}px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>'''


def document(width, height, label, body, css):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{label}">{css}'
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="14" '
        f'fill="{INK}" stroke="{EDGE}"/>{body}</svg>\n'
    )


def node(i, x, y):
    box = f'x="{x - 7}" y="{y - 7}" width="14" height="14"'
    if i == len(STAGES) - 1:
        # Still open: what I am learning now.
        return (
            f'<rect {box} fill="{INK}" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="3 2.6"/>'
            f'<rect class="lit s{i}" {box} fill="{INK}" stroke="{ACCENT}" stroke-width="1.5" '
            'stroke-dasharray="3 2.6"/>'
        )
    return (
        f'<rect {box} fill="{INK}" stroke="{LINE}" stroke-width="1.5"/>'
        f'<rect class="lit s{i}" {box} fill="{ACCENT}"/>'
    )


def dot(x, y):
    return (
        f'<g class="dot"><circle cx="{x}" cy="{y}" r="13" fill="{ACCENT}" fill-opacity=".25"/>'
        f'<circle cx="{x}" cy="{y}" r="6" fill="{FG}"/></g>'
    )


def headline(bold, lines, x, y, size, leading):
    out = [bold.draw(text, x, y + i * leading, size, FG) for i, text in enumerate(lines)]
    end = x + bold.width(lines[-1], size) + size * 0.12
    bottom = y + (len(lines) - 1) * leading
    out.append(
        f'<rect class="cursor" x="{end:.1f}" y="{bottom - size * 0.8:.1f}" '
        f'width="{size * 0.5:.1f}" height="{size * 0.88:.1f}" fill="{ACCENT}"/>'
    )
    return ''.join(out)


def wide(regular, bold, label):
    width, height, y = 860, 316, 224
    left, right = 78, width - 86
    step = (right - left) / (len(STAGES) - 1)
    body = regular.draw('Robin / Kuala Lumpur', 44, 56, 13, DIM)
    body += headline(bold, ['I learn by building.'], 42, 130, 50, 0)
    body += f'<path d="M{left} {y}H{right}" stroke="{LINE}" stroke-width="1.5"/>'
    body += f'<rect class="trail" x="{left}" y="{y - 1.25}" width="{right - left - 7}" height="2.5" fill="{ACCENT}"/>'
    for i, (when, what) in enumerate(STAGES):
        x = round(left + step * i, 1)
        final = i == len(STAGES) - 1
        body += node(i, x, y)
        body += regular.draw(when, x, y - 24, 11, DIM, 'middle')
        body += regular.draw(what, x, y + 36, 12.5, ACCENT if final else FG, 'middle')
    return document(width, height, label, body + dot(left, y), style('X', right - left))


def tall(regular, bold, label):
    width, x, top, step = 400, 48, 236, 52
    bottom = top + step * (len(STAGES) - 1)
    body = regular.draw('Robin / Kuala Lumpur', 32, 48, 14, DIM)
    body += headline(bold, ['I learn by', 'building.'], 30, 114, 47, 56)
    body += f'<path d="M{x} {top}V{bottom}" stroke="{LINE}" stroke-width="1.5"/>'
    body += f'<rect class="trail" x="{x - 1.25}" y="{top}" width="2.5" height="{bottom - top - 7}" fill="{ACCENT}"/>'
    for i, (when, what) in enumerate(STAGES):
        y = top + step * i
        final = i == len(STAGES) - 1
        body += node(i, x, y)
        body += regular.draw(when, x + 28, y + 5, 14, DIM)
        body += regular.draw(what, x + 130, y + 5.5, 16, ACCENT if final else FG)
    return document(width, bottom + 44, label, body + dot(x, top), style('Y', bottom - top))


if __name__ == '__main__':
    regular, bold = Type(sys.argv[1], 400), Type(sys.argv[1], 700)
    stages = ', '.join(f'{what} in {when}' for when, what in STAGES[:-1])
    label = f'I learn by building. {stages}. Learning {STAGES[-1][1]} now.'
    here = Path(__file__).parent
    (here / 'trail.svg').write_text(wide(regular, bold, label))
    (here / 'trail-phone.svg').write_text(tall(regular, bold, label))
