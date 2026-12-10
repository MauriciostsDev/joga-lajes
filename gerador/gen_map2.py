"""Maquete voxel v2 de Lajes/RN — mais detalhe, sombras, locais espalhados.
Orientacao: oeste no topo (Pico do Cabugi), norte a direita.
Projecao: X = CX + (i-j)*16 ; Y = OY + (i+j)*8 - k*11
"""
import random, json, sys, math, os
SOFT = bool(os.environ.get('JL_SOFT'))
archs, roofs, blobs = [], [], []

W, H = 390, 844
CX, OY = 195, 96
TW2, TH2, HH = 16, 8, 11
N = 40

def P(i, j, k=0.0, cx=CX, oy=OY):
    return (cx + (i - j) * TW2, oy + (i + j) * TH2 - k * HH)

def hex2rgb(h):
    h = h.lstrip('#'); return tuple(int(h[n:n + 2], 16) for n in (0, 2, 4))
def rgb2hex(c):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in c)
def mix(a, b, t):
    A, B = hex2rgb(a), hex2rgb(b)
    return rgb2hex([A[n] * (1 - t) + B[n] * t for n in range(3)])
def shade(c, f):
    return rgb2hex([v * f for v in hex2rgb(c)])

rnd = random.Random(21)
ROAD_I = {3, 9, 16, 17, 24, 31, 38}
ROAD_J = {4, 10, 17, 18, 25, 32, 39}
AVE_I, AVE_J = (16, 17), (17, 18)

ground = [['sand'] * N for _ in range(N)]
for i in range(N):
    for j in range(N):
        if i in ROAD_I or j in ROAD_J:
            ground[i][j] = 'road'
        elif rnd.random() < 0.18:
            ground[i][j] = 'grass'

cubes, decals = [], []
anchors, venue_bounds = {}, {}
occupied = set()
TR = None   # (ci, cj): espelha (transpoe i<->j) a planta em volta desse centro -> frente vira para a esquerda
OFFSET = (0, 0)
MAP_OFFSETS = {
    'estadio': (1, -1),
    'alto': (-8, -15),
    'quadra': (-12, -6),
    'caninde': (14, 15),
    'kantarely': (8, 7),
}
def vb(a0, a1, b0, b1):
    return tr_rng(a0, a1, b0, b1)
def tp(i, j):
    if TR:
        i, j = TR[0] + j - TR[1], TR[1] + i - TR[0]
    return i + OFFSET[0], j + OFFSET[1]

def cube(i, j, k, c, di=1, dj=1, dk=1, venue=None, top=None, lit=False, flat=False, glow=False, win=None, shadow=True, ci=None):
    cj_ = None
    i, j = tp(i, j)
    if TR:
        di, dj = dj, di
        cj_, ci = ci, None
    cubes.append(dict(i=i, j=j, k=k, di=di, dj=dj, dk=dk, c=c, venue=venue, top=top, lit=lit, flat=flat, glow=glow, win=win, shadow=shadow, ci=ci, cj=cj_))

def decal(pts, c, op=1.0, venue=None):
    pts = [(*tp(i, j), k) for i, j, k in pts]
    decals.append(dict(pts=pts, c=c, op=op, venue=venue))

def rect(i0, i1, j0, j1, c, op=1.0, venue=None, k=0):
    decal([(i0, j0, k), (i1, j0, k), (i1, j1, k), (i0, j1, k)], c, op, venue)

def occ_raw(i0, i1, j0, j1):
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            occupied.add((i, j))

def tr_rng(i0, i1, j0, j1):
    a0, b0 = tp(i0, j0)
    a1, b1 = tp(i1, j1)
    return a0, a1, b0, b1

def occ(i0, i1, j0, j1):
    occ_raw(*tr_rng(i0, i1, j0, j1))

def setg(i, j, v):
    i, j = tp(i, j)
    ground[i][j] = v

def pave(i0, i1, j0, j1, kind='paved'):
    i0, i1, j0, j1 = tr_rng(i0, i1, j0, j1)
    occ_raw(i0, i1, j0, j1)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            if 0 <= i < N and 0 <= j < N and ground[i][j] != 'road':
                ground[i][j] = kind

def plate_i(iface, ja, jb, ka, kb, col, venue, glow=False):
    cube(iface, ja, ka, col, di=.03, dj=jb - ja, dk=kb - ka, venue=venue, top=col, flat=True, glow=glow, shadow=False)
def plate_j(jface, ia, ib, ka, kb, col, venue, glow=False):
    cube(ia, jface, ka, col, di=ib - ia, dj=.03, dk=kb - ka, venue=venue, top=col, flat=True, glow=glow, shadow=False)

def tree(i, j, s=1.0, venue=None):
    if SOFT:
        cube(i + .44, j + .44, 0, '#7b5232', di=.12, dj=.12, dk=.6 * s, venue=venue, shadow=False)
        cx, cy = tp(i + .5, j + .5)
        shade_c = ['#5aa844', '#62b04a', '#52a045'][int(i * 7 + j * 3) % 3]
        blobs.append(dict(x=cx, y=cy, z=.85 * s, r=.58 * s, c=shade_c, venue=venue))
        blobs.append(dict(x=cx, y=cy, z=1.25 * s, r=.4 * s, c='#74c05a', venue=venue))
        return
    cube(i + .44, j + .44, 0, '#7b5232', di=.12, dj=.12, dk=.55 * s, venue=venue)
    a = .78 * s; o = (1 - a) / 2
    cube(i + o, j + o, .5 * s, '#4f9a3a', di=a, dj=a, dk=.5 * s, top='#67b34b', venue=venue)
    b = .5 * s; o2 = (1 - b) / 2
    cube(i + o2, j + o2, s, '#5aa844', di=b, dj=b, dk=.35 * s, top='#7cc35a', venue=venue)

def mandacaru(i, j):
    g, t = '#3f8a4f', '#5aa565'
    cube(i + .44, j + .44, 0, g, di=.12, dj=.12, dk=1.5, top=t)
    cube(i + .28, j + .44, .55, g, di=.16, dj=.12, dk=.12)
    cube(i + .28, j + .44, .67, g, di=.1, dj=.12, dk=.5, top=t)
    cube(i + .56, j + .44, .8, g, di=.16, dj=.12, dk=.12)
    cube(i + .62, j + .44, .92, g, di=.1, dj=.12, dk=.42, top=t)

def rock(i, j):
    cube(i + .3, j + .35, 0, '#b9ab95', di=.4, dj=.3, dk=.18, top='#cfc2ad')

def car(i, j, along='j'):
    col = rnd.choice(['#e74c3c', '#f5f5f2', '#2f6fe0', '#9aa3ad', '#2b2f3a', '#f2b632'])
    if along == 'j':
        cube(i, j, 0.02, col, di=.36, dj=.72, dk=.2, top=mix(col, '#ffffff', .12))
        cube(i + .03, j + .2, .22, '#3a4660', di=.3, dj=.36, dk=.14, top=mix(col, '#ffffff', .2))
    else:
        cube(i, j, 0.02, col, di=.72, dj=.36, dk=.2, top=mix(col, '#ffffff', .12))
        cube(i + .2, j + .03, .22, '#3a4660', di=.36, dj=.3, dk=.14, top=mix(col, '#ffffff', .2))

def lamp(i, j, venue=None, h=2.2):
    cube(i, j, 0, '#7f889a', di=.08, dj=.08, dk=h, venue=venue)
    cube(i - .08, j - .08, h, '#f6f2e2', di=.24, dj=.24, dk=.1, venue=venue, lit=True)

floods = []
def refletor(i, j, h, key, tgt, cols=3):
    """Torre de refletores: poste + painel com lampadas nas faces visiveis."""
    cube(i, j, 0, '#8d96a6', di=.12, dj=.12, dk=h, venue=key)
    cube(i - .32, j - .32, h, '#4d5565', di=.76, dj=.76, dk=.4, venue=key, top='#8d96a6')
    top = i + .44
    w = .76 / cols
    for r in range(2):
        ka = h + .05 + r * .17
        for c in range(cols):
            ja = j - .32 + c * w + .04
            plate_i(top + .01, ja, ja + w - .08, ka, ka + .13, '#fffbe6', key, glow=True)
    jt = j + .44
    for r in range(2):
        ka = h + .05 + r * .17
        for c in range(cols):
            ia = i - .32 + c * w + .04
            plate_j(jt + .01, ia, ia + w - .08, ka, ka + .13, '#fffbe6', key, glow=True)
    fa = tp(i + .06, j + .06); ft = tp(*tgt)
    floods.append((fa[0], fa[1], h + .2, ft[0], ft[1]))

