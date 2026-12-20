"""Gera os robôs do Codeboxd (uma pose por página) e o ícone do logo em SVG.

Estilo: cartoon com braços de borracha, olhos com brilho e antena (renovar-robos-logo-readme).
Uso: python tools/gerar_robos_svg.py <pasta>; copie robo-*.svg para assets/robos/ e
codeboxd-logo.svg para assets/.
"""
import math, sys
from pathlib import Path
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BODY, BODY2, SCREEN = '#2d2b35', '#3a3844', '#121116'
YEL, YEL2, OLV, CRM, LINE, BLUSH = '#f5c810', '#d9a90a', '#aaa06a', '#f4ecd4', '#1a1511', '#ff8a6b'
W = 3.5

def stroke_path(d, w, color):
    return (f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="{w + 2*W}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def noodle(a, b, bend):
    mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
    dx, dy = b[0]-a[0], b[1]-a[1]; n = math.hypot(dx, dy) or 1
    cx, cy = mx - dy/n*bend, my + dx/n*bend
    return f'M{a[0]:.1f} {a[1]:.1f}Q{cx:.1f} {cy:.1f} {b[0]:.1f} {b[1]:.1f}'

def mitten(h, flip=1):
    x, y = h
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10.5" fill="{OLV}" stroke="{LINE}" stroke-width="{W}"/>'
            f'<circle cx="{x + 8*flip:.1f}" cy="{y - 6:.1f}" r="4.6" fill="{OLV}" stroke="{LINE}" stroke-width="3"/>')

def arm(sh, hand, bend, flip):
    return stroke_path(noodle(sh, hand, bend), 11, BODY) + mitten(hand, flip)

