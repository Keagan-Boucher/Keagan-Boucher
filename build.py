"""Builds the README posters in assets/ from the portfolio repo (../PortfolioWeb).

    python build.py

Each section title is a self-contained SVG with its fonts subset to the glyphs it uses and
embedded. Colours and fonts follow keaganboucher.com. The hero (assets/hero.jpg) is made by
hand and not built here.
"""
import base64, io, shutil
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

SITE = Path(__file__).parent.parent / 'PortfolioWeb' / 'public'
OUT = Path(__file__).parent / 'assets'
BLOOD, TEAL, BONE = '#9a0000', '#00dada', '#eee0c4'
W = 1280


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def font(name, file, text):
    """@font-face for `file`, subset to the characters in `text`."""
    f = TTFont(SITE / 'fonts' / file)
    s = subset.Subsetter()
    s.populate(text=text + ' ')
    s.subset(f)
    f.flavor = 'woff2'
    buf = io.BytesIO()
    f.save(buf)
    return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}"


# A printer's registration mark: teal, so only ever on blood.
def reg(x, y, r=11):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{TEAL}" stroke-width="2.6">'
            f'<circle r="{r * .55}"/><path d="M0 {-r}V{r}M{-r} 0H{r}"/></g>')


# Riso grain over the whole sheet.
GRAIN = ('<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" '
         'numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .55 0"/></filter>')


def svg(name, h, title, style, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img">'
        f'<title>{esc(title)}</title><style>{style}</style><defs>{GRAIN}</defs>{body}'
        f'<rect width="{W}" height="{h}" filter="url(#grain)" opacity=".35"/></svg>', encoding='utf-8')


def title(file, label, num):
    h = 104
    style = (font('Eisen', 'Eisenkraft.woff2', label) + font('Geist', 'Geist.woff2', num) +
             f'.l{{font:400 58px Eisen;fill:{BONE}}}.n{{font:500 15px Geist;fill:{BONE};letter-spacing:2px}}')
    body = (f'<rect width="{W}" height="{h}" fill="{BLOOD}"/><text class="l" x="48" y="72">{esc(label)}</text>'
            f'<text class="n" x="{W - 80}" y="58" text-anchor="end">{num}</text>' + reg(W - 48, 52, 10))
    svg(file, h, label, style, body)


def covers():
    for src, dst in [('tacit-cover', 'tacit'), ('gh-sift', 'sift'), ('gh-she', 'she'), ('gh-beast', 'beast'), ('gh-pour', 'pour')]:
        shutil.copy(SITE / 'work' / f'{src}.jpg', OUT / f'{dst}.jpg')


if __name__ == '__main__':
    for f, label, num in [('t-work.svg', 'Selected work', 'NO. 01'), ('t-more.svg', 'More work', 'NO. 02'),
                          ('t-tools.svg', 'Toolbox', 'NO. 03'), ('t-off.svg', 'Off the clock', 'NO. 04')]:
        title(f, label, num)
    covers()
    for p in sorted(OUT.glob('*')):
        print(f'{p.name:16} {p.stat().st_size // 1024:>5} KB')
