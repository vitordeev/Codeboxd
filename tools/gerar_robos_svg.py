"""Gera a família de robôs do Codeboxd em SVG (poses por página) e o ícone do logo.

Uso: python tools/gerar_robos_svg.py <pasta>. Depois copie robo-*.svg para assets/robos/
e codeboxd-logo.svg para assets/ (change renovar-robos-logo-readme).
"""
import math, sys
from pathlib import Path
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
INK, YEL, OLV, OLVD, CRM, LINE, BACK = '#1b1a1f', '#f5c810', '#8a8152', '#5e5836', '#efe6c8', '#060608', '#2a2618'
W = 3  # contorno

def ln(p, q, w, c):  # segmento com contorno
    return (f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{LINE}" stroke-width="{w+2*W}" stroke-linecap="round"/>'
            f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
def circ(c, r, fill, sw=W, stroke=LINE):
    return f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def fk(sh, a1, a2, l1=30, l2=27):
    r1 = math.radians(a1); el = (sh[0] - l1*math.sin(r1), sh[1] + l1*math.cos(r1))
    r2 = math.radians(a1 + a2); ha = (el[0] - l2*math.sin(r2), el[1] + l2*math.cos(r2))
    return el, ha
def arm(sh, a1, a2):
    el, ha = fk(sh, a1, a2)
    return ln(sh, el, 17, INK) + ln(el, ha, 13, OLV) + circ(ha, 9.5, OLV) + circ(sh, 10, YEL), ha

# ---------- objetos (desenhados na posição absoluta da mão) ----------
def lupa(h):
    x, y = h; return (ln((x, y), (x+14, y-18), 6, OLVD) +
        f'<circle cx="{x+24}" cy="{y-31}" r="17" fill="{CRM}" fill-opacity=".35" stroke="{LINE}" stroke-width="9"/>'
        f'<circle cx="{x+24}" cy="{y-31}" r="17" fill="none" stroke="{OLVD}" stroke-width="5"/>'
        f'<path d="M{x+15} {y-38} q6 -7 15 -5" stroke="{CRM}" stroke-width="3" fill="none" stroke-linecap="round"/>')
def chave(h):
    x, y = h; return (f'<g stroke="{LINE}" stroke-width="{W}" fill="{YEL}"><circle cx="{x+4}" cy="{y-22}" r="9"/>'
        f'<rect x="{x+1}" y="{y-14}" width="6" height="22" rx="2"/><rect x="{x+6}" y="{y-2}" width="8" height="5" rx="1"/></g>'
        f'<circle cx="{x+4}" cy="{y-22}" r="3.5" fill="{INK}"/>')
def ingresso(h):
    x, y = h; return (f'<g transform="translate({x-30} {y-26}) rotate(-8)"><path d="M0 0h60v18a6 6 0 0 0 0 12v18H0V30a6 6 0 0 0 0-12z" fill="{YEL}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<path d="M42 4v40" stroke="{INK}" stroke-width="2" stroke-dasharray="4 4"/><path d="M10 16h24M10 24h18M10 32h22" stroke="{INK}" stroke-width="3" stroke-linecap="round"/></g>')
def pipoca(h):
    x, y = h; s = (f'<g transform="translate({x-20} {y-30})">'
        f'<path d="M0 14h40l-6 44H6z" fill="{CRM}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<path d="M10 14l2 44M20 14v44M30 14l-2 44" stroke="{YEL}" stroke-width="5"/>'
        f'<path d="M0 14h40l-6 44H6z" fill="none" stroke="{LINE}" stroke-width="{W}"/>')
    for cx, cy in [(6, 10), (15, 4), (25, 6), (34, 10), (20, 12), (11, 14), (29, 14)]:
        s += f'<circle cx="{cx}" cy="{cy}" r="7" fill="{CRM}" stroke="{LINE}" stroke-width="2.5"/>'
    return s + '</g>'
def carta(h):
    x, y = h; return (f'<g transform="translate({x-26} {y-40}) rotate(-10)"><rect width="52" height="36" rx="4" fill="{CRM}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<path d="M3 4l23 18 23-18" fill="none" stroke="{LINE}" stroke-width="{W}" stroke-linejoin="round"/><circle cx="26" cy="22" r="6" fill="{YEL}" stroke="{LINE}" stroke-width="2.5"/></g>')
def prancheta(h):
    x, y = h; s = (f'<g transform="translate({x-22} {y-44}) rotate(6)"><rect width="46" height="58" rx="5" fill="{OLVD}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<rect x="6" y="9" width="34" height="44" rx="2" fill="{CRM}"/><rect x="14" y="-4" width="18" height="10" rx="3" fill="{YEL}" stroke="{LINE}" stroke-width="2.5"/>')
    for i, yy in enumerate((20, 32, 44)):
        s += f'<path d="M11 {yy}l3 3 6-6" stroke="{YEL if i < 2 else OLV}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        s += f'<path d="M24 {yy}h11" stroke="{OLV}" stroke-width="3" stroke-linecap="round"/>'
    return s + '</g>'
def lapis(h):
    x, y = h; return (f'<g transform="translate({x} {y}) rotate(-35)"><rect x="-4" y="-30" width="8" height="30" fill="{YEL}" stroke="{LINE}" stroke-width="2.5"/>'
        f'<path d="M-4 0l4 9 4-9z" fill="{CRM}" stroke="{LINE}" stroke-width="2.5" stroke-linejoin="round"/></g>')
def camera(h):
    x, y = h; return (f'<g transform="translate({x-28} {y-34})"><rect width="56" height="38" rx="7" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<rect x="8" y="-7" width="14" height="9" rx="2" fill="{INK}" stroke="{LINE}" stroke-width="2.5"/>'
        f'<circle cx="30" cy="19" r="12" fill="{OLVD}" stroke="{YEL}" stroke-width="4"/><circle cx="30" cy="19" r="4" fill="{CRM}"/><circle cx="48" cy="8" r="3" fill="{CRM}"/></g>')
def coracao(h):
    x, y = h; return (f'<path transform="translate({x-18} {y-46})" d="M18 32C4 22 0 15 0 9a9 9 0 0 1 18-3 9 9 0 0 1 18 3c0 6-4 13-18 23z" '
        f'fill="{YEL}" stroke="{LINE}" stroke-width="{W}" stroke-linejoin="round"/>')
def balao(x, y, txt):
    return (f'<g transform="translate({x} {y})"><path d="M0 0h40a10 10 0 0 1 10 10v16a10 10 0 0 1-10 10H18l-10 9 2-9H0a10 10 0 0 1-10-10V10A10 10 0 0 1 0 0z" '
            f'fill="{CRM}" stroke="{LINE}" stroke-width="{W}" stroke-linejoin="round"/>'
            f'<text x="15" y="27" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="22" text-anchor="middle" fill="{INK}">{txt}</text></g>')
def filme_chao():
    s = f'<g transform="translate(146 208) rotate(-12)"><rect width="96" height="26" rx="3" fill="{OLVD}" stroke="{LINE}" stroke-width="{W}"/>'
    for i in range(3):
        s += f'<rect x="{8+i*29}" y="6" width="22" height="14" rx="2" fill="{CRM}" opacity=".85"/>'
    for i in range(8):
        s += f'<rect x="{5+i*11.5}" y="1.5" width="5" height="3" fill="{LINE}"/><rect x="{5+i*11.5}" y="21.5" width="5" height="3" fill="{LINE}"/>'
    s += '</g>'
    s += f'<g transform="translate(212 200)"><circle r="15" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/><circle r="11" fill="none" stroke="{YEL}" stroke-width="3"/>'
    s += ''.join(f'<circle cx="{6*math.cos(math.radians(a)):.1f}" cy="{6*math.sin(math.radians(a)):.1f}" r="2.4" fill="{YEL}"/>' for a in range(0, 360, 72))
    return s + '</g>'
def claquete(h):
    x, y = h; return (f'<g transform="translate({x-26} {y-30}) rotate(-6)"><rect y="12" width="52" height="34" rx="3" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<g transform="rotate(-18 0 12)"><rect width="52" height="12" rx="2" fill="{YEL}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<path d="M10 0l-6 12M24 0l-6 12M38 0l-6 12M52 0l-6 12" stroke="{INK}" stroke-width="4"/></g>'
        f'<path d="M8 26h36M8 36h24" stroke="{OLV}" stroke-width="3" stroke-linecap="round"/></g>')

# ---------- olhos ----------
def olhos(tipo):
    L, R = (99, 70), (147, 74)
    if tipo == 'feliz':
        return ''.join(f'<path d="M{c[0]-10} {c[1]+4}q10 -14 20 0" stroke="{YEL}" stroke-width="5.5" fill="none" stroke-linecap="round"/>' for c in (L, R))
    if tipo == 'surpreso':
        return ''.join(circ(c, 11, YEL, 0) + circ(c, 4, INK, 0) for c in (L, R))
    if tipo == 'neutro':
        return ''.join(f'<path d="M{c[0]-10} {c[1]}h20" stroke="{YEL}" stroke-width="5.5" stroke-linecap="round"/>' for c in (L, R))
    if tipo == 'piscando':
        return circ(L, 9, YEL, 0) + f'<path d="M{R[0]-10} {R[1]+2}q10 -10 20 0" stroke="{YEL}" stroke-width="5.5" fill="none" stroke-linecap="round"/>'
    return ''.join(circ(c, 9, YEL, 0) for c in (L, R))

def cabeca(tilt, eyes, olhar=(0, 0)):
    reel = ''.join(f'<circle cx="{34+9*math.cos(math.radians(a)):.1f}" cy="{62+9*math.sin(math.radians(a)):.1f}" r="3.6" fill="{INK}"/>' for a in range(-90, 270, 72))
    return (f'<g transform="rotate({tilt} 120 112)">'
        f'<rect x="38" y="52" width="16" height="22" rx="4" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<circle cx="34" cy="62" r="19" fill="{YEL}" stroke="{LINE}" stroke-width="{W}"/>{reel}<circle cx="34" cy="62" r="2.6" fill="{INK}"/>'
        f'<rect x="44" y="18" width="160" height="100" rx="42" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
        f'<rect x="60" y="32" width="128" height="72" rx="28" fill="#0c0c0f" stroke="{YEL}" stroke-width="5"/>'
        f'<path d="M78 40q20 -6 40 -4" stroke="#ffffff" stroke-opacity=".10" stroke-width="5" fill="none" stroke-linecap="round"/>'
        f'<g transform="translate({olhar[0]} {olhar[1]})">{olhos(eyes)}</g></g>')

def corpo():
    return (f'<rect x="86" y="118" width="68" height="70" rx="24" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
            f'<path d="M100 122q20 10 40 0" stroke="{YEL}" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<path d="M88 174h64" stroke="{YEL}" stroke-width="8"/>'
            f'<rect x="86" y="118" width="68" height="70" rx="24" fill="none" stroke="{LINE}" stroke-width="{W}"/>')

def pernas(sentado=False):
    if sentado:
        return (ln((100, 186), (82, 212), 14, OLV) + ln((140, 186), (158, 212), 14, OLV) +
                f'<path d="M58 206h40a8 8 0 0 1 8 8v4a6 6 0 0 1-6 6H58a14 14 0 0 1 0-18z" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
                f'<path d="M48 220h56" stroke="{YEL}" stroke-width="5"/>'
                f'<path d="M182 206h-40a8 8 0 0 0-8 8v4a6 6 0 0 0 6 6h42a14 14 0 0 0 0-18z" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
                f'<path d="M136 220h56" stroke="{YEL}" stroke-width="5"/>')
    s = ln((103, 184), (100, 214), 14, OLV) + ln((137, 184), (140, 214), 14, OLV)
    for x0, d in ((100, -1), (140, 1)):
        s += (f'<path d="M{x0-22} 228a18 16 0 0 1 18-16h8a18 16 0 0 1 18 16v4H{x0-22}z" transform="translate({d*4} 0)" fill="{INK}" stroke="{LINE}" stroke-width="{W}"/>'
              f'<rect x="{x0-24+d*4}" y="229" width="48" height="7" rx="3.5" fill="{YEL}" stroke="{LINE}" stroke-width="2.5"/>')
    return s

def robo(nome, *, tilt=0, eyes='normal', esq=(25, -20), dir=(-25, 20), obj_esq=None, obj_dir=None, extra='', sentado=False, olhar=(0, 0), atras='', frente=()):
    a_e, h_e = arm((88, 132), *esq)
    a_d, h_d = arm((152, 132), *dir)
    sombra = f'<ellipse cx="120" cy="238" rx="78" ry="8" fill="#000" opacity=".35"/>'
    fundo = f'<circle cx="120" cy="128" r="112" fill="{BACK}"/>'
    tras = ('' if 'esq' in frente else a_e) + ('' if 'dir' in frente else a_d)
    na_frente = (a_e if 'esq' in frente else '') + (a_d if 'dir' in frente else '')
    corpo_svg = (atras + pernas(sentado) + corpo() + tras + cabeca(tilt, eyes, olhar) + na_frente +
                 (obj_esq(h_e) if obj_esq else '') + (obj_dir(h_d) if obj_dir else '') + extra)
    if sentado:
        corpo_svg = f'<g transform="translate(0 16)">{corpo_svg}</g>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -10 256 262" role="img">{fundo}{sombra}{corpo_svg}</svg>')
    (OUT / f'robo-{nome}.svg').write_text(svg, encoding='utf-8')
    return svg