# ---------- olhos ----------
def eye_set(kind):
    L, R = (97, 84), (143, 84)
    hl = lambda c: (f'<circle cx="{c[0]+4.5}" cy="{c[1]-5.5}" r="4.2" fill="#fff"/>'
                    f'<circle cx="{c[0]-3.5}" cy="{c[1]+5}" r="2" fill="#fff" opacity=".85"/>')
    if kind == 'feliz':
        return ''.join(f'<path d="M{c[0]-11} {c[1]+5}q11 -16 22 0" stroke="{YEL}" stroke-width="6" fill="none" stroke-linecap="round"/>' for c in (L, R))
    if kind == 'piscando':
        return (f'<ellipse cx="{L[0]}" cy="{L[1]}" rx="12" ry="14" fill="{YEL}"/>{hl(L)}'
                f'<path d="M{R[0]-11} {R[1]+3}q11 -12 22 0" stroke="{YEL}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if kind == 'coracao':
        h = lambda c: (f'<path transform="translate({c[0]-13} {c[1]-12})" d="M13 24C3 17 0 12 0 7.5a6.5 6.5 0 0 1 13-2 6.5 6.5 0 0 1 13 2C26 12 23 17 13 24z" fill="{YEL}"/>'
                       f'<circle cx="{c[0]-5}" cy="{c[1]-6}" r="2.6" fill="#fff"/>')
        return h(L) + h(R)
    if kind == 'meh':
        return ''.join(f'<path d="M{c[0]-10} {c[1]+2}h20" stroke="{YEL}" stroke-width="6" stroke-linecap="round"/>' for c in (L, R))
    if kind == 'tonto':
        sp = lambda c: f'<path d="M{c[0]} {c[1]}m-2 0a2 2 0 1 1 4 0a5 5 0 1 1 -9 0a8 8 0 1 1 16 0" stroke="{YEL}" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
        return sp(L) + sp(R)
    if kind == 'surpreso':
        return ''.join(f'<circle cx="{c[0]}" cy="{c[1]}" r="13" fill="{YEL}"/>{hl(c)}' for c in (L, R))
    return ''.join(f'<ellipse cx="{c[0]}" cy="{c[1]}" rx="12" ry="14" fill="{YEL}"/>{hl(c)}' for c in (L, R))

def mouth(kind):
    if kind == 'o':
        return f'<ellipse cx="120" cy="108" rx="5" ry="6" fill="{YEL}"/>'
    if kind == 'meh':
        return f'<path d="M113 108q7 -3 14 0" stroke="{YEL}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    if kind == 'grande':
        return f'<path d="M108 103q12 14 24 0z" fill="{YEL}" stroke="{YEL}" stroke-width="3" stroke-linejoin="round"/>'
    return f'<path d="M111 104q9 9 18 0" stroke="{YEL}" stroke-width="4.2" fill="none" stroke-linecap="round"/>'

def head(tilt, eyes, mouth_kind, look):
    reel_holes = ''.join(f'<circle cx="{44 + 8.5*math.cos(math.radians(a)):.1f}" cy="{88 + 8.5*math.sin(math.radians(a)):.1f}" r="3.2" fill="{BODY}"/>' for a in range(-90, 270, 72))
    return (f'<g transform="rotate({tilt} 120 120)">'
        # antena
        + stroke_path('M120 34q-8 -14 4 -28', 5, BODY2)
        + f'<circle cx="125" cy="2" r="8" fill="{YEL}" stroke="{LINE}" stroke-width="{W}"/><circle cx="122.5" cy="-0.5" r="2.6" fill="#fff"/>'
        # orelha de rolo de filme
        + f'<rect x="45" y="78" width="14" height="20" rx="5" fill="{BODY}" stroke="{LINE}" stroke-width="{W}"/>'
        + f'<circle cx="44" cy="88" r="17" fill="{YEL}" stroke="{LINE}" stroke-width="{W}"/>{reel_holes}<circle cx="44" cy="88" r="2.6" fill="{BODY}"/>'
        # cabeça
        + f'<rect x="50" y="30" width="146" height="110" rx="50" fill="{BODY}" stroke="{LINE}" stroke-width="{W}"/>'
        + f'<path d="M74 50q22 -14 52 -11" stroke="#fff" stroke-opacity=".22" stroke-width="6" fill="none" stroke-linecap="round"/>'
        + f'<rect x="64" y="46" width="118" height="80" rx="34" fill="{SCREEN}" stroke="{YEL}" stroke-width="5"/>'
        + f'<g transform="translate({look[0]} {look[1]})">'
        + f'<ellipse cx="80" cy="104" rx="8" ry="4.5" fill="{BLUSH}" opacity=".5"/><ellipse cx="160" cy="104" rx="8" ry="4.5" fill="{BLUSH}" opacity=".5"/>'
        + eye_set(eyes) + mouth(mouth_kind) + '</g></g>')

def body():
    d = 'M98 140C92 142 84 168 86 186C88 206 152 206 154 186C156 168 148 142 142 140Z'
    return (f'<path d="{d}" fill="{BODY}" stroke="{LINE}" stroke-width="{W}" stroke-linejoin="round"/>'
            f'<path d="M92 170C92 154 100 146 108 145" stroke="{BODY2}" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'<path d="M99 143q21 11 42 0" stroke="{YEL}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<circle cx="120" cy="174" r="11.5" fill="{YEL}" stroke="{LINE}" stroke-width="3"/>'
            f'<path d="M116.5 168.5v11l9 -5.5z" fill="{LINE}" stroke="{LINE}" stroke-width="1.6" stroke-linejoin="round"/>')

def legs(pose='de-pe'):
    s = stroke_path('M108 198q-2 14 -8 24', 10, OLV) + stroke_path('M132 198q2 14 8 24', 10, OLV)
    for cx in (96, 144):
        s += (f'<path d="M{cx-18} 229a18 11 0 0 1 36 0v1a4 4 0 0 1-4 4h-28a4 4 0 0 1-4-4z" fill="{BODY}" stroke="{LINE}" stroke-width="{W}"/>'
              f'<path d="M{cx-17} 231h34" stroke="{YEL}" stroke-width="4.5" stroke-linecap="round"/>'
              f'<path d="M{cx-9} 223q5 -4 11 -3" stroke="#fff" stroke-opacity=".2" stroke-width="3" fill="none" stroke-linecap="round"/>')
    return s

# ---------- objetos ----------
def o(x):  # contorno padrão
    return f'stroke="{LINE}" stroke-width="{x}"'
def lupa(x, y):
    return ('<g transform="translate(%s %s) scale(1.18) translate(%s %s)">' % (x, y, -x, -y) +stroke_path(f'M{x} {y}L{x+12} {y-16}', 6, '#6e6740')
            + f'<circle cx="{x+22}" cy="{y-29}" r="16" fill="#cfe7ff" fill-opacity=".35" {o(W)}/>'
            + f'<circle cx="{x+22}" cy="{y-29}" r="16" fill="none" stroke="{YEL}" stroke-width="4"/>'
            + f'<circle cx="{x+22}" cy="{y-29}" r="19.5" fill="none" {o(2.5)}/>'
            + f'<path d="M{x+13} {y-35}q5 -6 12 -5" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/></g>')
def chave(x, y):
    return (f'<g transform="rotate(-20 {x} {y})"><circle cx="{x}" cy="{y-20}" r="8.5" fill="{YEL}" {o(3)}/><circle cx="{x}" cy="{y-20}" r="3" fill="{LINE}"/>'
            f'<rect x="{x-3}" y="{y-12}" width="6" height="22" rx="2" fill="{YEL}" {o(3)}/><rect x="{x+2}" y="{y+2}" width="7" height="5" rx="1.5" fill="{YEL}" {o(2.5)}/></g>')
def ingresso(x, y):
    return (f'<g transform="translate({x-31} {y-22}) rotate(-6 31 20)"><path d="M0 0h62v15a5 5 0 0 0 0 10v15H0V25a5 5 0 0 0 0-10z" fill="{YEL}" {o(W)} stroke-linejoin="round"/>'
            f'<path d="M45 4v32" stroke="{LINE}" stroke-width="2" stroke-dasharray="3 4"/>'
            f'<path d="M24 12l2.4 5 5.4.6-4 3.7 1.1 5.3-4.9-2.7-4.9 2.7 1.1-5.3-4-3.7 5.4-.6z" fill="{LINE}"/></g>')
def pipoca(x, y):
    s = f'<g transform="translate({x-19} {y-34})"><path d="M0 16h38l-6 42H6z" fill="#fff8e6" {o(W)} stroke-linejoin="round"/>'
    s += f'<path d="M10 16l2.5 42M19 16v42M28 16l-2.5 42" stroke="#e4473a" stroke-width="5"/><path d="M0 16h38l-6 42H6z" fill="none" {o(W)} stroke-linejoin="round"/>'
    for cx, cy, r in [(5, 12, 7), (14, 5, 7.5), (25, 6, 7), (33, 12, 6.5), (19, 13, 6.5)]:
        s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff4cf" {o(2.6)}/>'
    return s + '</g>'
def carta(x, y):
    return (f'<g transform="translate({x-27} {y-40}) rotate(-12 27 18)"><rect width="54" height="37" rx="6" fill="{CRM}" {o(W)}/>'
            f'<path d="M4 6l23 17 23-17" fill="none" {o(W)} stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path transform="translate(20 19)" d="M7 13C2 9.5 0 7 0 4.5a3.5 3.5 0 0 1 7-1 3.5 3.5 0 0 1 7 1C14 7 12 9.5 7 13z" fill="#e4473a" {o(2)}/></g>')
def prancheta(x, y):
    s = (f'<g transform="translate({x-24} {y-46}) rotate(-5 23 30)"><rect width="46" height="58" rx="7" fill="#8a6a3c" {o(W)}/>'
         f'<rect x="6" y="9" width="34" height="44" rx="3" fill="{CRM}"/><rect x="14" y="-5" width="18" height="11" rx="4" fill="#c9c3b0" {o(2.6)}/>')
    for i, yy in enumerate((21, 33, 45)):
        s += f'<path d="M11 {yy}l3.5 3.5 6-7" stroke="{"#3c9a5f" if i < 2 else "#c9c3b0"}" stroke-width="3.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        s += f'<path d="M25 {yy}h10" stroke="#9b947c" stroke-width="3" stroke-linecap="round"/>'
    return s + '</g>'
def lapis(x, y):
    return (f'<g transform="translate({x} {y}) rotate(-35)"><rect x="-4.5" y="-32" width="9" height="30" rx="1.5" fill="{YEL}" {o(2.6)}/>'
            f'<rect x="-4.5" y="-38" width="9" height="7" rx="2" fill="#f19aa6" {o(2.6)}/><path d="M-4.5 -2l4.5 10 4.5-10z" fill="#f1d9b0" {o(2.6)} stroke-linejoin="round"/></g>')
def camera(x, y):
    return (f'<g transform="translate({x-30} {y-26})"><rect y="5" width="60" height="40" rx="9" fill="#e9e2cc" {o(W)}/>'
            f'<rect x="8" y="-2" width="16" height="10" rx="3" fill="#e9e2cc" {o(2.6)}/><rect y="15" width="60" height="9" fill="#8a6a3c" opacity=".55"/>'
            f'<circle cx="32" cy="25" r="13" fill="{BODY}" {o(W)}/><circle cx="32" cy="25" r="7" fill="#5b7fa8"/><circle cx="29" cy="22" r="2.4" fill="#fff"/>'
            f'<circle cx="51" cy="12" r="3.2" fill="{YEL}" {o(2)}/></g>')
def coracao(x, y, s=1.0):
    return (f'<path transform="translate({x-18*s} {y-17*s}) scale({s})" d="M18 32C4 22 0 15 0 9a9 9 0 0 1 18-3 9 9 0 0 1 18 3c0 6-4 13-18 23z" '
            f'fill="#e4473a" {o(W/s)} stroke-linejoin="round"/>'
            f'<circle cx="{x-9*s}" cy="{y-8*s}" r="{3*s}" fill="#fff" opacity=".75"/>')
def claquete(x, y):
    return (f'<g transform="translate({x-27} {y-30}) rotate(-6 27 25)"><rect y="13" width="54" height="36" rx="4" fill="{BODY}" {o(W)}/>'
            f'<g transform="rotate(-20 0 13)"><rect width="54" height="12" rx="3" fill="#f4ecd4" {o(W)}/>'
            f'<path d="M12 0l-6 12M26 0l-6 12M40 0l-6 12M54 0l-6 12" stroke="{LINE}" stroke-width="5"/></g>'
            f'<path d="M9 28h36M9 38h22" stroke="#6e6a7c" stroke-width="3.4" stroke-linecap="round"/></g>')
def brilho(x, y, s=1.0, c=YEL):
    return f'<path transform="translate({x} {y}) scale({s})" d="M0-10C1.5-3 3-1.5 10 0C3 1.5 1.5 3 0 10C-1.5 3-3 1.5-10 0C-3-1.5-1.5-3 0-10z" fill="{c}"/>'
def tracos(x, y):
    return ''.join(f'<path d="M{x+dx} {y+dy}q{4} {-4} {8} {-2}" stroke="{YEL}" stroke-width="3.2" fill="none" stroke-linecap="round" opacity=".9"/>'
                   for dx, dy in ((-24, -6), (-26, 6), (-20, 16)))
def balao(x, y, txt):
    return (f'<g transform="translate({x} {y})"><circle cx="22" cy="20" r="21" fill="{CRM}" {o(W)}/>'
            f'<circle cx="-2" cy="44" r="5" fill="{CRM}" {o(2.6)}/><circle cx="-10" cy="54" r="3" fill="{CRM}" {o(2.4)}/>'
            f'<text x="22" y="29" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="24" text-anchor="middle" fill="{LINE}">{txt}</text></g>')
def pontinhos(x, y):
    return (f'<g transform="translate({x} {y})"><circle cx="22" cy="20" r="21" fill="{CRM}" {o(W)}/>'
            f'<circle cx="-2" cy="44" r="5" fill="{CRM}" {o(2.6)}/><circle cx="-10" cy="54" r="3" fill="{CRM}" {o(2.4)}/>'
            + ''.join(f'<circle cx="{12+i*10}" cy="21" r="3.6" fill="{LINE}"/>' for i in range(3)) + '</g>')
def filme_chao():
    s = f'<g transform="translate(148 222) rotate(-14)"><rect width="62" height="20" rx="3" fill="#4f4936" {o(W)}/>'
    for i in range(3):
        s += f'<rect x="{6+i*19}" y="5" width="14" height="10" rx="2" fill="{CRM}" opacity=".9"/>'
    for i in range(6):
        s += f'<rect x="{4+i*10}" y="1.2" width="4" height="2.4" fill="{LINE}"/><rect x="{4+i*10}" y="16.4" width="4" height="2.4" fill="{LINE}"/>'
    s += '</g>'
    s += f'<g transform="translate(214 204)"><circle r="17" fill="{BODY}" {o(W)}/><circle r="12.5" fill="none" stroke="{YEL}" stroke-width="3.5"/>'
    s += ''.join(f'<circle cx="{6.5*math.cos(math.radians(a)):.1f}" cy="{6.5*math.sin(math.radians(a)):.1f}" r="2.6" fill="{YEL}"/>' for a in range(0, 360, 72))
    return s + '</g>'

SH_L, SH_R = (97, 152), (143, 152)
def robo(nome, *, tilt=0, eyes='normal', mouth_kind='sorriso', look=(0, 0), L=((76, 182), 12), R=((164, 182), -12),
         front=(), props_back='', props='', extra_back='', extra=''):
    arm_l = arm(SH_L, L[0], L[1], -1); arm_r = arm(SH_R, R[0], R[1], 1)
    back = ('' if 'L' in front else arm_l) + ('' if 'R' in front else arm_r)
    fr = (arm_l if 'L' in front else '') + (arm_r if 'R' in front else '')
    sombra = f'<ellipse cx="120" cy="236" rx="62" ry="7" fill="{YEL}" opacity=".13"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -16 250 262" role="img">'
           f'{sombra}{extra_back}{legs()}{props_back}{back}{body()}{head(tilt, eyes, mouth_kind, look)}{props}{fr}{extra}</svg>')
    (OUT / f'robo-{nome}.svg').write_text(svg, encoding='utf-8')

