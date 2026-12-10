"""Maquete 3D suave (estilo Pokemon GO / Monument Valley) de Lajes/RN.
Mesma geometria/projecao do gen_map2 (hulls e ancoras iguais), mas renderizada com
arcos curvos de verdade, copas redondas, telhados de duas aguas, sombras suaves e luz de cor."""
import os, sys, json, math, random
os.environ['JL_SOFT'] = '1'
sys.path.insert(0, os.path.dirname(__file__))
import gen_map2 as G
from gen_map2 import P, mix, shade, N, W, H, CX, OY, TW2, TH2, HH

LV = (.55, -.35, .75)
_l = math.sqrt(sum(v * v for v in LV)); LV = tuple(v / _l for v in LV)
SHADOW_C = '#3a3f78'

DAY = dict(sand='#f1e4bf', sand2='#ecdcb2', grass='#bfdc8f', grass2='#b2d382',
           road='#8d92a6', curb='#f4efe3', dash='#ffe08a', zebra='#faf8f2',
           side_i='#c9a276', side_j='#aa8460', side2_i='#a9825d', side2_j='#8c6a4a',
           field_a='#5dbf63', field_b='#6acb71', paved='#ebe4d6', plaza='#f2e9d4', yard='#eddcad')
NBL = '#131a42'

def nt(c, t=.62):
    return mix(c, NBL, t)

def tint(c, f):
    if f < 1:
        return mix(c, SHADOW_C, min(.7, (1 - f) * 1.15))
    return mix(c, '#ffffff', min(.5, (f - 1) * 1.6))

def fshade(n):
    ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1
    d = (n[0] * LV[0] + n[1] * LV[1] + n[2] * LV[2]) / ln
    return max(.74, min(1.08, .62 + .38 * d / .755))