CENAS = {
 'busca':      dict(tilt=-6, eyes='surpreso', esq=(35, -120), dir=(-95, -55), obj_dir=lupa, olhar=(8, -2), frente=('dir',)),
 'boas-vindas':dict(tilt=6, eyes='feliz', esq=(115, 55), dir=(-20, -35), obj_dir=chave, frente=('esq',)),
 'cadastro':   dict(tilt=-4, eyes='feliz', esq=(25, -95), dir=(-25, 95), obj_dir=ingresso),
 'feed':       dict(tilt=5, eyes='piscando', esq=(35, -120), dir=(-35, -55), obj_dir=pipoca),
 'mensagens':  dict(tilt=-5, eyes='feliz', esq=(35, -120), dir=(-112, -48), obj_dir=carta, olhar=(6, -3), frente=('dir',)),
 'listas':     dict(tilt=4, eyes='normal', esq=(40, -110), dir=(-30, 85), obj_esq=prancheta, obj_dir=lapis, olhar=(-6, 4)),
 'perfil':     dict(tilt=-3, eyes='piscando', esq=(30, -100), dir=(-30, 100), obj_dir=camera),
 'curtir':     dict(tilt=8, eyes='feliz', esq=(35, -120), dir=(-112, -48), obj_dir=coracao, frente=('dir',)),
 'vazio':      dict(tilt=10, eyes='neutro', esq=(75, -70), dir=(-75, 70), extra=balao(176, 2, '...')),
 'erro-404':   dict(tilt=12, eyes='surpreso', esq=(35, -120), dir=(-120, -45), extra=balao(176, 0, '?') + filme_chao(), olhar=(-6, 0), frente=('dir',)),
 'admin':      dict(tilt=-4, eyes='normal', esq=(35, -120), dir=(-40, -60), obj_dir=claquete),
}
for n, kw in CENAS.items():
    robo(n, **kw)