robo('busca', tilt=-6, eyes='surpreso', mouth_kind='o', look=(8, -2), L=((80, 186), 14), R=((180, 132), -22), front='R', props=lupa(180, 132))
robo('boas-vindas', tilt=6, eyes='feliz', mouth_kind='grande', L=((44, 120), -20), R=((168, 188), -10), front='L', props=chave(172, 188), extra=tracos(40, 112))
robo('cadastro', tilt=-4, eyes='feliz', L=((90, 184), 14), R=((152, 184), -14), front='LR', props=ingresso(121, 184), extra=brilho(196, 120, .9) + brilho(44, 150, .6))
robo('feed', tilt=5, eyes='piscando', mouth_kind='grande', L=((74, 184), 12), R=((174, 184), -8), props=pipoca(176, 184))
robo('mensagens', tilt=-5, eyes='feliz', look=(5, -3), L=((80, 186), 14), R=((182, 124), -22), front='R', props=carta(184, 124), extra=brilho(212, 70, .7))
robo('listas', tilt=4, eyes='normal', look=(-6, 4), L=((70, 178), 16), R=((150, 170), -16), front='LR', props=prancheta(88, 186) + lapis(146, 170))
robo('perfil', tilt=-3, eyes='piscando', mouth_kind='grande', L=((96, 188), 12), R=((144, 188), -12), front='LR', props=camera(120, 186), extra=brilho(160, 150, .8) + brilho(178, 138, .5))
robo('curtir', tilt=8, eyes='coracao', mouth_kind='grande', L=((80, 186), 14), R=((182, 124), -22), front='R', props=coracao(186, 116), extra=coracao(214, 76, .45) + coracao(36, 134, .38))
robo('vazio', tilt=10, eyes='meh', mouth_kind='meh', L=((58, 160), -18), R=((182, 160), 18), extra=pontinhos(186, 0))
robo('erro-404', tilt=12, eyes='tonto', mouth_kind='o', look=(-4, 0), L=((80, 186), 14), R=((196, 62), 34), front='R', extra_back=filme_chao(), extra=balao(184, -2, '?'))
robo('admin', tilt=-4, eyes='normal', L=((80, 186), 14), R=((178, 180), -10), props=claquete(182, 178))