# ------------------------------------------------------------- arco (ginasios)
def barrel(key, i0, i1, j0, j1, wallH, archH, wall, roof, roofTop, gable, shell=False, res=3, ribs=None):
    """Cada fatia (ao longo de j) e um prisma longo ao longo de i -> ordem de pintura estavel."""
    if SOFT:
        archs.append(dict(key=key, i0=i0, i1=i1, j0=j0, j1=j1, wallH=wallH, archH=archH, wall=wall, roof=roof, roofTop=roofTop, gable=gable, shell=shell, ribs=ribs, TR=TR, offset=OFFSET))
        n = int(round((j1 - j0) * res))
        return [round(archH * math.sqrt(max(0.0, 1 - (2 * ((q + .5) / n - .5)) ** 2)) * 8) / 8 for q in range(n)]
    n = int(round((j1 - j0) * res))
    w = 1 / res
    L = i1 + 1 - i0
    hs = [round(archH * math.sqrt(max(0.0, 1 - (2 * ((q + .5) / n - .5)) ** 2)) * 8) / 8 for q in range(n)]
    for sl in range(n):
        jj = j0 + sl * w
        a = hs[sl]
        if shell:
            nb = [hs[q] for q in (sl - 1, sl + 1) if 0 <= q < n]
            th = max(.2, a - min(nb + [a]) + .2)
            cube(i0, jj, wallH + a - th, roof, di=L, dj=w, dk=th, venue=key, top=roofTop)
        else:
            cube(i0, jj, 0, wall, di=L, dj=w, dk=wallH, venue=key, top=roofTop, ci=gable)
            if a > 0:
                cube(i0, jj, wallH, roof, di=L, dj=w, dk=a, venue=key, top=roofTop, ci=gable)
            if ribs:
                for ii in range(math.floor(i0) + 1, math.ceil(i1 + 1)):
                    cube(ii - .03, jj, wallH + a, ribs, di=.06, dj=w, dk=.03, venue=key, top=ribs, flat=True, shadow=False)
    return hs

# ------------------------------------------------------------- locais
def estadio():
    key = 'estadio'
    i0, i1, j0, j1 = 4, 8, 11, 16
    occ(i0, i1, j0, j1)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            setg(i, j, 'field_a' if i % 2 == 0 else 'field_b')
    a0, a1, b0, b1 = 4.35, 8.7, 11.9, 16.6
    lw = .07
    W_ = '#ffffff'
    rect(a0, a1, b0, b0 + lw, W_, venue=key); rect(a0, a1, b1 - lw, b1, W_, venue=key)
    rect(a0, a0 + lw, b0, b1, W_, venue=key); rect(a1 - lw, a1, b0, b1, W_, venue=key)
    m = (a0 + a1) / 2; cj = (b0 + b1) / 2
    rect(m - lw / 2, m + lw / 2, b0, b1, W_, venue=key)
    for t in range(28):
        ang = t / 28 * 2 * math.pi
        x, y = m + .75 * math.cos(ang), cj + .75 * math.sin(ang)
        rect(x - .045, x + .045, y - .045, y + .045, W_, venue=key)
    for side in (a0, a1):
        d = 1 if side == a0 else -1
        x2 = side + d * .85
        lo, hi = min(side, x2), max(side, x2)
        rect(lo, hi, cj - 1.1, cj - 1.1 + lw, W_, venue=key); rect(lo, hi, cj + 1.1 - lw, cj + 1.1, W_, venue=key)
        rect(x2 - lw / 2, x2 + lw / 2, cj - 1.1, cj + 1.1, W_, venue=key)
        cube(side - (.06 if side == a0 else 0), cj - .4, 0, W_, di=.06, dj=.8, dk=.4, venue=key)
    # arquibancada coberta (lado j0) e muro
    for i in range(i0, i1 + 1):
        for step in range(3):
            cube(i, j0 - .05 + step * .28, 0, '#cfd5de', di=1, dj=.3, dk=.55 - step * .15, venue=key, top='#e3e7ee')
        cube(i, j0 - .05, .55, '#2f6fe0' if i % 2 else '#f4f6fa', di=1, dj=.3, dk=.18, venue=key)
        cube(i, j0 - .1, 1.25, '#9aa3b2', di=1, dj=.55, dk=.08, venue=key, top='#c6ccd6')
    for i in range(i0, i1 + 1, 2):
        cube(i + .45, j0 - .08, 0, '#8d96a6', di=.08, dj=.08, dk=1.25, venue=key)
    for j in range(j0, j1 + 1):
        cube(i0 - .18, j, 0, '#ece3d0', di=.18, dk=.32, venue=key, top='#f6efe0')
    for (ti, tj) in [(3.9, 10.7), (8.95, 10.7), (3.9, 17.1), (7.0, 17.1)]:
        refletor(ti, tj, 4.0, key, (6.5, 14.25))
    # Pavilhão da entrada, portão do campo e bloco baixo de serviço.
    global TR
    TR = (7, 14)
    occ(9, 12, 11, 18)
    occ(5, 9, 16, 17)
    cream, roof, clay = '#e8dfbf', '#e9e1ca', '#bc805f'
    front, back = 10.30, 9.48
    rect(10.06, 11.60, 11.05, 16.30, '#e4dece', venue=key)
    rect(5.35, 10.55, 16.25, 17.53, '#e4dece', venue=key)
    for j in (11.36, 14.83):
        rect(10.34, 11.50, j, j + .026, '#c7bfae', venue=key)

    cube(back, 11.68, 0, cream, di=front - back, dj=2.89, dk=2.04, venue=key, top=roof)
    # Bloco baixo paralelo à lateral do campo, recuado do portão.
    side_start, side_end = 5.50, 8.17
    side_near, side_far = 16.31, 17.19
    cube(side_start, side_near, 0, cream, di=side_end - side_start,
         dj=side_far - side_near, dk=1.30, venue=key, top=roof)
    cube(side_start - .04, side_near - .045, 1.20, clay,
         di=side_end - side_start + .08, dj=side_far - side_near + .09,
         dk=.47, venue=key, top='#d19776')
    cube(side_start + .34, side_far - .33, 1.67, clay, di=.34, dj=.29,
         dk=.22, venue=key, top='#d19776')
    plate_i(side_end + .02, side_near, side_far, 0, .34, clay, key)
    plate_j(side_far + .02, side_start, side_end, 0, .34, clay, key)
    for n in range(5):
        i = side_start + .95 + .085 * n
        plate_j(side_far + .035, i, i + .038, .69, .91, '#b7ae98', key)

    plate_i(front + .04, 11.68, 14.57, 0, .39, clay, key)
    plate_j(14.59, back, front + .015, 0, .39, clay, key)

    # Trecho que fecha a frente do campo até o portal na lateral.
    cube(10.06, 14.57, 0, cream, di=.19, dj=side_far - 14.57,
         dk=1.09, venue=key, top=roof)
    plate_i(10.27, 14.57, side_far, 0, .32, clay, key)

    # Portal lateral alinhado à fachada comprida do bloco baixo.
    for i0, i1, height in ((8.17, 8.55, 1.12), (9.49, 9.77, 1.14), (9.77, 10.23, 2.72)):
        cube(i0, side_far - .28, 0, cream, di=i1 - i0, dj=.28,
             dk=height, venue=key, top=roof)
        plate_j(side_far + .02, i0, i1, 0, .39, clay, key)
    plate_i(10.25, side_far - .28, side_far, 0, .39, clay, key)
    plate_j(side_far + .025, 8.55, 9.49, 0, 1.03, '#69737b', key)
    for n in range(10):
        i = 8.58 + n * .087
        plate_j(side_far + .04, i, i + .026, .04, .99, '#919aa0', key)
    plate_j(side_far + .055, 8.55, 9.49, .98, 1.04, '#b2b8b7', key)

    # Vidro verde quadriculado sob a marquise.
    plate_i(front + .07, 12.9, 13.92, 0, 1.13, '#355b4b', key)
    for j in (12.93, 13.16, 13.41, 13.65, 13.88):
        plate_i(front + .088, j, j + .027, .025, 1.09, '#819686', key)
    for k in (.31, .60, .87):
        plate_i(front + .09, 12.91, 13.91, k, k + .026, '#819686', key)

    # Marquise azul prolongada, com os cantos ligeiramente arredondados.
    for offset, length, depth in ((0, .16, .91), (.16, .15, 1.04), (.31, 2.35, 1.10),
                                  (2.66, .15, 1.04), (2.81, .16, .91)):
        cube(front - .14, 11.45 + offset, 1.47, '#203d98', di=depth, dj=length,
             dk=.22, venue=key, top='#3857ae')
    for j in (11.84, 13.66):
        cube(11.04, j, 0, '#8b674e', di=.08, dj=.08, dk=1.48, venue=key)
        for side in (-1, 1):
            for n in range(4):
                cube(11.04, j + side * .043 * (n + 1), 1.20 + .075 * n, '#8b674e',
                     di=.055, dj=.055, dk=.085, venue=key)
    TR = None
    anchors[key] = P(*tp(6.6, 13.8), 1.0)
    venue_bounds[key] = vb(3.4, 10.7, 10.4, 18.6)

