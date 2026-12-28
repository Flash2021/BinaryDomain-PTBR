"""Alfabetos com as letras ORIGINAIS das texturas do Binary Domain (fidelidade de fonte).
Saída: ferramentas/alfabetos/<nome>/ + folha de conferência. Uso: alfabetos_bd.py [nome] [pasta_previa]"""
import os, sys
import numpy as np
from PIL import Image
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F)
sys.path.insert(0, F)
import alfabeto as A
from alfabeto import H0, TOPO, BAIXO

def img(t): return np.asarray(Image.open(os.path.join(R, 'trabalho', '2d', t + '.orig.png')).convert('RGBA'))
def amostra(t, box, texto, chave, fecha=None, gira=None, sub=None, **kw):
    x0, y0, x1, y1 = box
    I = img(t)[y0:y1, x0:x1].copy()
    if gira:
        # texto em ângulo: desgira o recorte (sub = caixa da linha no recorte já desgirado)
        R_ = Image.fromarray(I, 'RGBA').rotate(gira, resample=Image.BICUBIC, expand=True)
        if sub: R_ = R_.crop(sub)
        I = np.asarray(R_).copy()
    if fecha:
        # letra com textura granulada / linhas: fecha os buracos para extrair a forma cheia
        from scipy import ndimage
        a = I[..., 3].astype(np.float32); fy, fx = fecha
        a = ndimage.grey_closing(a, size=(fy, fx))
        I[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    if chave == 'norm': m = float(I[..., 3].max()); chave = f'expr=np.clip((a-{0.35*m:.1f})/{0.45*m:.1f},0,1)'
    return A.extrai(I, texto, chave, depura=os.path.join(PREV, 'depura.png'), **kw)
ALFA = 'expr=np.clip((a-110)/110,0,1)'
PREV = sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'trabalho', 'alfabetos')
os.makedirs(PREV, exist_ok=True)

def monta_larga():
    """fonte larga quadrada (tipo Eurostile Extended), peso regular, texto branco com brilho"""
    alf = A.Alfabeto('larga')
    T = 'net_round_start_end_e/2d_round_start_end'
    alf.adiciona(amostra(T, (60, 60, 380, 92), 'MATCH START', ALFA, k=0), 'MATCH START', sx=1)
    alf.adiciona(amostra(T, (60, 94, 380, 124), 'SUDDEN DEATH', ALFA, k=0), 'SUDDEN DEATH', sx=1)
    alf.adiciona(amostra(T, (60, 0, 380, 30), 'ROUND START', ALFA, k=0), 'ROUND START', sx=1)
    alf.adiciona(amostra(T, (60, 190, 380, 223), 'AREA COMPLETE', ALFA, k=0), 'AREA COMPLETE', sx=1)
    alf.adiciona(amostra(T, (20, 224, 380, 254), 'DEFENSE OFFENSE', ALFA, k=0), 'DEFENSE OFFENSE', sx=1)
    # algarismos: coluna da direita da mesma textura (0..6 um por linha, 789 na última) -> uma tira só
    I = img(T); faixas = [I[i * 32:i * 32 + 32, 455:512] for i in range(7)] + [I[224:256, 420:512]]
    esp_ = np.zeros((32, 12, 4), np.uint8)
    tira = np.concatenate(sum([[f, esp_] for f in faixas], []), 1)
    alf.adiciona(A.extrai(tira, '0123456789', ALFA, k=0), 'algarismos', sx=1)
    deriva(alf)
    # v minúsculo: o V na altura de x (0,7 da maiúscula, como no "Lv." do jogo)
    Vg = alf.g['V']; xh = int(H0 * 0.7)
    vv = np.zeros_like(Vg); sm = np.asarray(Image.fromarray(Vg[TOPO:TOPO + H0], 'F').resize((int(Vg.shape[1] * 0.85), xh), Image.BILINEAR))
    vv = np.zeros((Vg.shape[0], sm.shape[1]), np.float32); vv[TOPO + H0 - xh:TOPO + H0] = sm
    alf.g['v'] = vv; alf.fontes['v'] = 'V na altura de x'
    alf.gap = 3.5 / 18 * H0; alf.espaco = 7.5 / 18 * H0     # medidos no original (vão 3–4 px, espaço ~14,5 px com cap 18)
    return alf