# ---------- logo ----------
INK_L, LINE_L = '#1b1a1f', '#060608'
def face(o, e1, e2, u, v): return (o[0] + u*e1[0] + v*e2[0], o[1] + u*e1[1] + v*e2[1])
def pts(ps): return ' '.join(f'{x:.2f},{y:.2f}' for x, y in ps)
T, Lf, Rf = ((24, 3), (43, 14), (24, 25), (5, 14)), ((5, 14), (24, 25), (24, 47), (5, 36)), ((24, 25), (43, 14), (43, 36), (24, 47))
oL, e1L, e2L = (5, 14), (19, 11), (0, 22)
oR, e1R, e2R = (24, 25), (19, -11), (0, 22)
lt = lambda u, v: face(oL, e1L, e2L, u, v); rt = lambda u, v: face(oR, e1R, e2R, u, v)
chev = (f'<polyline points="{pts([lt(.36,.28), lt(.14,.50), lt(.36,.72)])}" fill="none" stroke="{INK_L}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<polyline points="{pts([lt(.64,.28), lt(.86,.50), lt(.64,.72)])}" fill="none" stroke="{INK_L}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
play = f'<polygon points="{pts([rt(.34,.28), rt(.34,.76), rt(.74,.52)])}" fill="{YEL}" stroke="{YEL}" stroke-width="1.2" stroke-linejoin="round"/>'
tampa = f'<polyline points="{pts([(14.5, 8.5), (33.5, 19.5)])}" stroke="{INK_L}" stroke-opacity=".35" stroke-width="1.6" stroke-linecap="round"/>'
icone = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 50" width="48" height="50">'
         f'<polygon points="{pts(T)}" fill="{YEL}"/><polygon points="{pts(Lf)}" fill="#c99d0b"/><polygon points="{pts(Rf)}" fill="{INK_L}"/>'
         f'{tampa}{chev}{play}'
         f'<polygon points="{pts(Rf)}" fill="none" stroke="{YEL}" stroke-width="1.6" stroke-linejoin="round"/>'
         f'<polygon points="5,14 24,3 43,14 43,36 24,47 5,36" fill="none" stroke="{YEL}" stroke-width="1.6" stroke-linejoin="round"/>'
         f'<polyline points="5,14 24,25 43,14" fill="none" stroke="{LINE_L}" stroke-opacity=".5" stroke-width="1"/></svg>')
(OUT / 'codeboxd-logo.svg').write_text(icone, encoding='utf-8')


nomes = ['busca', 'boas-vindas', 'cadastro', 'feed', 'mensagens', 'listas', 'perfil', 'curtir', 'vazio', 'erro-404', 'admin']
cards = ''.join(f'<figure><img src="robo-{n}.svg"><figcaption>{n}</figcaption></figure>' for n in nomes)
(OUT / 'previa.html').write_text(f'''<!doctype html><meta charset="utf-8"><style>
body{{background:#0b0b0d;color:#ddd;font-family:Arial;margin:24px}} .g{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
figure{{margin:0;background:#121216;border-radius:14px;padding:10px;text-align:center}} img{{width:100%;height:240px}}</style>
<div class="g">{cards}</div>''', encoding='utf-8')
print({p.name: round(p.stat().st_size/1024, 1) for p in OUT.glob('*.svg')})