def render(mode, cubes_l, roofs_l, blobs_l, archs_l, decals_l, ground_on=True, sky=True, cx=CX, oy=OY, w=W, h=H,
           scale=1.0, shadows=True, base=None, glow_extra=True, gray=False):
    global SHADOW_C
    is_n = mode == 'noite'
    SHADOW_C = ('#0c101c' if is_n else '#7b8190') if gray else '#3a3f78'
    pal = {k: (nt(v, .6) if is_n else v) for k, v in DAY.items()}
    if gray:
        LAND, ROAD, PARK = ('#262c3d', '#363e55', '#2a3144') if is_n else ('#dde0e6', '#f6f7f9', '#d2d7dd')
        pal.update(sand=LAND, sand2=LAND, grass=PARK, grass2=PARK, road=ROAD, curb=ROAD, dash=ROAD, zebra=ROAD,
                   paved=LAND, plaza=LAND, yard=LAND, field_a=nt('#5dbf63', .35) if is_n else '#5dbf63', field_b=nt('#6acb71', .35) if is_n else '#6acb71')
        BG = '#141926' if is_n else '#eceef2'
    defs = []
    grads = {}
    out = []

    def PP(i, j, k=0.0):
        x, y = P(i, j, k, cx, oy)
        return x * scale, y * scale

    def pts_s(pts3):
        return ' '.join('%.1f,%.1f' % PP(*p) for p in pts3)

    def onscreen(pts):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return not (max(xs) < -4 or min(xs) > w + 4 or max(ys) < -4 or min(ys) > h + 4)

    def poly(pts3, fill, op=None, sw=.5):
        pp = [PP(*p) for p in pts3]
        if not onscreen(pp):
            return
        s = ' '.join('%.1f,%.1f' % p for p in pp)
        if op is None:
            out.append(f'<polygon points="{s}" fill="{fill}" stroke="{fill}" stroke-width="{sw}" stroke-linejoin="round"/>')
        else:
            out.append(f'<polygon points="{s}" fill="{fill}" opacity="{op}"/>')

    def grad(col):
        if col not in grads:
            gid = 'g' + col[1:]
            grads[col] = gid
            defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{mix(col, "#2f3466", .17)}"/></linearGradient>')
        return f'url(#{grads[col]})'

    def poly_g(pts3, col, sw):
        pp = [PP(*p) for p in pts3]
        if not onscreen(pp):
            return
        s = ' '.join('%.1f,%.1f' % p for p in pp)
        out.append(f'<polygon points="{s}" fill="{grad(col)}" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"/>')

    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">')
    out.append('@@DEFS@@')

    # ------------------------------------------------------------------ ceu
    if gray and sky:
        out.append(f'<rect width="{w}" height="{h}" fill="{BG}"/>')
    elif sky:
        if is_n:
            defs.append('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070c24"/><stop offset=".55" stop-color="#1a2150"/><stop offset="1" stop-color="#3b3768"/></linearGradient>')
        else:
            defs.append('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc7f2"/><stop offset=".5" stop-color="#bfe6fa"/><stop offset="1" stop-color="#fff2d6"/></linearGradient>')
        out.append(f'<rect width="{w}" height="{h}" fill="url(#sky)"/>')
        rr = random.Random(3)
        if is_n:
            for _ in range(90):
                x, y = rr.randrange(0, w), rr.randrange(0, 210)
                s = rr.choice([.8, 1.1, 1.5])
                out.append(f'<circle cx="{x}" cy="{y}" r="{s}" fill="#ffffff" opacity="{rr.choice([.35, .6, .9])}"/>')
            defs.append('<radialGradient id="moon"><stop offset="0" stop-color="#fff8dc" stop-opacity=".55"/><stop offset="1" stop-color="#fff8dc" stop-opacity="0"/></radialGradient>')
            out.append('<circle cx="322" cy="62" r="46" fill="url(#moon)"/><circle cx="322" cy="62" r="15" fill="#fbf6dc"/><circle cx="328" cy="58" r="12.5" fill="#1a2150" opacity=".16"/>')
        else:
            for (cxx, cyy, sc) in [(54, 60, 1.0), (292, 40, .85), (238, 112, .55), (112, 132, .5)]:
                out.append(f'<g fill="#ffffff" opacity=".95"><ellipse cx="{cxx + 32 * sc:.0f}" cy="{cyy + 14 * sc:.0f}" rx="{34 * sc:.0f}" ry="{9 * sc:.0f}"/>'
                           f'<circle cx="{cxx + 22 * sc:.0f}" cy="{cyy + 8 * sc:.0f}" r="{12 * sc:.0f}"/><circle cx="{cxx + 40 * sc:.0f}" cy="{cyy + 4 * sc:.0f}" r="{15 * sc:.0f}"/>'
                           f'<circle cx="{cxx + 54 * sc:.0f}" cy="{cyy + 10 * sc:.0f}" r="{10 * sc:.0f}"/></g>')
        # serras + Pico do Cabugi (silhuetas suaves)
        if is_n:
            far, mid, near, lit_, dk_ = '#2a2f63', '#222858', '#1a2050', '#2d3570', '#171c45'
        else:
            far, mid, near, lit_, dk_ = '#bcd3df', '#a6c3cf', '#8fb5b8', '#b4cfcc', '#789fa6'
        out.append(f'<path d="M-10,196 C20,150 52,134 84,146 C118,134 160,146 206,140 C250,122 292,124 330,142 C360,136 380,146 400,156 L400,260 L-10,260Z" fill="{far}"/>')
        out.append(f'<path d="M-10,226 C26,170 62,150 92,152 C112,150 124,130 131,102 C136,80 140,60 146,44 C149,36 153,36 156,44 C162,60 166,80 172,102 C180,132 196,150 224,154 C262,146 306,152 342,166 C366,162 388,168 400,176 L400,270 L-10,270Z" fill="{mid}"/>')
        out.append(f'<path d="M152,36 C155,38 157,42 158,46 C162,60 166,80 172,102 C180,132 196,150 224,154 L190,190 L152,140Z" fill="{lit_}" opacity=".6"/>')
        out.append(f'<path d="M150,36 C146,38 144,42 143,46 C140,60 136,80 131,102 C124,130 112,150 92,152 L116,190 L150,140Z" fill="{dk_}" opacity=".32"/>')
        out.append(f'<path d="M-10,236 C40,190 96,182 150,198 C210,182 270,184 330,200 C362,192 384,196 400,204 L400,300 L-10,300Z" fill="{near}" opacity=".9"/>')

    # ------------------------------------------------------------------ chao
    if ground_on:
        for t in range(0 if gray else N):
            for (k0, k1, ci_, cj_) in [(-1.4, 0, pal['side_i'], pal['side_j']), (-2.8, -1.4, pal['side2_i'], pal['side2_j'])]:
                poly([(N, t, k1), (N, t + 1, k1), (N, t + 1, k0), (N, t, k0)], ci_)
                poly([(t, N, k1), (t + 1, N, k1), (t + 1, N, k0), (t, N, k0)], cj_)
        rg = random.Random(11)
        for i in range(N):
            for j in range(N):
                g = G.ground[i][j]
                if g == 'grass': c = pal['grass'] if rg.random() < .6 else pal['grass2']
                elif g == 'sand': c = pal['sand'] if rg.random() < .7 else pal['sand2']
                else: c = pal[g]
                poly([(i, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i, j + 1, 0)], c, sw=.7)
        for i in range(0 if gray else N):
            for j in range(N):
                if G.ground[i][j] != 'road': continue
                ri, rj = i in G.ROAD_I, j in G.ROAD_J
                if ri and not rj:
                    if i - 1 >= 0 and G.ground[i - 1][j] != 'road': poly([(i, j, 0), (i + .14, j, 0), (i + .14, j + 1, 0), (i, j + 1, 0)], pal['curb'])
                    if i + 1 < N and G.ground[i + 1][j] != 'road': poly([(i + .86, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i + .86, j + 1, 0)], pal['curb'])
                    if i == G.AVE_I[0]: poly([(17 - .04, j + .3, 0), (17 + .04, j + .3, 0), (17 + .04, j + .7, 0), (17 - .04, j + .7, 0)], pal['dash'])
                    if (j + 1 < N and G.ground[i][j + 1] == 'road' and (j + 1) in G.ROAD_J) or (j - 1 >= 0 and (j - 1) in G.ROAD_J):
                        for z in range(4):
                            a = i + .2 + z * .17
                            jj = j + .62 if (j + 1) in G.ROAD_J else j + .08
                            poly([(a, jj, 0), (a + .09, jj, 0), (a + .09, jj + .3, 0), (a, jj + .3, 0)], pal['zebra'])
                if rj and not ri:
                    if j - 1 >= 0 and G.ground[i][j - 1] != 'road': poly([(i, j, 0), (i + 1, j, 0), (i + 1, j + .14, 0), (i, j + .14, 0)], pal['curb'])
                    if j + 1 < N and G.ground[i][j + 1] != 'road': poly([(i, j + .86, 0), (i + 1, j + .86, 0), (i + 1, j + 1, 0), (i, j + 1, 0)], pal['curb'])
                    if j == G.AVE_J[0]: poly([(i + .3, 18 - .04, 0), (i + .7, 18 - .04, 0), (i + .7, 18 + .04, 0), (i + .3, 18 + .04, 0)], pal['dash'])
    if base:
        a0, a1, b0, b1, ctop = base
        poly([(a1, b0, 0), (a1, b1, 0), (a1, b1, -.35), (a1, b0, -.35)], '#d8cfbf')
        poly([(a0, b1, 0), (a1, b1, 0), (a1, b1, -.35), (a0, b1, -.35)], '#bfb5a2')
        poly([(a0, b0, 0), (a1, b0, 0), (a1, b1, 0), (a0, b1, 0)], ctop)
    for d in decals_l:
        if gray and not d['venue']:
            continue
        c = d['c'] if not is_n else nt(d['c'], .4)
        poly(d['pts'], c, None if d['op'] >= 1 else d['op'])

    if gray and ground_on:
        defs.append(f'<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>')
        defs.append(f'<linearGradient id="fb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>')
        out.append(f'<rect x="0" y="0" width="{w}" height="{270 * scale:.0f}" fill="url(#ft)"/>')
        out.append(f'<rect x="0" y="{(h - 190 * scale):.0f}" width="{w}" height="{190 * scale:.0f}" fill="url(#fb)"/>')

    # ------------------------------------------------------------------ sombras / luz
    if not is_n and shadows:
        defs.append('<filter id="sb" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="1.5"/></filter>')
        out.append(f'<g opacity="{.16 if gray else .30}" fill="#2c3260" filter="url(#sb)">')
        for c in cubes_l:
            if not c['shadow'] or c['di'] < .05 or c['dj'] < .05: continue
            k0, k1 = c['k'], c['k'] + c['dk']
            s0, s1 = k0 * .5, k1 * .5
            i, j, di, dj = c['i'], c['j'], c['di'], c['dj']
            pp = [PP(*p) for p in [(i, j + s0, 0), (i + di, j + s0, 0), (i + di, j + dj + s1, 0), (i, j + dj + s1, 0)]]
            if onscreen(pp):
                out.append('<polygon points="' + ' '.join('%.1f,%.1f' % p for p in pp) + '"/>')
        for b in blobs_l:
            x, y = PP(b['x'] + b['z'] * .35, b['y'] + b['z'] * .5, 0)
            out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{b["r"] * 20 * scale:.1f}" ry="{b["r"] * 10 * scale:.1f}"/>')
        for a in archs_l:
            sh = arch_shadow(a)
            if sh:
                out.append('<polygon points="' + pts_s(sh) + '"/>')
        out.append('</g>')
    elif is_n and ground_on and not gray:
        defs.append('<radialGradient id="lg"><stop offset="0" stop-color="#ffd98a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>')
        defs.append('<radialGradient id="pool"><stop offset="0" stop-color="#fff0b8" stop-opacity=".42"/><stop offset=".6" stop-color="#fff0b8" stop-opacity=".16"/><stop offset="1" stop-color="#fff0b8" stop-opacity="0"/></radialGradient>')
        for (i, j) in G.lamps:
            x, y = PP(i + .5, j + .5, 0)
            out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{30 * scale:.1f}" ry="{15 * scale:.1f}" fill="url(#lg)"/>')
    if is_n:
        defs.append('<radialGradient id="pool"><stop offset="0" stop-color="#fff0b8" stop-opacity=".42"/><stop offset=".6" stop-color="#fff0b8" stop-opacity=".16"/><stop offset="1" stop-color="#fff0b8" stop-opacity="0"/></radialGradient>') if gray else None
        for (fi, fj, fh, ti, tj) in G.floods:
            x, y = PP(ti, tj, 0)
            R = 2.6
            out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{22.6 * R * scale:.1f}" ry="{11.3 * R * scale:.1f}" fill="url(#pool)"/>')
            hx, hy = PP(fi, fj, fh)
            a = PP(ti - 1.0, tj + 1.0, 0); b = PP(ti + 1.0, tj - 1.0, 0)
            out.append(f'<polygon opacity=".09" fill="#fff4c9" points="{hx:.1f},{hy:.1f} {a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f}"/>')

    # ------------------------------------------------------------------ objetos
    objs = []
    if gray:
        roofs_l = []
        blobs_l = [b for b in blobs_l if b['venue']]
    for c in cubes_l:
        objs.append(((c['i'] + c['di'] / 2) + (c['j'] + c['dj'] / 2) + (c['k'] + c['dk'] / 2), c['k'], 'c', c))
    for r in roofs_l:
        objs.append((r['i'] + r['j'] + 1 + r['k'] + .25, r['k'], 'r', r))
    for b in blobs_l:
        objs.append((b['x'] + b['y'] + b['z'], b['z'], 'b', b))
    for a in archs_l:
        ci_, cj_ = arch_center(a)
        depth = ci_ + cj_ + a['wallH'] + a['archH'] * .5
        depth += (.4 if a['shell'] else 0) + a.get('depth_offset', 0)
        objs.append((depth, 0, 'a', a))
    if is_n and ground_on and not gray:
        for (i, j) in G.lamps:
            objs.append((i + j + 1.9, 0, 'l', (i, j)))
    objs.sort(key=lambda o: (o[0], o[1]))

    solid = set()
    for c in cubes_l:
        if (c['di'], c['dj'], c['dk']) == (1, 1, 1) and float(c['i']).is_integer() and float(c['j']).is_integer():
            solid.add((c['i'], c['j'], c['k']))
    wr = random.Random(5)
    defs.append('<radialGradient id="wg"><stop offset="0" stop-color="#ffd98a" stop-opacity=".7"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>')

    def facec(c, key, lit_=False, venue=None):
        col = c if isinstance(c, str) else c
        return col

    def paint_cube(c):
        i, j, k, di, dj, dk = c['i'], c['j'], c['k'], c['di'], c['dj'], c['dk']
        base_ = c['c']; top_ = c['top'] or base_
        if gray and not c['venue']:
            if min(di, dj) < .3 or dk < .12:
                return
            hv = ((int(i) * 7 + int(j) * 13 + int(k) * 5) % 5) * .012
            if is_n:
                base_, top_ = mix('#323847', '#4c5368', hv * 3), mix('#434a5d', '#5d667d', hv * 3)
            else:
                base_, top_ = mix('#cfd3da', '#ffffff', hv * 2), mix('#e6e9ee', '#ffffff', hv * 3 + .2)
            c = dict(c, c=base_, top=top_, ci=None, cj=None, win=None, lit=False, flat=False, glow=False)
        ri_ = c.get('ci') or base_       # cor da face +i
        rj_ = c.get('cj') or base_       # cor da face +j
        if is_n:
            t = 0 if c['lit'] else (.36 if c['venue'] else .6)
            base_, top_, ri_, rj_ = nt(base_, t), nt(top_, t), nt(ri_, t), nt(rj_, t)
            if c['glow']:
                base_ = top_ = ri_ = rj_ = '#ffd98a'
        if c['lit']:
            cT, cR, cL = top_, ri_, shade(rj_, .92)
        elif c['flat']:
            cT = cR = cL = base_ if not c.get('ci') else ri_
        else:
            cT = tint(top_, 1.03); cR = tint(ri_, .92); cL = tint(rj_, .76)
        unit = (di, dj, dk) == (1, 1, 1)
        big = dk >= .55 and min(di, dj) >= .3 and not c['flat']
        sw = 1.5 if big else .55
        tall = dk >= .9 and not c['flat'] and not c['lit']
        if not (unit and (i, j, k + 1) in solid):
            poly([(i, j, k + dk), (i + di, j, k + dk), (i + di, j + dj, k + dk), (i, j + dj, k + dk)], cT, sw=sw)
        if not (unit and (i + 1, j, k) in solid):
            f = [(i + di, j, k + dk), (i + di, j + dj, k + dk), (i + di, j + dj, k), (i + di, j, k)]
            poly_g(f, cR, sw) if tall else poly(f, cR, sw=sw)
        if not (unit and (i, j + 1, k) in solid):
            f = [(i, j + dj, k + dk), (i + di, j + dj, k + dk), (i + di, j + dj, k), (i, j + dj, k)]
            poly_g(f, cL, sw) if tall else poly(f, cL, sw=sw)
        if c['win']:
            for face in ('i', 'j'):
                if face == 'i' and (i + 1, j, k) in solid: continue
                if face == 'j' and (i, j + 1, k) in solid: continue
                lw_ = is_n and wr.random() < .55
                wc = '#ffd98a' if lw_ else (nt('#4a5a7e', .5) if is_n else '#58698c')
                if c['win'] == 'house' and k == 0 and wr.random() < .5:
                    if face == 'j':
                        poly([(i + .15, j + 1, k + .7), (i + .42, j + 1, k + .7), (i + .42, j + 1, k), (i + .15, j + 1, k)], shade(base_, .5) if not is_n else wc, sw=.3)
                        poly([(i + .58, j + 1, k + .7), (i + .86, j + 1, k + .7), (i + .86, j + 1, k + .35), (i + .58, j + 1, k + .35)], wc, sw=.3)
                    else:
                        poly([(i + 1, j + .15, k + .7), (i + 1, j + .42, k + .7), (i + 1, j + .42, k), (i + 1, j + .15, k)], shade(base_, .55) if not is_n else wc, sw=.3)
                        poly([(i + 1, j + .58, k + .7), (i + 1, j + .86, k + .7), (i + 1, j + .86, k + .35), (i + 1, j + .58, k + .35)], wc, sw=.3)
                else:
                    if face == 'j':
                        poly([(i + .28, j + 1, k + .74), (i + .72, j + 1, k + .74), (i + .72, j + 1, k + .32), (i + .28, j + 1, k + .32)], wc, sw=.3)
                    else:
                        poly([(i + 1, j + .28, k + .74), (i + 1, j + .72, k + .74), (i + 1, j + .72, k + .32), (i + 1, j + .28, k + .32)], wc, sw=.3)
                if lw_:
                    x, y = PP(i + (1 if face == 'i' else .5), j + (.5 if face == 'i' else 1), k + .53)
                    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{7 * scale:.1f}" fill="url(#wg)"/>')

    def face3(pts3, col, center, sw=.6, venue=None):
        """Poligono 3D com sombreamento por normal e descarte de costas."""
        p0, p1, p2 = pts3[0], pts3[1], pts3[2]
        u = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]); v = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = (sum(p[0] for p in pts3) / len(pts3), sum(p[1] for p in pts3) / len(pts3), sum(p[2] for p in pts3) / len(pts3))
        if n[0] * (cen[0] - center[0]) + n[1] * (cen[1] - center[1]) + n[2] * (cen[2] - center[2]) < 0:
            n = (-n[0], -n[1], -n[2])
        ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
        if ln < 1e-9 or (n[0] + n[1] + n[2]) / ln < .02:
            return
        c = col
        if is_n:
            c = nt(col, .36 if venue else .6)
        poly(pts3, tint(c, fshade(n)), sw=sw)

    def paint_roof(r):
        i, j, k = r['i'], r['j'], r['k']
        o, rise = .07, .42
        col = r['c']
        cen = (i + .5, j + .5, k - .3)
        if r['ridge'] == 'j':
            m = i + .5
            f = [([(i - o, j - o, k), (i - o, j + 1 + o, k), (m, j + 1 + o, k + rise), (m, j - o, k + rise)]),
                 ([(i + 1 + o, j - o, k), (i + 1 + o, j + 1 + o, k), (m, j + 1 + o, k + rise), (m, j - o, k + rise)]),
                 ([(i - o, j + 1 + o, k), (i + 1 + o, j + 1 + o, k), (m, j + 1 + o, k + rise)])]
        else:
            m = j + .5
            f = [([(i - o, j - o, k), (i + 1 + o, j - o, k), (i + 1 + o, m, k + rise), (i - o, m, k + rise)]),
                 ([(i - o, j + 1 + o, k), (i + 1 + o, j + 1 + o, k), (i + 1 + o, m, k + rise), (i - o, m, k + rise)]),
                 ([(i + 1 + o, j - o, k), (i + 1 + o, j + 1 + o, k), (i + 1 + o, m, k + rise)] if False else [(i + 1 + o, j - o, k), (i + 1 + o, j + 1 + o, k), (i + 1 + o, m, k + rise)])]
        for pf in f:
            face3(pf, col, cen, sw=.9)

    def paint_blob(b):
        x, y = PP(b['x'], b['y'], b['z'])
        r = b['r'] * 21 * scale
        c = b['c'] if not is_n else nt(b['c'], .36 if b['venue'] else .6)
        key = 'b' + c[1:]
        if key not in grads:
            grads[key] = key
            defs.append(f'<radialGradient id="{key}" cx=".38" cy=".3" r=".78"><stop offset="0" stop-color="{mix(c, "#ffffff", .32)}"/><stop offset=".55" stop-color="{c}"/><stop offset="1" stop-color="{mix(c, "#2f3466", .32)}"/></radialGradient>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{key})"/>')

    for (_, _, kind, o) in objs:
        if kind == 'c': paint_cube(o)
        elif kind == 'r': paint_roof(o)
        elif kind == 'b': paint_blob(o)
        elif kind == 'a': paint_arch(o, face3, out, PP, pts_s, is_n, nt, tint, poly)
        elif kind == 'l':
            i, j = o
            poly([(i + .46, j + .46, 0), (i + .54, j + .46, 0), (i + .54, j + .54, 1.7), (i + .46, j + .54, 1.7)], '#6c7594')
            x, y = PP(i + .5, j + .5, 1.8)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{12 * scale:.1f}" fill="url(#lg)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{2.6 * scale:.1f}" fill="#fff2c4"/>')
    out.append('</svg>')
    s = '\n'.join(out).replace('@@DEFS@@', '<defs>' + ''.join(defs) + '</defs>')
    return s


# ---------------------------------------------------------------------- arcos
def _w(a, u, v):
    t = a['TR']
    if t:
        u, v = t[0] + v - t[1], t[1] + u - t[0]
    oi, oj = a['offset']
    return u + oi, v + oj

def arch_center(a):
    return _w(a, (a['i0'] + a['i1'] + 1) / 2, (a['j0'] + a['j1']) / 2)

def _hprof(a, jj):
    x = 2 * ((jj - a['j0']) / (a['j1'] - a['j0']) - .5)
    return a['archH'] * math.sqrt(max(0.0, 1 - x * x))

def arch_shadow(a):
    i0, i1, j0, j1 = a['i0'], a['i1'] + 1, a['j0'], a['j1']
    pts = []
    for (u, v) in [(i0, j0), (i1, j0), (i1, j1 + a['wallH'] * .5 + a['archH'] * .25), (i0, j1 + a['wallH'] * .5 + a['archH'] * .25)]:
        wi, wj = _w(a, u, v)
        pts.append((wi, wj, 0))
    return None if a['shell'] else pts

def paint_arch(a, face3, out, PP, pts_s, is_n, nt, tint, poly):
    i0, i1, j0, j1 = a['i0'], a['i1'] + 1, a['j0'], a['j1']
    wh, ah = a['wallH'], a['archH']
    key = a['key']
    ci_, cj_ = arch_center(a)
    cen = (ci_, cj_, 0)

    def W3(u, v, k):
        wi, wj = _w(a, u, v)
        return (wi, wj, k)
    n = max(10, int(round((j1 - j0) * 7)))
    js = [j0 + (j1 - j0) * q / n for q in range(n + 1)]
    prof = [wh + _hprof(a, jj) for jj in js]
    # lateral (+j local) e frente (+i local)
    if not a['shell']:
        wall = a['wall']; gab = a['gable']
        face3([W3(i0, j1, 0), W3(i1, j1, 0), W3(i1, j1, wh), W3(i0, j1, wh)], wall, cen, sw=1.2, venue=key)
        front = [W3(i1, j0, 0), W3(i1, j1, 0), W3(i1, j1, wh)] + [W3(i1, js[q], prof[q]) for q in range(n, -1, -1)] + [W3(i1, j0, wh)]
        face3(front, gab, cen, sw=1.2, venue=key)
    # superficie do arco, em tiras
    strips = []
    for q in range(n):
        ja, jb = js[q], js[q + 1]
        pf = [W3(i0, ja, prof[q]), W3(i1, ja, prof[q]), W3(i1, jb, prof[q + 1]), W3(i0, jb, prof[q + 1])]
        strips.append((q, pf))
    strips.sort(key=lambda t: _w(a, 0, js[t[0]])[0] + _w(a, 0, js[t[0]])[1])
    for (q, pf) in strips:
        face3(pf, a['roofTop'] if q % 2 == 0 or True else a['roof'], cen, sw=.55, venue=key)
    # costelas
    if a.get('ribs'):
        rc = a['ribs'] if not is_n else nt(a['ribs'], .36)
        for ii in range(math.floor(i0) + 1, math.ceil(i1)):
            pts = [W3(ii, js[q], prof[q] + .02) for q in range(n + 1)]
            out.append(f'<polyline points="{pts_s(pts)}" fill="none" stroke="{rc}" stroke-width="1.1" stroke-linejoin="round" opacity=".7"/>')
    # aro (trelica) na borda frontal + espessura da casca
    rim = a.get('gable') if a['shell'] else mix(a['gable'], '#10163a', .55)
    rimc = rim if not is_n else nt(rim, .36)
    thick = .24 if a['shell'] else .14
    band = [W3(i1, js[q], prof[q]) for q in range(n + 1)] + [W3(i1, js[q], prof[q] - thick) for q in range(n, -1, -1)]
    if a['shell']:
        face3(band, rim, cen, sw=.8, venue=key)
        # borda lateral da casca (j1)
        face3([W3(i0, j1, wh), W3(i1, j1, wh), W3(i1, j1, wh - thick), W3(i0, j1, wh - thick)], rim, cen, sw=.6, venue=key)
    else:
        pts = [W3(i1, js[q], prof[q]) for q in range(n + 1)]
        out.append(f'<polyline points="{pts_s(pts)}" fill="none" stroke="{rimc}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')


def thumb(key, mode='dia'):
    a0, a1, b0, b1 = G.venue_bounds[key]
    cl = [c for c in G.cubes if c['venue'] == key]
    dl = [d for d in G.decals if d['venue'] == key]
    bl = [b for b in G.blobs if b['venue'] == key]
    al = [a for a in G.archs if a['key'] == key]
    ctop = '#5dbf63' if key == 'estadio' else ('#f2e9d4' if key == 'quadra' else '#ece5d7')
    ci, cj = (a0 + a1) / 2, (b0 + b1) / 2
    x0, y0 = P(ci, cj, 1.4)
    sc = 1.0 if key == 'estadio' else 1.15
    cxx = 120 / sc - (x0 - CX); oyy = 112 / sc - (y0 - OY)
    return render(mode, cl, [], bl, al, dl, ground_on=False, sky=False, cx=cxx, oy=oyy, w=240, h=200, scale=sc, shadows=False, base=(a0, a1, b0, b1, ctop))


if __name__ == '__main__':
    outdir = sys.argv[1]
    for m in ('dia', 'noite'):
        open(f'{outdir}/mapa-{m}.svg', 'w').write(render(m, G.cubes, G.roofs, G.blobs, G.archs, G.decals))
    if os.environ.get('JL_GRAY'):
        for m in ('dia', 'noite'):
            open(f'{outdir}/mapa-{m}.svg', 'w').write(render(m, G.cubes, G.roofs, G.blobs, G.archs, G.decals, gray=True))
    for k in G.venue_bounds:
        open(f'{outdir}/local-{k}.svg', 'w').write(thumb(k))
    print(json.dumps({'anchors': {k: [round(v[0]), round(v[1])] for k, v in G.anchors.items()}, 'hulls': G.hulls()}))