def caninde():
    key = 'caninde'
    pave(18, 23, 11, 16)
    SAL, SALD = '#c8706b', '#b45e5a'
    wallH, archH = 1.7, 2.1
    hs = barrel(key, 18, 21, 11.5, 15.5, wallH, archH, '#efece6', '#cfd4da', '#e4e8ed', '#4f6fa8')
    # parede da fachada (salmao) rente ao corpo + trecho da lateral
    plate_i(22.02, 11.5, 15.5, 0, wallH, SAL, key)
    plate_j(15.52, 21.0, 22.0, 0, wallH, SAL, key)
    # contorno escuro da trelica no arco
    n = len(hs)
    for sl in range(0 if SOFT else n):
        jj = 11.5 + sl * (4.0 / n)
        plate_i(22.05, jj, jj + 4.0 / n, wallH + hs[sl] - .13, wallH + hs[sl], '#232f4d', key)
    # furos redondos (portholes)
    for (jc, kc) in [(12.15, 2.35), (12.8, 2.85), (13.45, 3.1), (14.1, 2.85), (14.75, 2.35)]:
        plate_i(22.06, jc - .13, jc + .13, kc - .13, kc + .13, '#1a2744', key)
    # placa, porta e grades de ventilacao
    plate_i(22.05, 12.3, 14.7, 1.22, 1.5, '#f3f1ee', key)
    plate_i(22.06, 12.5, 14.5, 1.33, 1.37, '#8a8f99', key)
    plate_i(22.05, 12.85, 13.75, 0, 1.0, '#4a4f5a', key)
    plate_i(22.07, 13.3, 13.7, 0, .95, '#f4f4f2', key)
    plate_i(22.07, 12.95, 13.25, 0, .9, '#2f333c', key)
    for (ja, jb) in [(11.7, 12.35), (14.55, 15.3)]:
        plate_i(22.05, ja, jb, 1.0, 1.14, '#f2f0ec', key)
    plate_i(22.04, 11.9, 12.2, .25, .6, SALD, key); plate_i(22.04, 14.9, 15.3, .45, .8, SALD, key)
    # janelinhas na lateral branca
    for ii in (18.5, 19.7, 20.9):
        plate_j(15.53, ii, ii + .45, 1.0, 1.22, '#8f98a8', key)
    # calcada de piso laranja
    rect(22.0, 24.0, 11.0, 16.0, '#e6c593', venue=key)
    for jj in (11.0, 12.0, 13.0, 14.0, 15.0):
        rect(22.0, 24.0, jj - .02, jj + .02, '#d3ad78', op=.6, venue=key)
    # academia ao ar livre (azul + amarelo)
    BL, YE = '#2f55c8', '#f2b632'
    for (gi, gj, kind) in [(22.35, 11.3, 0), (22.35, 12.1, 1), (22.35, 14.6, 0), (22.35, 15.4, 1),
                           (22.95, 11.7, 1), (22.95, 14.2, 0), (22.95, 15.0, 1), (23.2, 12.6, 0), (23.2, 14.3, 1)]:
        cube(gi, gj, 0, BL, di=.08, dj=.08, dk=.75, venue=key)
        if kind == 0:
            cube(gi - .12, gj - .1, .72, YE, di=.32, dj=.28, dk=.06, venue=key, top='#f8c94a')
            cube(gi - .02, gj - .3, 0, YE, di=.06, dj=.5, dk=.06, venue=key)
        else:
            cube(gi - .05, gj + .08, .38, YE, di=.2, dj=.3, dk=.07, venue=key, top='#f8c94a')
            cube(gi + .1, gj + .08, 0, BL, di=.06, dj=.06, dk=.5, venue=key)
    # bancos escuros e arbustos na frente
    for jb in (11.4, 13.0, 14.6):
        cube(23.65, jb, 0, '#3b3a3f', di=.2, dj=.8, dk=.22, venue=key, top='#4d4c52')
    for jb in range(11, 16):
        cube(23.8, jb + .1, 0, '#3f8a3a', di=.3, dj=.8, dk=.36, venue=key, top='#58a84a')
    refletor(19.4, 10.3, 3.6, key, (21.0, 13.5), 2)
    refletor(21.6, 10.3, 3.6, key, (21.0, 13.5), 2)
    tree(18, 16.4, .9, key)
    anchors[key] = P(*tp(20.0, 13.5), 4.3)
    venue_bounds[key] = vb(17.4, 24.2, 10.6, 17.2)

def kantarely():
    key = 'kantarely'
    pave(18, 23, 26, 31)
    barrel(key, 18, 22, 26.5, 30.0, 1.3, 2.3, '#eadf9f', '#aab2bd', '#c8ced6', '#f4a4b2', ribs='#b3bac4')
    for (ja, jb) in [(26.75, 27.7), (28.8, 29.75)]:
        plate_i(23.0, ja, jb, .28, 1.08, '#ffffff', key, glow=True)
        for kk in (.48, .68, .88):
            plate_i(23.03, ja, jb, kk, kk + .05, '#c9ccd3', key)
    plate_i(23.0, 27.95, 28.55, 0, .9, '#99a1ac', key)
    plate_i(23.0, 27.3, 29.2, 1.75, 1.92, '#c46b7c', key)
    plate_i(23.0, 27.6, 28.9, 2.12, 2.27, '#c46b7c', key)
    for ii in range(18, 22):
        plate_j(30.0, ii + .15, ii + .85, .32, .98, '#ffffff', key, glow=True)
    car(23.3, 29.9, 'j')
    refletor(23.8, 26.0, 3.4, key, (21.0, 28.25), 2)
    refletor(23.8, 30.9, 3.4, key, (21.0, 28.25), 2)
    tree(19, 31, .9, key); tree(21, 31, .9, key)
    if os.environ.get('JL_KANTARELY_READY') != '1':
        kantarely_reforma(key)
    anchors[key] = P(*tp(20.5, 28.25), 4.0)
    venue_bounds[key] = vb(17.4, 24.2, 25.6, 31.8)

def kantarely_reforma(key):
    # Andaime tubular e plataformas de trabalho diante da fachada.
    steel = '#87959e'
    for start, length, height in ((26.65, 1.58, 2.95), (28.45, 1.46, 3.32)):
        for i in (23.05, 23.42):
            for j in (start, start + length / 2, start + length):
                cube(i, j, 0, steel, di=.09, dj=.09, dk=height, venue=key, top='#c8d1d4')
            for k in (.52, 1.4, 2.29, height - .09):
                cube(i, start, k, '#c0cbd0', di=.075, dj=length + .08, dk=.07, venue=key)
        for k in (1.37, 2.26):
            cube(23.04, start, k, '#b59567', di=.49, dj=length + .09, dk=.095, venue=key, top='#d4b780')
        for k in (0, 1.4):
            for n in range(8):
                cube(23.50, start + n * length / 8, k + .45 + .11 * n,
                     '#a2aeb3', di=.055, dj=length / 8 + .035, dk=.12, venue=key)
    # Barreiras de obra laranja e faixas claras na entrada.
    for j in (27.54, 28.48, 29.42):
        cube(23.63, j, 0, '#4f5360', di=.24, dj=.13, dk=.1, venue=key)
        cube(23.71, j, .1, '#e48125', di=.09, dj=.09, dk=.72, venue=key)
    for k in (.33, .65):
        cube(23.7, 27.54, k, '#f38d2d', di=.08, dj=1.97, dk=.12, venue=key)
        for j in (27.74, 28.14, 28.54, 28.94, 29.34):
            plate_i(23.79, j, j + .14, k + .015, k + .10, '#fff2d6', key)

    # Andaime corrido e faixas de interdição no lado comprido do ginásio.
    side_start, side_end = 18.82, 22.93
    for j in (30.08, 30.49):
        for i in (18.82, 19.85, 20.88, 21.91, 22.93):
            cube(i, j, 0, steel, di=.08, dj=.08, dk=3.0, venue=key, top='#c8d1d4')
        for k in (.48, 1.3, 2.21, 2.91):
            cube(side_start, j, k, '#bec9ce', di=side_end - side_start + .08,
                 dj=.07, dk=.07, venue=key)
    for k in (1.27, 2.18):
        cube(side_start, 30.07, k, '#c0a275', di=side_end - side_start + .08,
             dj=.49, dk=.095, venue=key, top='#e1c58a')
    for start in (18.82, 19.85, 20.88, 21.91):
        for n in range(8):
            cube(start + .125 * n, 30.57, .5 + n * .10, '#9daab0',
                 di=.15, dj=.052, dk=.11, venue=key)
    for k in (.62, 1.60):
        plate_j(30.64, side_start, side_end + .08, k, k + .17, '#ffcf36', key)
        for n in range(20):
            i = side_start + .07 + n * .203
            for step in range(3):
                low = k + .015 + step * .047
                plate_j(30.66, i + step * .026, i + step * .026 + .073,
                        low, low + .047, '#514128', key)