# ---------- logo ----------
def face(o, e1, e2, u, v): return (o[0] + u*e1[0] + v*e2[0], o[1] + u*e1[1] + v*e2[1])
def pts(ps): return ' '.join(f'{x:.2f},{y:.2f}' for x, y in ps)
T, Lf, Rf = ((24, 3), (43, 14), (24, 25), (5, 14)), ((5, 14), (24, 25), (24, 47), (5, 36)), ((24, 25), (43, 14), (43, 36), (24, 47))
oL, e1L, e2L = (5, 14), (19, 11), (0, 22)
oR, e1R, e2R = (24, 25), (19, -11), (0, 22)
lt = lambda u, v: face(oL, e1L, e2L, u, v); rt = lambda u, v: face(oR, e1R, e2R, u, v)
chev = (f'<polyline points="{pts([lt(.36,.28), lt(.14,.50), lt(.36,.72)])}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<polyline points="{pts([lt(.64,.28), lt(.86,.50), lt(.64,.72)])}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
play = f'<polygon points="{pts([rt(.34,.28), rt(.34,.76), rt(.74,.52)])}" fill="{YEL}" stroke="{YEL}" stroke-width="1.2" stroke-linejoin="round"/>'
tampa = f'<polyline points="{pts([(14.5, 8.5), (33.5, 19.5)])}" stroke="{INK}" stroke-opacity=".35" stroke-width="1.6" stroke-linecap="round"/>'
icone = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 50" width="48" height="50">'
         f'<polygon points="{pts(T)}" fill="{YEL}"/><polygon points="{pts(Lf)}" fill="#c99d0b"/><polygon points="{pts(Rf)}" fill="{INK}"/>'
         f'{tampa}{chev}{play}'
         f'<polygon points="{pts(Rf)}" fill="none" stroke="{YEL}" stroke-width="1.6" stroke-linejoin="round"/>'
         f'<polygon points="5,14 24,3 43,14 43,36 24,47 5,36" fill="none" stroke="{YEL}" stroke-width="1.6" stroke-linejoin="round"/>'
         f'<polyline points="5,14 24,25 43,14" fill="none" stroke="{LINE}" stroke-opacity=".5" stroke-width="1"/></svg>')
