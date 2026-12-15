"""Rebuild TapSurf profile SVGs. Run from the repository root.
Needs: pip install fonttools brotli ; npm i @fontsource/montserrat
Logos in profile/assets/logos are read, never changed."""
import os, re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
V, C, D = '#8A3DFF', '#F4F6FB', '#2A1159'   # violet, cloud white, deep violet shade
A = 'profile/assets'
F = {w: TTFont(f'node_modules/@fontsource/montserrat/files/montserrat-latin-{w}.woff')
     for w in ('400-normal', '700-normal', '700-italic')}

def text(s, x, y, size, fill=C, font='400-normal', anchor='middle'):
    """Text as outlines, so Montserrat renders everywhere."""
    f = F[font]; gs = f.getGlyphSet(); cm = f.getBestCmap(); k = size / f['head'].unitsPerEm
    width = sum(gs[cm[ord(c)]].width for c in s) * k
    if anchor == 'middle': x -= width / 2
    out = ''
    for c in s:
        g = cm[ord(c)]; p = SVGPathPen(gs); gs[g].draw(p)
        out += f'<path transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})" d="{p.getCommands()}"/>'
        x += gs[g].width * k
    return f'<g fill="{fill}">{out}</g>'

def logo(name, x, y, w, fill=C):
    src = open(f'{A}/logos/{name}.svg').read()
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    vw, vh = map(float, vb.split()[2:])
    body = src[src.index('>') + 1:src.rindex('</svg>')].replace('#8A3DFF', fill)
    return f'<svg x="{x}" y="{y}" width="{w}" height="{w*vh/vw:.1f}" viewBox="{vb}">{body}</svg>'

def save(path, w, h, label, body, css=''):
    if css:
        css = f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
    open(f'{A}/{path}', 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{label}">{css}{body}</svg>')

def wave(y, amp, w, opacity, cls):
    # period 400, so a 400 unit shift loops seamlessly
    d = f'M-400 {y}' + f'q100 {-amp} 200 0t200 0' * ((w + 800) // 400)
    return f'<path class="{cls}" d="{d}" fill="none" stroke="{C}" stroke-width="1.5" opacity="{opacity}"/>'
FLOW = ('.a{animation:f 18s linear infinite}.b{animation:f 27s linear infinite}'
        '@keyframes f{to{transform:translateX(400px)}}')

def panel(w, h, animated, rx=20):
    stop = (f'<animate attributeName="stop-color" values="{V};#4B1FA8;{V}" dur="14s" repeatCount="indefinite"/>'
            if animated else '')
    return (f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{D}"/>'
            f'<stop offset="1" stop-color="{V}">{stop}</stop></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#g)"/>')

def nodes(pts, links, animated):
    out = ''.join(f'<path d="M{pts[a][0]} {pts[a][1]}L{pts[b][0]} {pts[b][1]}" stroke="{C}" opacity=".25"/>' for a, b in links)
    for i, (x, y) in enumerate(pts):
        anim = f'<animate attributeName="opacity" values=".35;.85;.35" dur="6s" begin="{i*.7}s" repeatCount="indefinite"/>' if animated else ''
        out += f'<circle cx="{x}" cy="{y}" r="4" fill="{C}" opacity=".5">{anim}</circle>'
    return out

PTS = [(40,60),(120,120),(60,230),(960,70),(880,140),(950,250)]
LINKS = [(0,1),(1,2),(3,4),(4,5)]
LINES = ['Building the future of connectivity.', 'Internet access, made manageable.', 'Network infrastructure, done properly.']
for animated in (True, False):
    body = panel(1000, 440, animated) + nodes(PTS, LINKS, animated)
    body += wave(385, 36, 1000, .3, 'a') + wave(400, 28, 1000, .18, 'b')
    body += f'<g class="l">{logo("tapsurf-primary", 260, 55, 480)}</g>'
    css = ''
    if animated:
        for i, s in enumerate(LINES):
            body += f'<g class="h h{i}" opacity="{1 if i == 0 else 0}">{text(s, 500, 335, 30, font="700-normal")}</g>'
        css = (FLOW + '.l{animation:r 1.6s ease-out both}@keyframes r{from{opacity:0}}'
               '.h{animation:t 15s infinite both}.h1{animation-delay:5s}.h2{animation-delay:10s}'
               '@keyframes t{0%{opacity:0;clip-path:inset(0 100% 0 0)}10%{opacity:1;clip-path:inset(0 0 0 0)}'
               '29%{opacity:1;clip-path:inset(0 0 0 0)}33%,100%{opacity:0}}'
               '@media(prefers-reduced-motion:reduce){.h0{opacity:1}.h1,.h2{opacity:0}}')
    else:
        body += text(LINES[0], 500, 335, 30, font='700-normal')
    save(f'banners/hero-{"animated" if animated else "static"}.svg', 1000, 440,
         'TapSurf. Connectivity made simple. Building the future of connectivity.', body, css)

save('animations/connectivity-wave.svg', 1000, 80, 'Decorative connectivity wave',
     panel(1000, 80, True, 12) + wave(40, 32, 1000, .6, 'a') + wave(40, -22, 1000, .3, 'b'), FLOW)
pts = [(60,50),(230,25),(380,70),(520,35),(690,65),(820,28),(940,55)]
dots = ''.join(f'<circle r="3" fill="{C}"><animateMotion dur="9s" begin="{i*3}s" repeatCount="indefinite" path="M60 50L230 25L380 70L520 35L690 65L820 28L940 55"/></circle>' for i in range(3))
save('animations/network-flow.svg', 1000, 96, 'Decorative network of connected nodes',
     panel(1000, 96, True, 12) + nodes(pts, [(i, i+1) for i in range(6)], True) + dots)

PRODUCTS = [('Connect','Customer internet access'), ('Manager','Networks, sales and customers'),
            ('Admin','Platform operations'), ('API','Payments and integrations'),
            ('Services','Installation and support'), ('Equipment','Network hardware supply')]
body = ''
for i, (n, d) in enumerate(PRODUCTS):
    x, y = (i % 2) * 408, (i // 2) * 158
    body += (f'<rect x="{x+1}" y="{y+1}" width="390" height="140" rx="14" fill="{C}" stroke="{V}" stroke-width="2"/>'
             + text('TapSurf ' + n, x+28, y+62, 30, V, '700-italic', 'start')
             + text(d, x+28, y+103, 20, D, anchor='start'))
save('graphics/product-ecosystem.svg', 800, 458, 'Planned TapSurf products: Connect, Manager, Admin, API, Services and Equipment', body)
save('graphics/footer.svg', 1000, 230, 'TapSurf. Engineering better connectivity.',
     panel(1000, 230, False) + logo('tapsurf-primary', 350, 30, 300) + text('Engineering better connectivity.', 500, 200, 22))