def quadra():
    key = 'quadra'
    pave(32, 37, 26, 31, 'plaza')
    q0, q1, r0, r1 = 32.6, 36.4, 26.7, 29.8
    rect(q0, q1, r0, r1, '#8a919e', venue=key)
    rect(q0 + .25, q1 - .25, r0 + .25, r1 - .25, '#5c7090', venue=key)
    lw = .05
    for (a, b, c, d) in [(q0 + .25, q1 - .25, r0 + .25, r0 + .25 + lw), (q0 + .25, q1 - .25, r1 - .25 - lw, r1 - .25),
                         (q0 + .25, q0 + .25 + lw, r0 + .25, r1 - .25), (q1 - .25 - lw, q1 - .25, r0 + .25, r1 - .25),
                         ((q0 + q1) / 2 - lw / 2, (q0 + q1) / 2 + lw / 2, r0 + .25, r1 - .25)]:
        rect(a, b, c, d, '#f2f2ee', venue=key)
    # calcada branca em volta (meio-fio caiado)
    for (a, b, c, d) in [(32.0, 37.0, 26.0, 26.12), (32.0, 37.0, 30.88, 31.0), (32.0, 32.12, 26.0, 31.0), (36.88, 37.0, 26.0, 31.0)]:
        rect(a, b, c, d, '#f6f3ec', venue=key)
    # cobertura em arco (topo claro, lateral aberta), apoiada em trelicas
    barrel(key, 32, 36, 26.2, 30.3, 2.5, 2.25, '#d9d5cc', '#c7cac7', '#e5e7e3', '#535b57',
           shell=True, ribs='#aeb7b5')
    for ii in (32.05, 33.3, 34.6, 35.9, 37.0):
        for jj in (26.3, 30.15):
            cube(ii, jj, 0, '#747e7c', di=.1, dj=.1, dk=2.5, venue=key)
    # muretas rosa com pilares de concreto e alambrado
    PK, PKT, PKD = '#c69199', '#dfb5b9', '#ad747e'
    GA, GB = 34.0, 35.2   # entrada lateral (lado j=29.85)
    for jw in (26.35, 29.85):
        segs = [(32.0, 37.0)] if jw < 28 else [(32.0, GA), (GB, 37.0)]
        for (sa, sb) in segs:
            cube(sa, jw, 0, PK, di=sb - sa, dj=.15, dk=.75, venue=key, top=PKT)
            plate_j(jw + .15, sa, sb, 0, .2, PKD, key)
        for ii in (32.0, 33.2, 34.4, 35.6, 36.8):
            if jw > 28 and GA - .1 < ii < GB:
                continue
            cube(ii, jw - .03, 0, '#a9a59d', di=.22, dj=.21, dk=.95, venue=key, top='#c4c0b8')
            cube(ii + .09, jw + .05, .95, '#a7aebb', di=.04, dj=.04, dk=1.3, venue=key)
        for kk in (1.5, 2.1):
            if jw > 28:
                plate_j(jw + .16, 32, GA, kk, kk + .04, '#b3bac5', key)
                plate_j(jw + .16, GB, 37, kk, kk + .04, '#b3bac5', key)
            else:
                plate_j(jw + .16, 32, 37, kk, kk + .04, '#b3bac5', key)
    # portao de metal da entrada lateral + pilares
    for ii in (GA - .08, GB - .1):
        cube(ii, 29.82, 0, '#a9a59d', di=.18, dj=.21, dk=1.2, venue=key, top='#c4c0b8')
    plate_j(30.07, GA + .1, GB - .1, 0, 1.0, '#6f7782', key)
    for ii in [GA + .1 + n * .12 for n in range(9)]:
        plate_j(30.08, ii, ii + .03, .02, .98, '#4f565f', key)
    plate_j(30.08, GA + .1, GB - .1, .5, .54, '#4f565f', key)
    # Fachada aberta, mureta baixa e alambrado fino atrás da placa.
    cube(36.85, 26.5, 0, PK, di=.15, dj=3.35, dk=.36, venue=key, top=PKT)
    plate_i(37.0, 26.5, 29.85, 0, .13, PKD, key)
    for jj in (26.52, 27.15, 27.78, 28.41, 29.04, 29.80):
        plate_i(37.07, jj, jj + .045, .34, 2.14, '#727d80', key)
    for kk in (.83, 1.45, 2.1):
        plate_i(37.08, 26.52, 29.85, kk, kk + .033, '#8a9595', key)
    cube(36.8, 26.35, 0, '#a9a59d', di=.22, dj=.21, dk=.95, venue=key, top='#c4c0b8')
    cube(36.8, 29.8, 0, '#a9a59d', di=.22, dj=.21, dk=.95, venue=key, top='#c4c0b8')
    # Placa branca sobre suporte em V.
    plate_i(37.3, 27.54, 28.89, 1.99, 2.45, '#f6f6f2', key)
    for k, inset in ((2.09, .19), (2.2, .12), (2.31, .31)):
        plate_i(37.34, 27.54 + inset, 28.89 - inset, k, k + .045, '#606969', key)
    for side in (-1, 1):
        for n in range(12):
            jj = 28.19 + side * (.06 + n * .043)
            cube(37.24, jj, .13 + n * .16, '#efefe9', di=.062, dj=.062, dk=.19, venue=key)
    tree(36, 31, 1, key); tree(32, 31, .9, key)
    for (ri, rj) in [(32.1, 25.95), (36.7, 25.95), (32.1, 30.6), (36.7, 30.6)]:
        refletor(ri, rj, 4.9, key, (34.5, 28.25))
    anchors[key] = P(*tp(34.5, 28.25), 5.1)
    venue_bounds[key] = vb(31.4, 38.2, 25.6, 31.8)

def alto_da_beleza():
    key = 'alto'
    pave(18, 23, 19, 24)
    i0, i1, j0, j1 = 18.55, 23.5, 19.95, 23.4
    wall_h, arch_h = 2.05, 1.7
    coral, metal = '#ca8276', '#b6b7af'
    rect(18.25, 23.85, 19.45, 24.25, '#cdab8b', venue=key)
    rect(20.12, 20.94, j1, 24.25, '#ded9cb', venue=key)
    for a, b in [(18.25, 20.12), (20.94, 23.85)]:
        rect(a, b, 24.20, 24.26, '#ede8de', venue=key)

    barrel(key, i0, i1 - 1, j0, j1, wall_h, arch_h,
           coral, '#c8cbd0', '#f1f1ed', '#42464d', ribs='#adb4ba')
    if SOFT:
        # Pinte o volume antes dos detalhes baixos, rente à fachada lateral.
        archs[-1]['depth_offset'] = -2.8
    # O vão da empena tem tela escura, com parede de alvenaria abaixo.
    plate_i(i1 + .03, j0, j1, 0, 1.78, coral, key)
    plate_i(i1 + .04, j0, j1, .12, .29, '#ae695d', key)
    plate_i(i1 + .05, j0, j1, 1.74, 1.84, '#db9b8e', key)
    for n in range(1, 6):
        across = (j1 - j0) * n / 6
        height = wall_h + arch_h * math.sqrt(1 - (2 * n / 6 - 1) ** 2)
        plate_i(i1 + .052, j0 + across, j0 + across + .043,
                1.82, height - .12, '#8d949b', key)
    plate_i(i1 + .052, j0 + .13, j1 - .13, 2.17, 2.22, '#81878c', key)

    # Cobogós claros, faixa aberta sob o beiral e portão lateral corrugado.
    plate_j(j1 + .035, i0, i1, 1.8, 2.04, '#45464b', key)
    for n in range(7):
        left = i0 + .15 + n * .68
        plate_j(j1 + .04, left, left + .49, 1.15, 1.71, '#d8c9aa', key)
        for col in range(4):
            for row in range(3):
                u = left + .05 + col * .106
                v = 1.22 + row * .145
                plate_j(j1 + .054, u, u + .065, v, v + .075, '#766e63', key)
    plate_j(j1 + .075, 20.12, 20.94, 0, 1.22, metal, key)
    for n in range(6):
        u = 20.18 + n * .12
        plate_j(j1 + .09, u, u + .025, .06, 1.15, '#828982', key)
    plate_j(j1 + .077, 20.23, 20.82, 1.28, 1.58, '#417065', key)
    for height in (1.37, 1.47):
        plate_j(j1 + .09, 20.30, 20.75, height, height + .033, '#eef0e4', key)
    anchors[key] = P(*tp((i0 + i1) / 2, (j0 + j1) / 2), wall_h + arch_h)
    venue_bounds[key] = vb(18.25, 23.85, 19.45, 24.26)


def praca_igreja():
    pave(32, 37, 19, 24, 'plaza')
    for i in (33, 34):
        for j in (20, 21):
            for k in range(3):
                cube(i, j, k, '#fbfaf3', win='church')
    for k in range(3, 6):
        cube(34, 21, k, '#fbfaf3', win='church')
    cube(34, 21, 6, '#3d7bd9', top='#5b93e6', dk=.8)
    cube(34.42, 21.42, 6.8, '#f6d75a', di=.16, dj=.16, dk=.5)
    for (i, j) in [(33, 20), (34, 20), (33, 21)]:
        cube(i, j, 3, '#c8553d', top='#d9694f', dk=.35)
    for (a, b) in [(36, 20), (36, 22), (35, 23), (33, 23), (37, 19)]:
        tree(a, b, 1.1)
    rect(35.2, 35.8, 19.3, 23.7, '#d9ccb0'); rect(32.3, 36.7, 22.2, 22.6, '#d9ccb0')
    for jb in (19.6, 21.0):
        cube(35.1, jb, 0, '#7a5638', di=.18, dj=.5, dk=.18)

OFFSET = MAP_OFFSETS['estadio']
estadio()
TR = (21, 14)
OFFSET = MAP_OFFSETS['caninde']
caninde()
TR = (21, 29)
OFFSET = MAP_OFFSETS['kantarely']
kantarely()
TR = (35, 29)
OFFSET = MAP_OFFSETS['quadra']
quadra()
TR = (21, 22)
OFFSET = MAP_OFFSETS['alto']
alto_da_beleza()
TR = None
OFFSET = (0, 0)
praca_igreja()

# prefeitura (amarela, neoclassica) + jardim gradeado
TR = (28, 29)
occ(25, 30, 26, 31)
for i in range(25, 31):
    for j in range(26, 32):
        setg(i, j, 'grass' if i == 30 else 'plaza')
