"""Builds the README posters in assets/ from the portfolio repo (../PortfolioWeb).

    python build.py

Each poster is a self-contained SVG: fonts are subset to the glyphs it uses and embedded,
art is embedded as WebP. Colours, fonts and art follow keaganboucher.com.
The hero (assets/hero.jpg) is made by hand and not built here. The method prints are
Durer, van der Weyden and Raphael (CC0, National Gallery of Art).
"""
import base64, io, shutil
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

SITE = Path(__file__).parent.parent / 'PortfolioWeb' / 'public'
OUT = Path(__file__).parent / 'assets'
OXBLOOD, BLOOD, TEAL, BONE, GROUND = '#320000', '#9a0000', '#00dada', '#eee0c4', '#131313'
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


def webp(im, width, q=82):
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=q)
    return f'data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}', im.height


def wrap(text, n):
    lines, line = [], ''
    for w in text.split():
        if line and len(line) + 1 + len(w) > n:
            lines.append(line)
            line = w
        else:
            line = f'{line} {w}'.strip()
    return lines + [line]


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


def method():
    steps = [
        ('michael', 'Find the problem', 'Interviews, observation, and what people already use. If nobody has the problem, I don\'t build the product.'),
        ('weyden', 'Shape it in Figma', 'Flows, then screens, then a prototype someone can use. Testing decides what stays, not me.'),
        ('george', 'Build it for real', 'React and TypeScript up front, Node and Firebase behind. I build what I design, so nothing is lost in a handoff.'),
        ('raphael', 'Put AI to work', 'AI drafts, sorts and speeds up every stage. A person still makes the final call.'),
    ]
    pad, gap = 24, 16
    cw = (W - 2 * pad - 3 * gap) / 4
    h = 596
    chars = ''.join(t + d for _, t, d in steps)
    style = (font('Eisen', 'Eisenkraft.woff2', chars + 'IV.') + font('Geist', 'Geist.woff2', chars) +
             f""".h{{font:400 38px Eisen;fill:{BONE}}}.n{{font:400 34px Eisen;fill:{TEAL}}}.p{{font:400 15.5px Geist;fill:{BONE}}}
""")
    body = f'<rect width="{W}" height="{h}" fill="{GROUND}"/>'
    for i, (relic, head, text) in enumerate(steps):
        x = pad + i * (cw + gap)
        im = Image.open(SITE / 'relics' / f'{relic}.webp').convert('RGB')
        iw = cw - 40
        src, ih = webp(im, int(iw * 2), 72)
        ih = min(ih / 2, 300)
        body += (f'<g><rect x="{x:.1f}" y="{pad}" width="{cw:.1f}" height="{h - 2 * pad}" fill="{BLOOD}"/>'
                 f'<text class="n" x="{x + 20:.1f}" y="{pad + 46}">{["I", "II", "III", "IV"][i]}.</text>'
                 f'<svg x="{x + 20:.1f}" y="{pad + 66}" width="{iw:.1f}" height="{ih:.1f}" viewBox="0 0 {iw:.1f} {ih:.1f}" preserveAspectRatio="xMidYMid slice">'
                 f'<image href="{src}" width="{iw:.1f}" height="{iw * im.height / im.width:.1f}"/></svg>'
                 f'<text class="h" x="{x + 20:.1f}" y="{pad + 66 + ih + 52:.1f}">{esc(head)}</text>'
                 + ''.join(f'<text class="p" x="{x + 20:.1f}" y="{pad + 66 + ih + 90 + j * 22:.1f}">{esc(l)}</text>'
                           for j, l in enumerate(wrap(text, 31))) + '</g>')
    svg('method.svg', h, 'How I work: find the problem, shape it in Figma, build it for real, put AI to work.', style, body)


def covers():
    for src, dst in [('tacit-cover', 'tacit'), ('azor-cover', 'azor'), ('gh-sift', 'sift'), ('cleate-cover', 'cleate'),
                     ('stakr-cover', 'stakr'), ('gh-she', 'she'), ('gh-beast', 'beast'), ('gh-pour', 'pour')]:
        shutil.copy(SITE / 'work' / f'{src}.jpg', OUT / f'{dst}.jpg')


if __name__ == '__main__':
    method()
    for f, label, num in [('t-work.svg', 'Selected work', 'NO. 01'), ('t-method.svg', 'How I work', 'NO. 02'),
                          ('t-more.svg', 'More work', 'NO. 03'), ('t-tools.svg', 'Toolbox', 'NO. 04'),
                          ('t-off.svg', 'Off the clock', 'NO. 05')]:
        title(f, label, num)
    covers()
    for p in sorted(OUT.glob('*')):
        print(f'{p.name:16} {p.stat().st_size // 1024:>5} KB')