def monta_cond_negrito():
    """condensada negrito com textura granulada (títulos de capítulo, SHOPPING/UPGRADE)"""
    alf = A.Alfabeto('cond_negrito')
    for t, box, txt, fe in (('event_C6_1670_DESTINY/2d_chapter06', (172, 70, 322, 108), 'CHAPTER 6', (2, 2)),
                            ('event_C6_1670_DESTINY/2d_chapter06', (44, 580, 406, 633), 'ENYING ESTINY', (3, 3)),
                            ('event_C2_0280_REFUGE/2d_chapter02', (28, 152, 460, 210), 'YEARN FOR REFUGE', (3, 3)),
                            ('event_C1_0020_Chap1/2d_chapter01', (26, 876, 312, 927), 'HIT AND RUN', (3, 3)),
                            ('event_C5_1270_IROBOT/2d_chapter05', (4, 972, 488, 1021), 'INTELLIGENT ARTIFICE', (4, 2))):
        alf.adiciona(amostra(t, box, txt, 'norm', fecha=fe, k=0), txt, sx=1)
    # A: o do HIT AND RUN (o do CHAPTER 6 vem com borrão no pé esquerdo)
    Ag = alf.g['A']; base_ = Ag[TOPO + H0 - 3]; xs_ = np.where(base_ > 0.5)[0]
    cx = (xs_[0] + xs_[-1] + 1) / 2.0                         # eixo = meio entre as pontas dos pés
    w2 = int(np.ceil(max(cx, Ag.shape[1] - cx))); Wn = 2 * w2
    Ag2 = np.zeros((Ag.shape[0], Wn), np.float32); off = int(round(w2 - cx)); Ag2[:, off:off + Ag.shape[1]] = Ag
    Ag2[:, :w2] = Ag2[:, ::-1][:, :w2]                        # metade esquerda = espelho da direita (o A é simétrico)
    alf.g['A'] = A.apara(Ag2); alf.fontes['A'] = 'CHAPTER 6 (metade direita espelhada)'
    # limpa restos de brilho/grão das amostras: valores fracos e pedaços soltos fora da letra
    from scipy import ndimage
    for ch in list(alf.g):
        gg = alf.g[ch]; gg = np.clip((gg - 0.2) / 0.8, 0, 1)
        lab, n = ndimage.label(gg > 0.3)
        if n > 1:
            ar = ndimage.sum(np.ones_like(gg), lab, range(1, n + 1)); keep = np.isin(lab, 1 + np.where(ar >= 0.08 * ar.max())[0])
            gg = gg * ndimage.binary_dilation(keep, iterations=2)
        alf.g[ch] = gg.astype(np.float32)
    # algarismos: o "CHAPTER N" de cada textura de capítulo
    for t, box, txt, fe in (('event_C1_0020_Chap1/2d_chapter01', (12, 18, 162, 58), 'CHAPTER 1', (3, 3)),
                            ('event_C2_0280_REFUGE/2d_chapter02', (28, 30, 180, 68), 'CHAPTER 2', (3, 3)),
                            ('event_C3_0670_GROUND/2d_chapter03', (211, 421, 364, 451), 'CHAPTER 3', (3, 2)),
                            ('chapter04/2d_chapter04', (290, 8, 460, 38), 'CHAPTER 4', (3, 2)),
                            ('event_C5_1270_IROBOT/2d_chapter05', (175, 255, 322, 287), 'CHAPTER 5', (3, 2))):
        alf.adiciona(amostra(t, box, txt, 'norm', fecha=fe, k=0), txt, so=txt[-1], sx=1)
    deriva(alf)
    g = alf.g; hw, hx = haste(alf)
    # M: hastes do N + diagonais do N espelhadas se encontrando embaixo (como no M condensado da fonte)
    if 'N' in g and 'M' not in g:
        N = g['N']; w = N.shape[1]; Wm = int(w * 1.3)
        inner = N[TOPO + int(H0 * .3):TOPO + int(H0 * .7), hw + 1:w - hw - 1]
        t = np.median([max(e - s_ for s_, e in runs(inner[y])) for y in range(inner.shape[0]) if runs(inner[y])]) * 0.9
        M = np.zeros((N.shape[0], Wm), np.float32); M[TOPO:TOPO + H0, :hw] = 1; M[TOPO:TOPO + H0, Wm - hw:] = 1
        fundo = TOPO + H0 * 0.78
        d1 = A.poligono(M.shape, [(0, TOPO), (t * 1.1, TOPO), (Wm / 2 + t / 2, fundo), (Wm / 2 - t / 2, fundo)])
        M = np.maximum(M, np.maximum(d1, d1[:, ::-1])); alf.g['M'] = A.apara(M); alf.fontes['M'] = 'hastes + diagonais do N'
    if 'Ú' not in g or 'Í' not in g: A.acentua(alf, 'ÁÀÂÃÉÊÍÓÔÕÚÇ', trc=hw, esp=0.9, folga=0.1)
    alf.gap = 3 / 43 * H0; alf.espaco = 12 / 43 * H0      # medidos em HIT AND RUN (vão ~3 px, espaço ~12 px com cap 43)
    return alf