YEL, BEI, WHT = '#f1cf2f', '#dccba2', '#f7f5ef'
cube(26.8, 26.6, 0, BEI, di=2.9, dj=3.9, dk=1.9, top='#cdbf98')
FI, FJ = 29.7, 30.5
plate_i(FI + .02, 26.6, 30.5, 0, .5, YEL, None)
for jj in [26.6 + .3 * n for n in range(13)]:
    plate_i(FI + .03, jj + .1, jj + .2, .08, .46, '#d9b81f', None)
plate_i(FI + .02, 26.6, 30.5, 1.52, 1.72, YEL, None)
for (ja, jb) in [(26.6, 26.95), (28.2, 28.42), (28.78, 29.0), (30.15, 30.5)]:
    plate_i(FI + .02, ja, jb, .5, 1.52, YEL, None)
for (ja, jb) in [(27.05, 27.45), (29.6, 30.0)]:      # portas laterais
    plate_i(FI + .04, ja, jb, .5, 1.45, WHT, None)
for (ja, jb) in [(27.65, 28.0), (29.2, 29.55)]:      # janelas
    plate_i(FI + .04, ja, jb, .75, 1.38, WHT, None)
plate_i(FI + .04, 28.42, 28.78, .5, 1.45, WHT, None)  # porta central
plate_i(FI + .03, 28.25, 28.95, 1.45, 1.52, YEL, None)
for kk in (.5, 1.52):
    plate_j(FJ + .02, 26.8, 29.7, kk, kk + .1, YEL, None)
for (ia, ib) in [(27.4, 27.75), (28.35, 28.7)]:
    plate_j(FJ + .03, ia, ib, .7, 1.35, WHT, None)
# platibanda com ameias
cube(26.8, 26.6, 1.9, '#cdbf98', di=2.9, dj=3.9, dk=.12, top='#d9cca6')
for n in range(10):
    cube(FI - .12, 26.65 + n * .4, 2.02, BEI, di=.12, dj=.22, dk=.22, top=YEL)
for n in range(8):
    cube(26.85 + n * .36, FJ - .12, 2.02, BEI, di=.22, dj=.12, dk=.22, top=YEL)
# gradil preto e jardim
for jj in [26.6 + .5 * n for n in range(8)]:
    cube(30.45, jj, 0, '#2b2d33', di=.04, dj=.04, dk=.7)
for kk in (.25, .62):
    plate_i(30.47, 26.6, 30.5, kk, kk + .04, '#2b2d33', None)
for (pi_, pj) in [(30.1, 27.0), (30.1, 29.9)]:
    cube(pi_, pj, 0, '#8a8f99', di=.08, dj=.08, dk=1.9)
    for (a_, b_, c_, d_) in [(-.3, -.3, .6, .6), (-.4, .1, .8, .08)]:
        cube(pi_ + a_, pj + b_, 1.85, '#2f7d3a', di=c_, dj=d_, dk=.14, top='#3e9648')
    cube(pi_ - .1, pj - .3, 1.85, '#2f7d3a', di=.08, dj=.7, dk=.14)
cube(30.5, 28.4, 0, '#9aa3b2', di=.07, dj=.07, dk=3.0)
cube(30.52, 28.47, 2.5, '#2f9e5a', di=.02, dj=.6, dk=.4, flat=True)
TR = None

# ------------------------------------------------------------- casas
HOUSE = ['#f6f1e4', '#f3b49b', '#9fd3e3', '#f6d873', '#bde39c', '#eaa7c6', '#c9b8f0', '#f4c27f', '#e9e4d6', '#a8d8c8']
ROOF = ['#c8553d', '#b5473a', '#d8703f', '#c06a4a']
blocks_i = [(0, 2), (4, 8), (10, 15), (18, 23), (25, 30), (32, 37), (39, 39)]
blocks_j = [(0, 3), (5, 9), (11, 16), (19, 24), (26, 31), (33, 38)]
for (i0, i1) in blocks_i:
    for (j0, j1) in blocks_j:
        outskirts = (i0 + j0) < 8 or i0 >= 39 or j0 >= 33 and i0 >= 32
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                if (i, j) in occupied or ground[i][j] == 'road':
                    continue
                edge = i in (i0, i1) or j in (j0, j1)
                r = rnd.random()
                if outskirts:
                    if r < .1: mandacaru(i, j)
                    elif r < .17: tree(i, j, .8)
                    elif r < .24: rock(i, j)
                    continue
                if edge and r < .86:
                    col = rnd.choice(HOUSE)
                    h = 1 if rnd.random() < .78 else 2
                    for k in range(h):
                        cube(i, j, k, col, win='house')
                    if rnd.random() < .7:
                        rf = rnd.choice(ROOF)
                        if SOFT:
                            roofs.append(dict(i=i, j=j, k=h, c=rf, ridge='j' if (i + j) % 2 else 'i'))
                        else:
                            cube(i, j, h, rf, dk=.3, top=mix(rf, '#ffffff', .12))
                    else:  # platibanda
                        cube(i, j, h, col, dk=.18, top=mix(col, '#000000', .06))
                    ground[i][j] = 'yard'
                elif not edge:
                    if r < .35: tree(i, j, .9)
                    elif r < .45: ground[i][j] = 'grass'
                    else: ground[i][j] = 'yard'

# carros estacionados e postes
for n in range(26):
    i = rnd.randrange(0, N); j = rnd.randrange(0, N)
    if i in ROAD_I and j not in ROAD_J:
        car(i + .58, j + .14, 'j')
    elif j in ROAD_J and i not in ROAD_I:
        car(i + .14, j + .58, 'i')
lamps = []
for i in range(N):
    for j in range(N):
        if ground[i][j] == 'road' and (i * 7 + j * 3) % 6 == 0 and (i in ROAD_I) != (j in ROAD_J):
            lamps.append((i, j))

# ------------------------------------------------------------- paletas
DAY = dict(sky='#a8dcf7', sand='#e9d6a3', sand2='#e1cb92', grass='#b6d06c', grass2='#a5c35e',
           road='#6c6977', curb='#d9d3c4', dash='#f3d35c', zebra='#efefea',
           side_i='#b07d52', side_j='#8e6040', side2_i='#86593a', side2_j='#6c472d',
           field_a='#4db152', field_b='#5bbd60', paved='#dcd6ca', plaza='#ece2c9', yard='#e6d39f')
NB = '#121a3a'
def night(c, t=.6):
    return mix(c, NB, t)