(OUT / 'codeboxd-logo.svg').write_text(icone, encoding='utf-8')

# folha de prévia
cards = ''.join(f'<figure><img src="robo-{n}.svg"><figcaption>{n}</figcaption></figure>' for n in CENAS)
(OUT / 'previa.html').write_text(f'''<!doctype html><meta charset="utf-8"><style>
body{{background:#0b0b0d;color:#ddd;font-family:Arial;margin:24px}} .g{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}}
figure{{margin:0;background:#121216;border-radius:14px;padding:10px;text-align:center}} img{{width:100%;height:240px}}
.logo{{display:flex;gap:28px;align-items:center;margin-bottom:22px}} .w{{font:800 44px Arial;letter-spacing:-1px}} .w b{{color:{YEL}}}
.old{{opacity:.8}}</style>
<div class="logo"><img src="codeboxd-logo.svg" style="width:96px;height:100px"><span class="w">code<b>boxd</b></span>
<img src="codeboxd-logo.svg" style="width:32px;height:33px"><img src="codeboxd-logo.svg" style="width:16px;height:17px"><span>novo ícone</span>
<img class="old" src="old-logo.svg" style="width:96px;height:100px"><span>ícone atual</span></div>
<div class="g">{cards}</div>''', encoding='utf-8')
print('ok', sorted(p.name for p in OUT.iterdir()))
print('tamanhos KB', {p.name: round(p.stat().st_size/1024, 1) for p in OUT.glob('*.svg')})