def monta_sans_new():
    """sans regular do selo NEW da loja (texto escuro sobre a estrela ciano): N E W originais; O e V dos traços dela"""
    alf = A.Alfabeto('sans_new')
    chave = 'expr=np.clip((180-g)/120,0,1)*(a>128)'
    alf.adiciona(amostra('shop_e/2d_shop_e', (122, 419, 184, 444), 'NEW', chave, k=0), 'NEW', sx=1)
    g = alf.g; N = g['N']
    r = runs(N[TOPO + H0 // 2]); t = r[0][1] - r[0][0]          # grossura da haste do N
    W = g['W']; xs = np.where(W.max(0) > 0.5)[0]; w = xs[-1] - xs[0] + 1
    hv = int(round((w + t) / 4)); esq = W[:, xs[0]:xs[0] + hv]                # metade esquerda do 1º "V" do W
    V = A.apara(np.concatenate([esq, esq[:, ::-1]], 1)); g['V'] = V; alf.fontes['V'] = 'metade do W espelhada'
    wo = int(N.shape[1] * 1.12); yy, xx = np.mgrid[0:N.shape[0], 0:wo].astype(np.float32)
    cy, cx = TOPO + H0 / 2 - 0.5, wo / 2 - 0.5; ry, rx = H0 / 2 + 0.3, wo / 2
    def eli(ry_, rx_): return np.clip((1 - np.sqrt(((yy - cy) / ry_) ** 2 + ((xx - cx) / rx_) ** 2)) * min(ry_, rx_) + 0.5, 0, 1)
    g['O'] = A.apara(np.clip(eli(ry, rx) - eli(ry - t * 0.95, rx - t * 1.05), 0, 1)); alf.fontes['O'] = 'anel na grossura da haste do N'
    return alf

def runs(col):
    d = np.diff(np.r_[0, (col > 0.5).astype(np.int8), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def haste(alf):
    """largura real da haste vertical (coluna esquerda do E/H)"""
    E = alf.g['H'] if 'H' in alf.g else alf.g['E']
    r = runs(E[TOPO + H0 // 4]); return r[0][1] - r[0][0], r[0][0]

def barras(alf):
    """faixas y das barras horizontais do E (cima, meio, baixo)"""
    E = alf.g['E']; x = E.shape[1] - int(E.shape[1] * 0.25)
    r = runs(E[:, x])
    if len(r) < 3:       # E miúdo/borrado: procura uma coluna com as 3 barras
        for x2 in range(E.shape[1] - 2, E.shape[1] // 3, -1):
            r2 = runs(E[:, x2])
            if len(r2) == 3: return r2
    return r

def deriva(alf):
    """letras que não existem nas amostras, montadas com pedaços das letras da própria fonte"""
    g = alf.g; F_ = alf.fontes
    hw, hx = haste(alf); br = barras(alf); hb = br[0][1] - br[0][0]   # grossura da barra horizontal
    def put(ch, m, orig):
        if ch not in g: g[ch] = A.apara(m).astype(np.float32); F_[ch] = orig
    # P: o B sem o bojo de baixo (fica a haste)
    if 'B' in g and 'P' not in g:
        Bg = g['B'].copy(); m1 = br[1][1] if len(br) > 2 else TOPO + H0 // 2 + hb // 2
        Bg[m1:, hx + hw:] = 0; put('P', Bg, 'B sem o bojo de baixo')
    # L: o E só com a haste e a barra de baixo
    if 'E' in g and 'L' not in g:
        Eg = g['E'].copy(); Eg[:(br[-1][0] if len(br) > 2 else TOPO + H0 - hb), hx + hw:] = 0; put('L', Eg, 'E sem barras de cima/meio')
    # I: a haste do H
    if 'H' in g:
        H = g['H']; put('I', H[:, hx:hx + hw].copy(), 'haste do H')
    # W: o M de cabeça para baixo (na fonte, M = hastes retas + V no meio; W = hastes + Λ)
    if 'M' in g:
        M = g['M']; Wg = np.zeros_like(M); Wg[TOPO:TOPO + H0] = M[TOPO:TOPO + H0][::-1]; put('W', Wg, 'M invertido')
    # V: o A invertido sem a barra
    # G: C + perna direita de baixo subindo até o meio + barrinha para dentro
    if 'C' in g and 'E' in g and 'G' not in g:
        C = g['C'].copy(); w = C.shape[1]
        xr = w - hw
        Gg = C.copy(); mid0, mid1 = br[1]
        Gg[mid0:TOPO + H0 - hw, xr:] = 1.0                       # perna direita (meio até a base)
        Gg[mid0:mid0 + hb, int(w * 0.52):w] = 1.0                 # barrinha do meio para dentro
        # cantos arredondados de baixo à direita copiados do canto do C (de cima, espelhado na vertical)
        put('G', Gg, 'C + perna e barra (do E)')
    # B: bojo do P em cima + o mesmo bojo espelhado embaixo (barra do meio = barra do P)
    if 'P' in g and 'B' not in g:
        P = g['P']; c = P[:, hx + hw + 2]; rr = runs(c[TOPO - 5:TOPO + H0 + 5])
        if len(rr) < 2: c = P[:, P.shape[1] // 2]; rr = runs(c[TOPO - 5:TOPO + H0 + 5])
        pm = TOPO - 5 + rr[1][1]   # fim da barra do P
        mid = TOPO + H0 // 2; hbar = rr[1][1] - rr[1][0]
        B = np.zeros_like(P)
        top = P[TOPO:pm]                                   # bojo de cima até o fim da barra
        sc = (mid + hbar // 2 - TOPO) / top.shape[0]
        t2 = np.asarray(Image.fromarray(top, 'F').resize((P.shape[1], mid + hbar // 2 - TOPO), Image.BILINEAR))
        B[TOPO:mid + hbar // 2] = t2
        B[TOPO + H0 - t2.shape[0]:TOPO + H0] = np.maximum(B[TOPO + H0 - t2.shape[0]:TOPO + H0], t2[::-1])
        B[TOPO:TOPO + H0, :hx + hw] = np.maximum(B[TOPO:TOPO + H0, :hx + hw], P[TOPO:TOPO + H0, :hx + hw])
        put('B', B, 'bojo do P + espelho')
    # X: diagonais do N cruzadas
    if 'N' in g:
        N = g['N']; w = N.shape[1]
        inner = N[TOPO + int(H0 * .25):TOPO + int(H0 * .75), hw + 2:w - hw - 2]
        esp = np.median([max(e - s_ for s_, e in runs(inner[y])) for y in range(inner.shape[0]) if runs(inner[y])])
        t = esp * 0.95 if np.isfinite(esp) else hw * 1.1; Wx = int(w * 0.95)
        d1 = A.poligono((N.shape[0], Wx), [(0, TOPO), (t, TOPO), (Wx, TOPO + H0), (Wx - t, TOPO + H0)])
        put('X', np.maximum(d1, d1[:, ::-1]), 'diagonal do N cruzada')
        Wv = int(w * 1.05); tv = t * 1.1
        put('V', np.maximum(A.poligono((N.shape[0], Wv), [(0, TOPO), (tv, TOPO), (Wv / 2 + tv / 2, TOPO + H0), (Wv / 2 - tv / 2, TOPO + H0)]),
                            A.poligono((N.shape[0], Wv), [(Wv, TOPO), (Wv - tv, TOPO), (Wv / 2 - tv / 2, TOPO + H0), (Wv / 2 + tv / 2, TOPO + H0)])), 'diagonais do N')
        # Y: metade de cima do X + haste do H embaixo
        Y = np.maximum(d1, d1[:, ::-1]).copy(); ym = TOPO + int(H0 * 0.5)
        Y[ym:] = 0; cx = Wx // 2
        Y[ym - int(t * 0.6):TOPO + H0, cx - hw // 2:cx - hw // 2 + hw] = 1.0
        put('Y', Y, 'X (cima) + haste')
        # K: haste + diagonais do X (metade direita) saindo do meio
        Kw = int(w * 0.82); K = np.zeros((N.shape[0], Kw), np.float32); K[TOPO:TOPO + H0, :hw] = 1.0
        up = A.poligono(K.shape, [(hw, TOPO + H0 * 0.5 + t * 0.35), (hw, TOPO + H0 * 0.5 - t * 0.85), (Kw - t * 1.15, TOPO), (Kw, TOPO)])
        dn = A.poligono(K.shape, [(hw + t * 0.4, TOPO + H0 * 0.5 - t * 0.3), (hw + t * 1.5, TOPO + H0 * 0.5 - t * 0.3), (Kw, TOPO + H0), (Kw - t * 1.15, TOPO + H0)])
        put('K', np.maximum(K, np.maximum(up, dn)), 'haste + diagonais do N')
    # Z: barra de cima do T, barra de baixo do E, diagonal na grossura da diagonal do N
    if 'T' in g and 'E' in g:
        try: put('Z', A.z_de_barras(g['E'], g['T'], hw, g['E'].shape[1] * 1.05, kd=1.15), 'barras do T/E + diagonal')
        except Exception as e: print('Z não derivado:', e)
    # J: o U sem a parte de cima da haste esquerda
    if 'U' in g:
        U = g['U'].copy(); U[:TOPO + int(H0 * 0.62), :hx + hw + 2] = 0; put('J', U, 'U sem haste esquerda')
    # Q: O + perninha na base à direita
    if 'O' in g: put('Q', A.q_de_o(g['O'], hw), 'O + perna')
    A.acentua(alf, 'ÁÀÂÃÉÊÍÓÔÕÚÇ', trc=hw, esp=0.9, folga=0.1)
    # pontuação na grossura da haste/barra
    shp = (TOPO + H0 + BAIXO,)
    dot = np.zeros(shp + (hw,), np.float32); dot[TOPO + H0 - hb:TOPO + H0] = 1.0
    put('.', dot, 'ponto (haste x barra)')
    vir = np.zeros(shp + (hw,), np.float32); vir[TOPO + H0 - hb:TOPO + H0 + int(hb * 0.9)] = 1.0; put(',', vir, 'vírgula reta')
    put(':', np.maximum(dot, np.roll(dot, -int(H0 * 0.55), 0)), 'dois pontos')
    exc = np.zeros(shp + (hw,), np.float32); exc[TOPO:TOPO + int(H0 * 0.72)] = 1.0; exc[TOPO + H0 - hb:TOPO + H0] = 1.0
    put('!', exc, 'haste + ponto')
    hy = np.zeros(shp + (int(H0 * 0.55),), np.float32); m0 = br[1][0]; hy[m0:m0 + hb] = 1.0; put('-', hy, 'barra do meio do E')
    ap = np.zeros(shp + (hw,), np.float32); ap[TOPO:TOPO + int(H0 * 0.3)] = 1.0; put("'", ap, 'haste curta')
    sw = int(H0 * 0.55); t = hw * 1.1
    put('/', A.poligono(shp + (sw,), [(sw - t, TOPO), (sw, TOPO), (t, TOPO + H0), (0, TOPO + H0)]), 'diagonal')
    # º: o próprio O reduzido (traço mantido pela redução só na altura... reduz inteiro e reengrossa) + barra embaixo
    from scipy import ndimage
    O_ = A.apara(g['O']); hO = H0; f = 0.5
    sm = np.asarray(Image.fromarray(O_[TOPO:TOPO + hO], 'F').resize((max(1, int(O_.shape[1] * f)), int(hO * f)), Image.BILINEAR))
    r = max(1, int(round(hw * (1 - f) / 2))); sm = ndimage.grey_dilation(sm, size=(2 * r + 1, 2 * r + 1)) if r else sm
    oi = np.zeros(shp + (sm.shape[1],), np.float32); oi[TOPO:TOPO + sm.shape[0]] = sm[:min(sm.shape[0], shp[0] - TOPO)]
    yb_ = TOPO + int(H0 * 0.66); oi[yb_:yb_ + hb] = 1.0
    put('º', oi, 'O reduzido + barra')

def monta_larga_min():
    """larga fina com minúsculas, da legenda 'Robotics Development Company' (letreiro de Detroit, quadro limpo).
    Letras finas grudadas pelo brilho: cortes manuais nos mínimos do perfil de colunas."""
    alf = A.Alfabeto('larga_min')
    I = np.asarray(Image.open(os.path.join(R, 'trabalho', '2d_extra', 'event_C1_0160_DETROIT_e', '2d_rt_c1_0160_2_e.orig.png')).convert('RGBA'))[78:98, 110:402].copy()
    m = float(I[..., 3].max()); ch = f'expr=np.clip((a-{0.55*m:.1f})/{0.3*m:.1f},0,1)'
    cortes = [16, 27, 37, 48, 57, 60, 70, 101, 111, 120, 131, 135, 146, 157, 172, 182, 193, 221, 232, 247, 258, 268, 278]
    am = A.extrai(I, 'Robotics Development Company', ch, k=0, maiuscula=0, cortes=cortes, auto=False)
    alf.adiciona(am, 'Robotics Development Company', sx=1)
    g = alf.g; F_ = alf.fontes
    # pingo do i (componente solto, a extração descarta): quadradinho na grossura da haste, na altura da maiúscula
    i_ = g['i']; c_ = np.where((i_ > 0.5).any(0))[0]; xh = np.where((i_ > 0.5).any(1))[0][0]
    t_ = max(1, len(c_)); i2 = i_.copy(); i2[TOPO:TOPO + t_ + 2, c_[0]:c_[-1] + 1] = 1.0; g['i'] = i2; F_['i'] = 'original + pingo (grossura da haste)'
    # h: o n com a haste esquerda subindo até a altura do l
    n_ = g['n'].copy(); l_ = g['l']; lt = np.where((l_ > 0.5).any(1))[0][0]
    nt = np.where((n_ > 0.5).any(1))[0][0]; ym = (nt + TOPO + H0) // 2
    r0 = runs(n_[ym])[0]; n_[lt:ym, r0[0]:r0[1]] = np.maximum(n_[lt:ym, r0[0]:r0[1]], n_[ym:ym + 1, r0[0]:r0[1]])
    g['h'] = n_; F_['h'] = 'n + haste do l'
    g['d'] = A.espelha(g['b']); F_['d'] = 'b espelhado'
    # ó: o + acento agudo da larga (diferença Ó - O), encolhido na proporção da altura de x
    L = A.Alfabeto.carrega(os.path.join(F, 'alfabetos', 'larga'))
    Oa, O_ = L.g['Ó'], L.g['O']; w = min(Oa.shape[1], O_.shape[1])
    ac = np.clip(Oa[:TOPO, :w] - 0, 0, 1)
    ys = np.where((ac > 0.3).any(1))[0]; xs = np.where((ac > 0.3).any(0))[0]
    ac = ac[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    o_ = g['o']; xt = np.where((o_ > 0.5).any(1))[0][0]
    f = 0.75; ah, aw = max(2, int(ac.shape[0] * f)), max(2, int(ac.shape[1] * f))
    acp = np.asarray(Image.fromarray(ac.astype(np.float32), 'F').resize((aw, ah), Image.BILINEAR))
    oo = np.zeros_like(o_); oo[:] = o_
    gap_ = int(0.1 * H0); y1 = xt - gap_; y0 = max(0, y1 - ah); cx = o_.shape[1] // 2
    x0 = max(0, cx - aw // 2 + aw // 6); x1 = min(o_.shape[1], x0 + aw)
    oo[y0:y1, x0:x1] = np.maximum(oo[y0:y1, x0:x1], acp[ah - (y1 - y0):, :x1 - x0]); g['ó'] = oo; F_['ó'] = 'o + agudo da larga'
    alf.gap = float(np.median(am['gaps'])) * H0 / am['cap'] if am['gaps'] else 0.1 * H0
    alf.espaco = 6 / 10 * H0
    return alf

if __name__ == '__main__':
    nome = sys.argv[1] if len(sys.argv) > 1 else 'larga'
    alf = globals()['monta_' + nome]()
    alf.nivela()
    alf.salva(os.path.join(F, 'alfabetos', alf.nome))
    alf.folha(os.path.join(PREV, 'alfabeto_' + alf.nome + '.png'))
    print(alf.nome, ''.join(sorted(alf.g)), 'traço', round(alf.trc, 1), 'vão', round(alf.gap, 1))