def project_svg(mode, cubes_l, decals_l, ground_on=True, view=None, sky=True, pal_over=None, cx=CX, oy=OY, w=W, h=H, scale=1.0, shadows=True, base=None):
    is_n = mode == 'noite'
    pal = dict(DAY)
    if is_n:
        pal = {k: night(v, .62) for k, v in pal.items()}
        pal['sky'] = '#0b1229'
    out = []
    def PP(i, j, k=0.0):
        x, y = P(i, j, k, cx, oy)
        return x * scale, y * scale
    def poly(pts3, fill, op=None, stroke=True):
        pts = [PP(*p) for p in pts3]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) < -2 or min(xs) > w + 2 or max(ys) < -2 or min(ys) > h + 2:
            return
        s = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        extra = f' opacity="{op}"' if op is not None else ''
        st = f' stroke="{fill}" stroke-width=".45" stroke-linejoin="round"' if stroke and op is None else ''
        out.append(f'<polygon points="{s}" fill="{fill}"{st}{extra}/>')
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">')
    if sky:
        out.append(f'<rect width="{w}" height="{h}" fill="{pal["sky"]}"/>')
        rr = random.Random(3)
        if is_n:
            for _ in range(80):
                x, y = rr.randrange(0, w), rr.randrange(0, 300)
                s = rr.choice([1.2, 1.6, 2.2])
                out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#ffffff" opacity="{rr.choice([.4, .6, .9])}"/>')
            out.append('<circle cx="322" cy="62" r="15" fill="#fbf6dc"/><circle cx="328" cy="58" r="13" fill="#0b1229" opacity=".22"/>')
            out.append('<circle cx="322" cy="62" r="28" fill="#fbf6dc" opacity=".07"/>')
        else:
            for (cxx, cyy, sc) in [(62, 58, 1.0), (300, 40, .8), (250, 108, .55), (120, 130, .5)]:
                out.append(f'<g opacity=".95"><rect x="{cxx:.0f}" y="{cyy + 6 * sc:.0f}" width="{64 * sc:.0f}" height="{14 * sc:.0f}" rx="{7 * sc:.1f}" fill="#ffffff"/>'
                           f'<rect x="{cxx + 12 * sc:.0f}" y="{cyy - 2 * sc:.0f}" width="{30 * sc:.0f}" height="{16 * sc:.0f}" rx="{8 * sc:.1f}" fill="#ffffff"/>'
                           f'<rect x="{cxx + 32 * sc:.0f}" y="{cyy - 6 * sc:.0f}" width="{22 * sc:.0f}" height="{14 * sc:.0f}" rx="{7 * sc:.1f}" fill="#ffffff"/></g>')
        # Pico do Cabugi + serras
        mc = ['#a9bdb8', '#97ada7', '#86a098'] if not is_n else ['#232d55', '#1d274c', '#182143']
        veg = '#9cb796' if not is_n else '#202b52'
        bx, by, s = 148, 160, 8.5
        layers = [11, 10, 9, 8, 7, 6, 5, 4.2, 3.4, 2.8, 2.3, 1.9, 1.55, 1.25, 1.0, .8, .6, .45]
        for L, r in enumerate(layers):
            y = by - L * 7
            x0, x1 = bx - r * s * 2, bx + r * s * 2
            out.append(f'<polygon points="{x0:.1f},{y:.1f} {bx:.1f},{y - r * s:.1f} {x1:.1f},{y:.1f} {x1:.1f},{y + 7:.1f} {bx:.1f},{y + r * s + 7:.1f} {x0:.1f},{y + 7:.1f}" fill="{mc[1]}"/>')
            out.append(f'<polygon points="{bx:.1f},{y + r * s:.1f} {x1:.1f},{y:.1f} {x1:.1f},{y + 7:.1f} {bx:.1f},{y + r * s + 7:.1f}" fill="{mc[2]}"/>')
            out.append(f'<polygon points="{x0:.1f},{y:.1f} {bx:.1f},{y - r * s:.1f} {x1:.1f},{y:.1f} {bx:.1f},{y + r * s:.1f}" fill="{mc[0] if L > 4 else veg}"/>')
        for (hx, hw, hh) in [(36, 80, 24), (292, 110, 30), (372, 70, 18)]:
            for L in range(int(hh // 5)):
                ww = hw * (1 - L / (hh / 5 + 1))
                y = 150 - L * 5
                out.append(f'<rect x="{hx - ww / 2:.0f}" y="{y}" width="{ww:.0f}" height="6" fill="{mc[2] if L % 2 else mc[1]}"/>')
    if ground_on:
        for t in range(N):
            for (k0, k1, ci, cj) in [(-1.4, 0, pal['side_i'], pal['side_j']), (-2.8, -1.4, pal['side2_i'], pal['side2_j'])]:
                poly([(N, t, k1), (N, t + 1, k1), (N, t + 1, k0), (N, t, k0)], ci)
                poly([(t, N, k1), (t + 1, N, k1), (t + 1, N, k0), (t, N, k0)], cj)
        rg = random.Random(11)
        for i in range(N):
            for j in range(N):
                g = ground[i][j]
                if g == 'grass': c = pal['grass'] if rg.random() < .6 else pal['grass2']
                elif g == 'sand': c = pal['sand'] if rg.random() < .7 else pal['sand2']
                else: c = pal[g]
                poly([(i, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i, j + 1, 0)], c)
        # calcadas, faixas e zebras
        for i in range(N):
            for j in range(N):
                if ground[i][j] != 'road': continue
                ri, rj = i in ROAD_I, j in ROAD_J
                if ri and not rj:
                    if i - 1 >= 0 and ground[i - 1][j] != 'road': poly([(i, j, 0), (i + .14, j, 0), (i + .14, j + 1, 0), (i, j + 1, 0)], pal['curb'])
                    if i + 1 < N and ground[i + 1][j] != 'road': poly([(i + .86, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i + .86, j + 1, 0)], pal['curb'])
                    if i == AVE_I[0]: poly([(17 - .04, j + .3, 0), (17 + .04, j + .3, 0), (17 + .04, j + .7, 0), (17 - .04, j + .7, 0)], pal['dash'])
                    if (j + 1 < N and ground[i][j + 1] == 'road' and (j + 1) in ROAD_J) or (j - 1 >= 0 and (j - 1) in ROAD_J):
                        for z in range(4):
                            a = i + .2 + z * .17
                            jj = j + .62 if (j + 1) in ROAD_J else j + .08
                            poly([(a, jj, 0), (a + .09, jj, 0), (a + .09, jj + .3, 0), (a, jj + .3, 0)], pal['zebra'])
                if rj and not ri:
                    if j - 1 >= 0 and ground[i][j - 1] != 'road': poly([(i, j, 0), (i + 1, j, 0), (i + 1, j + .14, 0), (i, j + .14, 0)], pal['curb'])
                    if j + 1 < N and ground[i][j + 1] != 'road': poly([(i, j + .86, 0), (i + 1, j + .86, 0), (i + 1, j + 1, 0), (i, j + 1, 0)], pal['curb'])
                    if j == AVE_J[0]: poly([(i + .3, 18 - .04, 0), (i + .7, 18 - .04, 0), (i + .7, 18 + .04, 0), (i + .3, 18 + .04, 0)], pal['dash'])
    if base:
        a0, a1, b0, b1, ctop = base
        poly([(a1, b0, 0), (a1, b1, 0), (a1, b1, -.35), (a1, b0, -.35)], '#cfc6b6')
        poly([(a0, b1, 0), (a1, b1, 0), (a1, b1, -.35), (a0, b1, -.35)], '#b7ad9b')
        poly([(a0, b0, 0), (a1, b0, 0), (a1, b1, 0), (a0, b1, 0)], ctop)
    for d in decals_l:
        c = d['c'] if not is_n else night(d['c'], .4)
        poly(d['pts'], c, None if d['op'] >= 1 else d['op'])
    # sombras (dia)
    if not is_n and shadows:
        out.append('<g opacity=".2" fill="#1c2147">')
        for c in cubes_l:
            if not c['shadow'] or c['di'] < .05 or c['dj'] < .05: continue
            k0, k1 = c['k'], c['k'] + c['dk']
            s0, s1 = k0 * .5, k1 * .5
            i, j, di, dj = c['i'], c['j'], c['di'], c['dj']
            pts = [(i, j + s0, 0), (i + di, j + s0, 0), (i + di, j + dj + s1, 0), (i, j + dj + s1, 0)]
            pp = [PP(*p) for p in pts]
            if max(p[0] for p in pp) < 0 or min(p[0] for p in pp) > w or max(p[1] for p in pp) < 0 or min(p[1] for p in pp) > h: continue
            out.append('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pp) + '"/>')
        out.append('</g>')
    elif is_n:
        out.append('<g fill="#ffd36b">')
        for (i, j) in (lamps if ground_on else []):
            for (r, op) in [(1.3, .07), (.7, .1)]:
                pp = [PP(i + .5 + dx * r, j + .5 + dy * r, 0) for (dx, dy) in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                out.append(f'<polygon opacity="{op}" points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pp) + '"/>')
        out.append('</g>')
        for key, (a0, a1, b0, b1) in venue_bounds.items():
            if any(c['venue'] == key for c in cubes_l):
                poly([(a0 + .4, b0 + .4, 0), (a1 - .4, b0 + .4, 0), (a1 - .4, b1 - .4, 0), (a0 + .4, b1 - .4, 0)], '#fff1b8', .14)
    if is_n:
        for (fi, fj, fh, ti, tj) in floods:
            if not any(c['venue'] and abs(c['i'] - fi) < 3 for c in cubes_l) and ground_on is False:
                continue
            for (r, op) in [(1.6, .06), (1.0, .08)]:
                pp = [PP(ti + dx * r, tj + dy * r, 0) for (dx, dy) in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                out.append(f'<polygon opacity="{op}" fill="#fff1b8" points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pp) + '"/>')
            h0 = PP(fi, fj, fh)
            a = PP(ti - 1.2, tj + 1.2, 0); b = PP(ti + 1.2, tj - 1.2, 0)
            out.append(f'<polygon opacity=".07" fill="#fff6cf" points="{h0[0]:.1f},{h0[1]:.1f} {a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f}"/>')
    allc = list(cubes_l)
    if is_n:
        for (i, j) in (lamps if ground_on else []):
            allc.append(dict(i=i + .46, j=j + .46, k=0, di=.08, dj=.08, dk=1.6, c='#6f7890', venue=None, top=None, lit=False, flat=False, glow=False, win=None, shadow=False))
            allc.append(dict(i=i + .38, j=j + .38, k=1.6, di=.24, dj=.24, dk=.12, c='#ffe39a', venue=None, top='#fff4c8', lit=True, flat=False, glow=False, win=None, shadow=False))
    allc.sort(key=lambda c: (c['i'] + c['di'] / 2 + c['j'] + c['dj'] / 2 + c['k'] + c['dk'] / 2, c['k']))
    solid = set()
    for c in cubes_l:
        if (c['di'], c['dj'], c['dk']) == (1, 1, 1) and float(c['i']).is_integer() and float(c['j']).is_integer():
            solid.add((c['i'], c['j'], c['k']))
    wr = random.Random(5)
    for c in allc:
        i, j, k, di, dj, dk = c['i'], c['j'], c['k'], c['di'], c['dj'], c['dk']
        base = c['c']; top = c['top'] or base
        if is_n:
            t = 0 if c['lit'] else (.36 if c['venue'] else .6)
            base = night(base, t); top = night(top, t)
            if c['glow']: base = top = '#ffd36b'
        unit = (di, dj, dk) == (1, 1, 1)
        cib = c.get('ci') or c['c']
        if is_n:
            cib = night(cib, 0 if c['lit'] else (.36 if c['venue'] else .6))
        Rc = shade(cib, .9) if not c['lit'] else cib      # face +i (luz)
        Lc = shade(base, .72) if not c['lit'] else shade(base, .9)  # face +j (sombra)
        if c.get('cj'):
            cjb = c['cj'] if not is_n else night(c['cj'], 0 if c['lit'] else (.36 if c['venue'] else .6))
            Lc = shade(cjb, .82)
            if not c['lit']: Rc = shade(base, .95)
        if c['flat']: Lc = Rc = base
        if not (unit and (i, j, k + 1) in solid):
            poly([(i, j, k + dk), (i + di, j, k + dk), (i + di, j + dj, k + dk), (i, j + dj, k + dk)], top)
        if not (unit and (i + 1, j, k) in solid):
            poly([(i + di, j, k + dk), (i + di, j + dj, k + dk), (i + di, j + dj, k), (i + di, j, k)], Rc)
        if not (unit and (i, j + 1, k) in solid):
            poly([(i, j + dj, k + dk), (i + di, j + dj, k + dk), (i + di, j + dj, k), (i, j + dj, k)], Lc)
        if c['win']:
            for face in ('i', 'j'):
                if face == 'i' and (i + 1, j, k) in solid: continue
                if face == 'j' and (i, j + 1, k) in solid: continue
                lw_ = is_n and wr.random() < .55
                wc = '#ffd36b' if lw_ else (night('#3d4c68', .5) if is_n else '#45546f')
                frame = '#ffffff' if not is_n else night('#ffffff', .6)
                if c['win'] == 'house' and k == 0 and wr.random() < .5:
                    # porta + janela
                    if face == 'j':
                        poly([(i + .15, j + 1, k + .7), (i + .42, j + 1, k + .7), (i + .42, j + 1, k), (i + .15, j + 1, k)], shade(base, .45) if not is_n else wc)
                        poly([(i + .58, j + 1, k + .7), (i + .86, j + 1, k + .7), (i + .86, j + 1, k + .35), (i + .58, j + 1, k + .35)], wc)
                    else:
                        poly([(i + 1, j + .15, k + .7), (i + 1, j + .42, k + .7), (i + 1, j + .42, k), (i + 1, j + .15, k)], shade(base, .5) if not is_n else wc)
                        poly([(i + 1, j + .58, k + .7), (i + 1, j + .86, k + .7), (i + 1, j + .86, k + .35), (i + 1, j + .58, k + .35)], wc)
                else:
                    if face == 'j':
                        poly([(i + .28, j + 1, k + .74), (i + .72, j + 1, k + .74), (i + .72, j + 1, k + .32), (i + .28, j + 1, k + .32)], wc)
                    else:
                        poly([(i + 1, j + .28, k + .74), (i + 1, j + .72, k + .74), (i + 1, j + .72, k + .32), (i + 1, j + .28, k + .32)], wc)
    out.append('</svg>')
    return '\n'.join(out)

def venue_thumb(key, mode='dia'):
    a0, a1, b0, b1 = venue_bounds[key]
    cl = [c for c in cubes if c['venue'] == key]
    dl = [d for d in decals if d['venue'] == key]
    ctop = '#4fae55' if key == 'estadio' else ('#ece2c9' if key == 'quadra' else '#e6dfd2')
    # enquadra: centro do local no meio de 240x200
    ci, cj = (a0 + a1) / 2, (b0 + b1) / 2
    x0, y0 = P(ci, cj, 1.4)
    sc = 1.15
    cxx = 120 / sc - (x0 - CX)
    oyy = 112 / sc - (y0 - OY)
    svg = project_svg(mode, cl, dl, ground_on=False, sky=False, cx=cxx, oy=oyy, w=240, h=200, scale=sc, shadows=False, base=(a0, a1, b0, b1, ctop))
    return svg

HULL = {'estadio': (3.8, 10.6, 10.9, 18.55, 2.72), 'caninde': (18.5, 22.5, 11, 16, 3.8),
        'kantarely': (18.5, 22.0, 26.0, 31.0, 3.6), 'quadra': (32.2, 36.3, 26.0, 31.0, 4.8),
        'alto': (18.95, 22.4, 19.55, 24.5, 3.75)}

def bounds_for_hull(key):
    a0, a1, b0, b1, kh = HULL[key]
    oi, oj = MAP_OFFSETS.get(key, (0, 0))
    return a0 + oi, a1 + oi, b0 + oj, b1 + oj, kh

def hulls():
    res = {}
    for k in HULL:
        a0, a1, b0, b1, kh = bounds_for_hull(k)
        pts = [P(a0, b0, kh), P(a1, b0, kh), P(a1, b0, 0), P(a1, b1, 0), P(a0, b1, 0), P(a0, b1, kh)]
        x0 = min(p[0] for p in pts); y0 = min(p[1] for p in pts)
        x1 = max(p[0] for p in pts); y1 = max(p[1] for p in pts)
        rel = [(round(x - x0, 1), round(y - y0, 1)) for x, y in pts]
        res[k] = dict(x=round(x0), y=round(y0), w=round(x1 - x0), h=round(y1 - y0),
                      clip='polygon(' + ', '.join(f'{x}px {y}px' for x, y in rel) + ')',
                      pts=' '.join(f'{x},{y}' for x, y in rel))
    return res

def player(i, j, shirt, shorts, gk=False):
    skin = '#e0ac84' if int(i * 10 + j * 7) % 3 else '#a8714a'
    hair = '#2b2018' if int(i * 13 + j * 5) % 2 else '#5a3a22'
    return dict(
        cubes=[dict(i=i + .02, j=j + .02, k=0, di=.16, dj=.16, dk=.2, c=skin, venue=None, top=None, lit=False, flat=False, glow=False, win=None, shadow=False, ci=None),
               dict(i=i, j=j, k=.2, di=.2, dj=.2, dk=.14, c=shorts, venue=None, top=None, lit=False, flat=False, glow=False, win=None, shadow=False, ci=None),
               dict(i=i - .01, j=j - .01, k=.34, di=.22, dj=.22, dk=.3, c=shirt, venue=None, top=mix(shirt, '#ffffff', .18), lit=False, flat=False, glow=False, win=None, shadow=False, ci=None),
               dict(i=i + .03, j=j + .03, k=.64, di=.14, dj=.14, dk=.15, c=skin, venue=None, top=hair, lit=False, flat=False, glow=False, win=None, shadow=False, ci=None)],
        decals=[dict(pts=[(i - .04, j - .04, 0), (i + .28, j - .04, 0), (i + .28, j + .28, 0), (i - .04, j + .28, 0)], c='#10331a', op=.28, venue=None)])

def ball(i, j):
    return dict(cubes=[dict(i=i, j=j, k=0, di=.11, dj=.11, dk=.11, c='#ffffff', venue=None, top='#ffffff', lit=True, flat=False, glow=False, win=None, shadow=False, ci=None)],
                decals=[dict(pts=[(i - .02, j - .02, 0), (i + .14, j - .02, 0), (i + .14, j + .14, 0), (i - .02, j + .14, 0)], c='#10331a', op=.25, venue=None)])

def jogo_svg(items, seed):
    """items: (fig, amplitude_i, amplitude_j). Cada figura anda de leve (SMIL) para parecer jogo rolando."""
    rr = random.Random(seed)
    items = sorted(items, key=lambda t: t[3])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    for (fig, ai, aj, _) in items:
        inner = project_svg('dia', fig['cubes'], fig['decals'], ground_on=False, sky=False, shadows=False)
        inner = '\n'.join(inner.split('\n')[1:-1])
        dx1 = (ai - aj) * TW2; dy1 = (ai + aj) * TH2
        dx2 = (-aj * .8 - ai * .6) * TW2 * .6; dy2 = (aj * .8 - ai * .6) * TH2 * .6
        dur = round(2.6 + rr.random() * 2.2, 1); beg = -round(rr.random() * 4, 1)
        v = f'0 0;{dx1:.1f} {dy1:.1f};{dx2:.1f} {dy2:.1f};{-dx1:.1f} {-dy1:.1f};0 0'
        out.append(f'<g><animateTransform attributeName="transform" type="translate" values="{v}" dur="{dur}s" begin="{beg}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.25;.5;.75;1" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1"/>{inner}</g>')
    out.append('</svg>')
    return '\n'.join(out)

def jogo_quadra():
    A, B = ('#e53935', '#ffffff'), ('#ffd23f', '#1d3fa6')
    pos = [(33.0, 28.05, A, 1), (33.7, 27.25, A, 0), (33.8, 28.85, A, 0), (34.45, 27.85, A, 0), (34.9, 28.95, A, 0),
           (35.85, 28.05, B, 1), (35.2, 27.3, B, 0), (35.4, 28.7, B, 0), (34.7, 27.1, B, 0), (34.5, 28.5, B, 0)]
    items = []
    for (i, j, tm, gk) in pos:
        sh = '#ff8a3d' if (gk and tm is A) else ('#a855f7' if gk else tm[0])
        items.append((player(i, j, sh, tm[1]), .1 if gk else .28, .1 if gk else .24, i + j))
    items.append((ball(34.55, 27.9), .5, .35, 99 + 34.55 + 27.9))
    return jogo_svg(items, 4)

def jogo_estadio():
    A, B = ('#2f6fe0', '#ffffff'), ('#ffd23f', '#1d3fa6')
    pos = []
    for (i, j, tm, gk) in [(6.5, 12.25, A, 1), (6.5, 16.25, B, 1)]: pos.append((i, j, tm, gk))
    for i in [5.0, 5.9, 7.1, 8.0]:
        pos += [(i, 12.9, A, 0), (i, 15.6, B, 0)]
    for i in [5.2, 6.1, 7.0, 7.9]:
        pos += [(i, 13.6, A, 0), (i + .15, 14.95, B, 0)]
    pos += [(5.7, 14.4, A, 0), (7.0, 14.5, A, 0), (6.1, 14.15, B, 0), (7.45, 14.0, B, 0)]
    items = []
    for (i, j, tm, gk) in pos:
        sh = '#ff8a3d' if (gk and tm is A) else ('#a855f7' if gk else tm[0])
        items.append((player(i, j, sh, tm[1]), .1 if gk else .32, .1 if gk else .3, i + j))
    items.append((ball(6.5, 14.3), .6, .5, 99 + 20.8))
    return jogo_svg(items, 7)

if __name__ == '__main__':
    outdir = sys.argv[1]
    open(f'{outdir}/jogo-estadio.svg', 'w').write(jogo_estadio())
    for m in ('dia', 'noite'):
        open(f'{outdir}/mapa-{m}.svg', 'w').write(project_svg(m, cubes, decals))
    for k in venue_bounds:
        open(f'{outdir}/local-{k}.svg', 'w').write(venue_thumb(k))
    print(json.dumps({'anchors': {k: [round(v[0]), round(v[1])] for k, v in anchors.items()}, 'hulls': hulls()}))

# ------------------------------------------------------------- vista frontal (heroi)
def hero_svg(key, mode='dia', S=46.0, SK=41.0, fx=310.0, fy=572.0):
    is_n = mode == 'noite'
    pal = dict(DAY)
    if is_n:
        pal = {k: night(v, .62) for k, v in pal.items()}
        pal['sky'] = '#0b1229'
    a0, a1, b0, b1, kh = bounds_for_hull(key)
    fi, fj = a1, (b0 + b1) / 2
    def PF(i, j, k=0.0):
        x = (0.5 * (i - fi) - (j - fj)) * S + fx
        y = (0.55 * (i - fi) + 0.18 * (j - fj)) * S - k * SK + fy
        return (W - x, y)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    def poly(pts3, fill, op=None):
        pts = [PF(*p) for p in pts3]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) < -2 or min(xs) > W + 2 or max(ys) < -2 or min(ys) > H + 2:
            return
        s = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        if op is None:
            out.append(f'<polygon points="{s}" fill="{fill}" stroke="{fill}" stroke-width=".5" stroke-linejoin="round"/>')
        else:
            out.append(f'<polygon points="{s}" fill="{fill}" opacity="{op}"/>')
    # ceu
    out.append(f'<rect width="{W}" height="{H}" fill="{pal["sky"]}"/>')
    rr = random.Random(9)
    if is_n:
        for _ in range(60):
            x, y = rr.randrange(0, W), rr.randrange(0, 220)
            out.append(f'<rect x="{x}" y="{y}" width="1.6" height="1.6" fill="#ffffff" opacity="{rr.choice([.4, .7, .9])}"/>')
        out.append('<circle cx="70" cy="80" r="16" fill="#fbf6dc"/><circle cx="76" cy="76" r="14" fill="#0b1229" opacity=".22"/>')
    else:
        for (cxx, cyy, sc) in [(40, 70, 1.0), (250, 110, .7)]:
            out.append(f'<g opacity=".95"><rect x="{cxx}" y="{cyy + 6 * sc:.0f}" width="{70 * sc:.0f}" height="{16 * sc:.0f}" rx="{8 * sc:.1f}" fill="#ffffff"/>'
                       f'<rect x="{cxx + 14 * sc:.0f}" y="{cyy - 4 * sc:.0f}" width="{34 * sc:.0f}" height="{18 * sc:.0f}" rx="{9 * sc:.1f}" fill="#ffffff"/></g>')
    # horizonte: serras e Cabugi
    mc = ['#a9bdb8', '#97ada7', '#86a098'] if not is_n else ['#232d55', '#1d274c', '#182143']
    hz = 250
    out.append(f'<polygon points="0,{hz} 60,{hz - 26} 130,{hz - 18} 210,{hz - 34} 300,{hz - 14} 390,{hz - 28} 390,{hz + 40} 0,{hz + 40}" fill="{mc[2]}"/>')
    out.append(f'<polygon points="250,{hz} 300,{hz - 60} 318,{hz - 96} 330,{hz - 102} 344,{hz - 92} 362,{hz - 58} 390,{hz - 30} 390,{hz + 10} 240,{hz + 10}" fill="{mc[1]}"/>')
    out.append(f'<rect x="0" y="{hz - 2}" width="{W}" height="{H - hz + 2}" fill="{pal["sand"]}"/>')
    # chao da regiao
    m = 6
    i0, i1 = max(0, int(a0) - m), min(N - 1, int(a1) + m)
    j0, j1 = max(0, int(b0) - m), min(N - 1, int(b1) + m)
    rg = random.Random(11)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            g = ground[i][j]
            if g == 'grass': c = pal['grass'] if rg.random() < .6 else pal['grass2']
            elif g == 'sand': c = pal['sand'] if rg.random() < .7 else pal['sand2']
            else: c = pal[g]
            poly([(i, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i, j + 1, 0)], c)
            if g == 'road':
                ri, rj = i in ROAD_I, j in ROAD_J
                if ri and not rj:
                    if ground[i - 1][j] != 'road': poly([(i, j, 0), (i + .14, j, 0), (i + .14, j + 1, 0), (i, j + 1, 0)], pal['curb'])
                    if i + 1 < N and ground[i + 1][j] != 'road': poly([(i + .86, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i + .86, j + 1, 0)], pal['curb'])
                if rj and not ri:
                    if ground[i][j - 1] != 'road': poly([(i, j, 0), (i + 1, j, 0), (i + 1, j + .14, 0), (i, j + .14, 0)], pal['curb'])
                    if j + 1 < N and ground[i][j + 1] != 'road': poly([(i, j + .86, 0), (i + 1, j + .86, 0), (i + 1, j + 1, 0), (i, j + 1, 0)], pal['curb'])
    for d in decals:
        if d['venue'] == key:
            poly(d['pts'], d['c'] if not is_n else night(d['c'], .4), None if d['op'] >= 1 else d['op'])
    if is_n:
        poly([(a0, b0, 0), (a1 + 1.5, b0, 0), (a1 + 1.5, b1, 0), (a0, b1, 0)], '#fff1b8', .16)
    # cubos da regiao
    sel = [c for c in cubes if i0 - .5 <= c['i'] <= i1 + 1 and j0 - .5 <= c['j'] <= j1 + 1]
    # camera na frente: tira o que fica entre a camera e a fachada
    sel = [c for c in sel if c['venue'] == key or not (c['i'] + c['di'] > a1 + .3 and b0 - 4 <= c['j'] <= b1 + 7)]
    if not is_n:
        out.append('<g opacity=".18" fill="#1c2147">')
        for c in sel:
            if not c['shadow'] or c['di'] < .05 or c['dj'] < .05: continue
            s0, s1 = c['k'] * .5, (c['k'] + c['dk']) * .5
            pp = [PF(c['i'], c['j'] + s0), PF(c['i'] + c['di'], c['j'] + s0), PF(c['i'] + c['di'], c['j'] + c['dj'] + s1), PF(c['i'], c['j'] + c['dj'] + s1)]
            out.append('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pp) + '"/>')
        out.append('</g>')
    sel.sort(key=lambda c: ((c['i'] + c['di'] / 2) + .5 * (c['j'] + c['dj'] / 2) + .71 * (c['k'] + c['dk'] / 2), c['k']))
    wr = random.Random(5)
    for c in sel:
        i, j, k, di, dj, dk = c['i'], c['j'], c['k'], c['di'], c['dj'], c['dk']
        base = c['c']; top = c['top'] or base; cib = c.get('ci') or base
        if is_n:
            t = 0 if c['lit'] else (.3 if c['venue'] == key else .6)
            base, top, cib = night(base, t), night(top, t), night(cib, t)
            if c['glow']: base = top = cib = '#ffd36b'
        Rc = shade(cib, .92) if not c['lit'] else cib
        Lc = shade(base, .74) if not c['lit'] else shade(base, .9)
        if c['flat']: Lc = Rc = base if not c.get('ci') else cib
        poly([(i, j, k + dk), (i + di, j, k + dk), (i + di, j + dj, k + dk), (i, j + dj, k + dk)], top)
        poly([(i + di, j, k + dk), (i + di, j + dj, k + dk), (i + di, j + dj, k), (i + di, j, k)], Rc)
        poly([(i, j + dj, k + dk), (i + di, j + dj, k + dk), (i + di, j + dj, k), (i, j + dj, k)], Lc)
        if c['win']:
            lw_ = is_n and wr.random() < .55
            wc = '#ffd36b' if lw_ else (night('#3d4c68', .5) if is_n else '#45546f')
            poly([(i + 1, j + .28, k + .74), (i + 1, j + .72, k + .74), (i + 1, j + .72, k + .32), (i + 1, j + .28, k + .32)], wc)
            poly([(i + .28, j + 1, k + .74), (i + .72, j + 1, k + .74), (i + .72, j + 1, k + .32), (i + .28, j + 1, k + .32)], wc)
    out.append('</svg>')
    return '\n'.join(out)

if __name__ == '__main__' and len(sys.argv) > 1:
    for k in HULL:
        for m in ('dia', 'noite'):
            open(f'{sys.argv[1]}/frente-{k}-{m}.svg', 'w').write(hero_svg(k, m))
