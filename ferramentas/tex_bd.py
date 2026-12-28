"""Troca os textos das texturas do Binary Domain (lista: texturas/trabalhos.tsv).
Colunas (TAB): chave  x0 y0 x1 y1  original  traducao  alfabeto  [opções k=v ...]
  chave    = <par>/<dds sem extensão>   (original em trabalho/2d/<chave>.orig.png e .dds)
  caixa    = área do texto ORIGINAL com o brilho/contorno (tudo nela é apagado)
  alfabeto = pasta em ferramentas/alfabetos (letras originais do jogo)
Opções:
  estilo=<chave de cobertura>  preenchimento do original (padrão: alfa normalizado); a cor/alfa/brilho
                               do texto novo é copiada do original pela distância à borda (copia_estilo)
  alinha=e|c|d     (padrão: e)        maxw=N  largura máxima (padrão: largura do original)
  sx=F             escala horizontal inicial (padrão 1); minsx=F (padrão 0.7) antes de reduzir a altura
  cap=N            altura de maiúscula (padrão: a do original)   dy=N / dx=N  deslocamentos finais
  vao=F            multiplica o vão entre letras   esp=F  multiplica o espaço entre palavras
  limpa=alfa|nada|inpaint|cor:RRGGBB   (padrão alfa = apaga tudo na caixa)
  ital=F           inclinação (cisalhamento) do texto; rot=G  rotação em graus (anti-horário)
  junto=<chave>    a caixa vale para mais de um trabalho na mesma linha (não apaga de novo)
Uso: tex_bd.py [filtro] [pasta_previa]
"""
import os, sys, collections
import numpy as np
from PIL import Image, ImageDraw
F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F)
sys.path.insert(0, F)
import alfabeto as A
from alfabeto import H0, TOPO
from tex_jobs import copia_estilo

ALF = {}
def alfabeto(n):
    if n not in ALF: ALF[n] = A.Alfabeto.carrega(os.path.join(F, 'alfabetos', n))
    return ALF[n]

def norm_chave(O):
    m = float(O[..., 3].max()) or 1.0
    return f'expr=np.clip((a-{0.45 * m:.1f})/{0.4 * m:.1f},0,1)'

def faixa(m):
    """topo/base da maiúscula do original (linhas com bastante tinta)"""
    p = (m > 0.5).sum(1); r = np.where(p > 0.25 * p.max())[0]
    return int(r[0]), int(r[-1]) + 1

def efeitos(layer, spec, t0, t1):
    """efeitos dos quadros de animação, aplicados ao texto pronto (RGBA), em sequência (;):
    borrao=σ | mborrao=k (borrão horizontal) | linhas=fase,fator (linhas alternadas) |
    rastro=dx:a,dx:a (cópias deslocadas) | esticay=f / esticax=f (em torno do centro do texto) |
    onda=amp,período,fração (desloca as linhas acima da fração da maiúscula) | opac=f |
    quebra=semente,n,amp (faixas horizontais deslocadas ao acaso) | cis=k (itálico)"""
    from scipy import ndimage
    L = np.asarray(layer).astype(np.float64)
    a = L[..., 3:4] / 255.0; P = np.concatenate([L[..., :3] * a, a], -1)   # pré-multiplicado
    H, W = P.shape[:2]; cy = (t0 + t1) / 2
    for e in spec.split(';'):
        k, _, v = e.partition('=')
        if k == 'borrao':
            P = np.stack([ndimage.gaussian_filter(P[..., c], float(v)) for c in range(4)], -1)
        elif k == 'cis':
            # cisalhamento (itálico): a linha y anda k*(cy-y) para a direita
            f = float(v); yy, xx = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
            P = np.stack([ndimage.map_coordinates(P[..., c], [yy, xx - f * (cy - yy)], order=1) for c in range(4)], -1)
        elif k == 'mborrao':
            n = int(v); P = np.stack([ndimage.uniform_filter1d(P[..., c], n, axis=1) for c in range(4)], -1)
        elif k == 'linhas':
            f0, f = v.split(','); f0 = int(f0); f = float(f)
            P[(np.arange(H) % 2) == f0] *= f
        elif k == 'rastro':
            Q = P.copy()
            for it in v.split(','):
                dx, al = it.split(':'); dx = int(dx); al = float(al)
                S_ = np.roll(P, dx, axis=1) * al
                Q = S_ + Q * (1 - S_[..., 3:4])
            P = Q
        elif k in ('esticay', 'esticax'):
            f = float(v)
            if k == 'esticay':
                ys = (np.arange(H) - cy) / f + cy; P = np.stack([ndimage.map_coordinates(P[..., c], np.meshgrid(ys, np.arange(W), indexing='ij'), order=1) for c in range(4)], -1)
            else:
                cx = W / 2; xs = (np.arange(W) - cx) / f + cx; P = np.stack([ndimage.map_coordinates(P[..., c], np.meshgrid(np.arange(H), xs, indexing='ij'), order=1) for c in range(4)], -1)
        elif k == 'onda':
            amp, per, fr = map(float, v.split(','))
            lim = t0 + fr * (t1 - t0)
            for y in range(H):
                if y < lim:
                    dx = amp * np.sin(y / per * 2 * np.pi) * (lim - y) / max(1, lim - t0)
                    P[y] = np.stack([ndimage.shift(P[y, :, c], dx, order=1) for c in range(4)], -1)
        elif k == 'padrao':
            # linhas de varredura: alfa da linha r multiplicado por v[(r + fase) % n]  (padrao=fase:v1/v2/...)
            fs, vs = v.split(':'); vv = np.array([float(x) for x in vs.split('/')])
            P = P * vv[(np.arange(H) + int(fs)) % len(vv)][:, None, None]; P = np.minimum(P, np.maximum(P[..., 3:4], 1e-9) * 0 + P)
            a_ = np.clip(P[..., 3:4], 0, 1); P = np.concatenate([P[..., :3] * np.where(P[..., 3:4] > 1, 1 / np.maximum(P[..., 3:4], 1e-9), 1), a_], -1)
        elif k == 'opac':
            P *= float(v)
        elif k == 'estilha':
            # estilhaços: n pedaços retangulares (até tam px) copiados deslocados em x/y (letras que se partem)
            sd, n, amp, tam = v.split(','); rng = np.random.default_rng(int(sd)); amp = float(amp); tam = int(tam)
            ys_, xs_ = np.where(P[..., 3] > 0.3)
            Q = P.copy()
            if len(ys_):
                for _ in range(int(n)):
                    i = rng.integers(len(ys_)); hh = int(rng.integers(2, tam + 1)); ww = int(rng.integers(3, 2 * tam + 1))
                    ya = max(0, ys_[i] - hh // 2); xa = max(0, xs_[i] - ww // 2)
                    pc_ = P[ya:ya + hh, xa:xa + ww].copy()
                    if rng.random() < 0.5: Q[ya:ya + hh, xa:xa + ww] *= 0.2      # buraco onde o pedaço saiu
                    dy_ = int(rng.uniform(-amp, amp) * 0.6); dx_ = int(rng.uniform(-amp, amp))
                    yb_, xb_ = ya + dy_, xa + dx_
                    if yb_ < 0 or xb_ < 0 or yb_ + pc_.shape[0] > H or xb_ + pc_.shape[1] > W: continue
                    dst = Q[yb_:yb_ + pc_.shape[0], xb_:xb_ + pc_.shape[1]]
                    Q[yb_:yb_ + pc_.shape[0], xb_:xb_ + pc_.shape[1]] = pc_ + dst * (1 - pc_[..., 3:4])
            P = Q
        elif k == 'zigue':
            # zigue-zague: cada linha deslocada por uma onda triangular (amp px, período per linhas)
            amp, per = map(float, v.split(','))
            for y in range(H):
                f_ = (y / per) % 1.0; dx = amp * (4 * abs(f_ - 0.5) - 1)
                P[y] = np.stack([ndimage.shift(P[y, :, c], dx, order=1) for c in range(4)], -1)
        elif k == 'quebrav':
            # faixas VERTICAIS estreitas deslocadas para cima/baixo (rasgo em zigue-zague)
            sd, n, amp = v.split(','); rng = np.random.default_rng(int(sd))
            for _ in range(int(n)):
                xa = int(rng.uniform(0, W - 3)); wb = int(rng.integers(1, 4)); dy_ = int(rng.uniform(-float(amp), float(amp)))
                P[:, xa:xa + wb] = np.roll(P[:, xa:xa + wb], dy_, axis=0)
        elif k == 'quebra':
            sd, n, amp = v.split(','); rng = np.random.default_rng(int(sd))
            for _ in range(int(n)):
                ya = int(rng.uniform(t0 - 2, t1)); hb = int(rng.integers(1, 4)); dx = int(rng.uniform(-float(amp), float(amp)))
                P[ya:ya + hb] = np.roll(P[ya:ya + hb], dx, axis=1)
    a = np.clip(P[..., 3:4], 0, 1); rgb = np.where(a > 0, P[..., :3] / np.maximum(a, 1e-6), 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), 'RGBA')

ULTX = [0]
def pos_x(j, padrao, x0):
    ex = j.get('ex')
    if not ex: return padrao
    if ex.startswith('ult'): return ULTX[0] + int(ex[3:] or 0) - x0
    return int(ex) - x0

def do_job(im, j, log):
    x0, y0, x1, y1 = j['box']
    if j['font'] == '-':
        # cópia de um pedaço do ORIGINAL (seta, ícone) para outra posição: de=x0,y0,x1,y1
        a0, a1, a2, a3 = map(int, j['de'].split(','))
        if j.get('limpa', 'alfa') == 'alfa':
            im.paste(Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)), (x0, y0))
        pc = (im if j.get('deatual') else j['_fonte']).crop((a0, a1, a2, a3))
        if j.get('efeito'):
            # efeito no pedaço (quadros de glitch feitos a partir do quadro limpo já traduzido)
            pad = int(j.get('pad', 12)); big = Image.new('RGBA', (pc.width + 2 * pad, pc.height + 2 * pad), (0, 0, 0, 0)); big.paste(pc, (pad, pad))
            big = efeitos(big, j['efeito'], pad, pad + pc.height)
            pc = big.crop((pad, pad, pad + pc.width, pad + pc.height))
        dx = pos_x(j, a0 - x0, x0) + x0; dy = int(j.get('ey', a1))
        im.alpha_composite(pc, (dx, dy)); ULTX[0] = dx + (a2 - a0)
        log.append(f"{j['hash']} cópia {j['de']} -> {dx},{dy}")
        return
    O = np.asarray(im.crop((x0, y0, x1, y1))).astype(np.float64)
    if '_orig' in j: O = j['_orig']
    elif j.get('deorig'): O = np.asarray(j['_fonte'].crop((x0, y0, x1, y1))).astype(np.float64)   # mede no original (a caixa já foi mexida)
    Oatual = O
    if j.get('estilode'):
        # quadro com efeito: estilo, altura e alinhamento vêm do quadro limpo (caixa do mesmo tamanho)
        r0, r1, r2, r3 = map(int, j['estilode'].split(','))
        O = j['_ref'] if '_ref' in j else np.asarray(im.crop((r0, r1, r2, r3))).astype(np.float64)
        assert O.shape == Oatual.shape, (j['orig'], O.shape, Oatual.shape)
    furo = j.get('modo') == 'furo'
    if furo:
        # texto vazado numa barra: alfa da barra e do furo medidos por linha
        a = O[..., 3]
        if j.get('inv'):   # texto MAIS opaco que a barra
            barra = np.percentile(a, float(j.get('pbarra', 50)), axis=1)[:, None]; txt = np.percentile(a, 97, axis=1)[:, None]
            okr = (txt - barra) > float(j.get('dif', 12))
            om = np.where(okr, np.clip((a - barra) / np.maximum(txt - barra, 1) * 1.15 - 0.1, 0, 1), 0)
        else:
            barra = np.percentile(a, 90, axis=1)[:, None]; txt = np.percentile(a, 3, axis=1)[:, None]
            okr = (barra - txt) > 30
            om = np.where(okr, np.clip((barra - a) / np.maximum(barra - txt, 1) * 1.15 - 0.1, 0, 1), 0)
        if j.get('ymin'): om[:int(j['ymin'])] = 0
        if j.get('ymax'): om[int(j['ymax']):] = 0
    else:
        est = j.get('estilo') or norm_chave(O)
        om = A.cobertura(O.astype(np.uint8), est)
        if j.get('fechaom'):
            # letra granulada: os furinhos do grão contam como dentro (senão viram brilho fantasma em volta)
            from scipy import ndimage
            n_ = int(j['fechaom']); om = ndimage.grey_closing(om, size=(n_, n_))
    if j.get('cortay'):
        # ignora as linhas acima de y (absoluto): outro texto encostado em cima da caixa
        cy_ = int(j['cortay']) - y0; om = om.copy(); om[:max(0, cy_)] = 0; O = O.copy(); O[:max(0, cy_), :, 3] = 0
    if j.get('mede'):
        ma, mb = map(int, j['mede'].split(',')); om = om.copy(); om[:, :max(0, ma - x0)] = 0; om[:, max(0, mb - x0):] = 0
        O = O.copy(); O[:, :max(0, ma - x0), 3] = 0; O[:, max(0, mb - x0):, 3] = 0
    ys = np.where((om > 0.5).any(1))[0]; xs = np.where((om > 0.5).any(0))[0]
    assert len(xs), f"{j['orig']}: nada coberto pela chave {est}"
    t0, t1 = faixa(om)
    if j.get('faixa'): t0, t1 = (int(v) - y0 for v in j['faixa'].split(','))   # topo/base da maiúscula (y absolutos)
    cap0 = t1 - t0
    bx0, bx1 = int(xs.min()), int(xs.max()) + 1
    # apaga
    lim = j.get('limpa', 'furo' if furo else 'alfa')
    reg = np.asarray(im.crop((x0, y0, x1, y1))).copy()
    if lim == 'furo':
        import cv2
        mk = (om > float(j.get('limiar', 0.3))).astype(np.uint8) * 255   # 0.3: as pontas esmaecidas da barra não entram
        mk[:max(0, t0 - 2)] = 0; mk[t1 + 2:] = 0          # só na faixa das letras (bordas da barra ficam)
        mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=1)
        # o alfa da barra só varia na vertical (degradê): preenche cada furo com o alfa da barra na mesma linha
        # (mediana dos pixels de barra vizinhos na linha); resto via inpaint
        R_ = reg.astype(np.float32).copy(); R_[..., :3] *= R_[..., 3:4] / 255.0     # pré-multiplicado
        for y in range(R_.shape[0]):
            ok = mk[y] == 0
            if ok.sum() >= 3:
                xs_ok = np.where(ok)[0]
                for c in range(4): R_[y, ~ok, c] = np.interp(np.where(~ok)[0], xs_ok, R_[y, xs_ok, c])
        al_ = np.maximum(R_[..., 3:4], 1e-3); R_[..., :3] = np.where(R_[..., 3:4] > 0, R_[..., :3] * 255.0 / al_, 0)
        reg = np.where((mk > 0)[..., None], np.clip(np.round(R_), 0, 255), reg).astype(np.uint8)   # fora da máscara: intacto
        # cor do furo por linha (pré-multiplicada): média dos pixels do original bem dentro da letra
        Op = O.astype(np.float64).copy(); Op[..., :3] *= Op[..., 3:4] / 255.0
        cor_f = np.full((O.shape[0], 4), np.nan)
        for y in range(O.shape[0]):
            sel = om[y] > 0.7
            if sel.sum() >= 2: cor_f[y] = Op[y, sel].mean(0)
        okf = ~np.isnan(cor_f[:, 0])
        if okf.any():
            iy = np.where(okf)[0]
            for c in range(4): cor_f[:, c] = np.interp(np.arange(O.shape[0]), iy, cor_f[iy, c])
        j['_corfuro'] = cor_f if okf.any() else None
        j['_limpo'] = reg.copy()
        if os.environ.get('DEBUGLIMPO'):
            Image.fromarray(reg).resize((reg.shape[1] * 6, reg.shape[0] * 6), Image.NEAREST).save(os.environ['DEBUGLIMPO'] + f"_{x0}_{y0}.png")
            Image.fromarray((np.clip(om, 0, 1) * 255).astype(np.uint8)).resize((reg.shape[1] * 6, reg.shape[0] * 6), Image.NEAREST).save(os.environ['DEBUGLIMPO'] + f"_{x0}_{y0}_om.png")
    if lim == 'alfa': lim = 'nada'      # já apagado antes de desenhar
    elif lim.startswith('cor:'):
        c = lim[4:]; reg[...] = [int(c[i:i + 2], 16) for i in (0, 2, 4)] + [255]
    elif lim == 'inpaint':
        import cv2
        mk = (A.cobertura(O.astype(np.uint8), j.get('limpachave', 'alfa')) > 0.05).astype(np.uint8) * 255
        mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=int(j.get('dil', 1)))
        for c in range(4): reg[..., c] = cv2.inpaint(np.ascontiguousarray(reg[..., c]), mk, 4, cv2.INPAINT_TELEA)
    elif lim == 'faixa':
        # faixa de fundo (linhas atrás do texto): nível de cada linha (percentil 20 entre faixax) × envelope
        # horizontal medido em linhas sem texto (envy=y0,y1 absolutos); cor branca
        a = reg[..., 3].astype(np.float64); c0, c1 = (int(v) - x0 for v in j['faixax'].split(','))
        nv = np.percentile(a[:, c0:c1], float(j.get('faixap', 10)), axis=1)
        e0, e1 = (int(v) - y0 for v in j['envy'].split(',')); env = a[e0:e1].mean(0)
        B = nv[:, None] * env[None, :] / max(np.percentile(env[c0:c1], float(j.get('faixap', 10))), 1e-3)
        reg = np.dstack([np.full(a.shape + (3,), 255.0), np.clip(B * float(j.get('faixaf', 1)), 0, 255)]).astype(np.uint8)
    if lim != 'nada':
        im.paste(Image.fromarray(reg), (x0, y0))
    # texto novo
    alf = alfabeto(j['font'])
    cap = int(j.get('cap', cap0)); sx = float(j.get('sx', 1)); minsx = float(j.get('minsx', 0.7))
    gap = alf.gap * float(j.get('vao', 1))
    esp0 = alf.espaco; alf.espaco = esp0 * float(j.get('esp', 1))
    if j.get('auto', '1') == '1' and 'vao' not in j and 'sx' not in j:
        # calibra pelo próprio original: vão entre letras e largura das letras (desenha o inglês e compara)
        def separa(m_):
            c_ = (m_ > 0.5).any(0); d_ = np.diff(np.r_[0, c_.astype(int), 0])
            st_, en_ = np.where(d_ == 1)[0], np.where(d_ == -1)[0]
            g_ = st_[1:] - en_[:-1]; w_ = [w for w in (en_ - st_) if w > 0.3 * cap0]
            if not len(g_): return [], [], w_
            base = np.median(np.sort(g_)[:max(1, len(g_) // 2 + 1)])
            lim = max(0.45 * cap0, 2.0 * base + 2)
            return [x for x in g_ if x < lim], [x for x in g_ if x >= lim], w_
        gaps, esp_o, wid_o = separa(om)
        Mo, _, _ = alf.render(j['orig'], cap0, gap=gap, ss=1)
        gaps_m, esp_m, wid_m = separa(Mo)
        if gaps and gaps_m and wid_o and wid_m:
            gap = gap * max(0.6, min(3.0, (np.median(gaps) + 0.3) / (np.median(gaps_m) + 0.3)))
            sx = max(0.8, min(1.35, float(np.median(wid_o)) / float(np.median(wid_m))))
        if esp_o and esp_m and 'esp' not in j:
            # o espaço do modelo já inclui um vão; o calibrado também precisa considerar o vão novo
            vao_px_m = (np.median(gaps_m) if gaps_m else 0); vao_px_o = (np.median(gaps) if gaps else 0)
            alf.espaco = max(0.3 * esp0, esp0 + ((np.median(esp_o) - vao_px_o) - (np.median(esp_m) - vao_px_m)) * H0 / cap0)
        j['_cal'] = f'vão x{gap / alf.gap:.2f} sx0 {sx:.2f}'
    al0 = j.get('alinha', 'e'); W_ = om.shape[1]
    livre = {'e': W_ - bx0 - 2, 'd': bx1 - 2, 'c': 2 * min((bx0 + bx1) / 2, W_ - (bx0 + bx1) / 2) - 4}[al0]
    maxw = float(j.get('maxw', livre))
    SS = 4
    gap_min = gap * float(j.get('minvao', 0.55)) if gap > alf.gap else gap
    esp_min = alf.espaco * 0.6
    while True:
        M, ytop, ybase = alf.render(j['new'], cap, gap=gap, sx=sx, ss=SS)
        wid = M.shape[1] / SS
        if wid <= maxw or cap < 4: break
        if gap > gap_min + 0.5: gap = max(gap_min, gap * 0.95); alf.espaco = max(esp_min, alf.espaco * 0.95)
        elif sx > minsx: sx = max(minsx, sx - 0.02)
        else: cap -= 1
    if 'peso' in j: peso = float(j['peso'])
    else:
        # grossura do traço: original (medido na cobertura) x alfabeto na mesma altura
        def grossura(m_):
            m_ = np.clip(m_, 0, 1); gy, gx = np.gradient(m_)
            return 2 * float(m_.sum()) / max(1e-6, float(np.hypot(gx, gy).sum()))
        Mo2, _, _ = alf.render(j['orig'], cap0, gap=gap, sx=sx, ss=4)
        Mo2 = np.asarray(Image.fromarray(Mo2, 'F').resize((max(1, Mo2.shape[1] // 4), max(1, Mo2.shape[0] // 4)), Image.BOX), np.float32)
        k_ = float(j.get('afia', 0.6)); Mo2 = np.clip((Mo2 - 0.5) / k_ + 0.5, 0, 1)
        peso = float(np.clip((grossura(om) - grossura(Mo2)) / 2, -0.4, 0.6))
    j['_cal'] = j.get('_cal', '') + f' peso {peso:+.2f}'
    if abs(peso) >= 0.125:
        from scipy import ndimage
        r = max(1, int(round(abs(peso) * SS))); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        fp = (xx ** 2 + yy ** 2) <= r * r
        M = ndimage.grey_dilation(M, footprint=fp) if peso > 0 else ndimage.grey_erosion(M, footprint=fp)
    alf.espaco = esp0
    if j.get('acsobe'):
        # sobe os acentos (tudo acima do topo da maiúscula) n px: em tamanho pequeno o til encosta no A
        r_ = int(round(float(j['acsobe']) * SS)); yt = int(ytop)
        M = M.copy(); M[:yt - r_] = M[r_:yt]; M[yt - r_:yt] = 0
    # reduz (SS) e posiciona: topo da maiúscula = topo do original
    h1, w1 = int(round(M.shape[0] / SS)), int(round(M.shape[1] / SS))
    m = np.asarray(Image.fromarray(M, 'F').resize((w1, h1), Image.BOX), np.float32)
    ytop1 = ytop / SS
    k = float(j.get('afia', 0.6)); m_mole = m.copy()
    if k != 1: m = np.clip((m - 0.5) / k + 0.5, 0, 1).astype(np.float32)
    if j.get('ital') or j.get('rot'):
        L = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
        pad = 30; L2 = Image.new('L', (L.width + 2 * pad, L.height + 2 * pad)); L2.paste(L, (pad, pad)); L = L2
        cx, cy = L.width / 2, pad + ytop1 + cap / 2
        if j.get('ital'):
            k = float(j['ital']); L = L.transform(L.size, Image.AFFINE, (1, k, -k * cy, 0, 1, 0), Image.BICUBIC)
        if j.get('rot'):
            L = L.rotate(float(j['rot']), resample=Image.BICUBIC, center=(cx, cy))
        m = np.asarray(L, np.float32) / 255.0; ytop1 += pad
        cols = np.where((m > 0.05).any(0))[0]; m = m[:, cols.min():cols.max() + 1]
        wid = m.shape[1]
    al = j.get('alinha', 'e')
    lx = np.where((m > 0.05).any(0))[0]
    if m_mole.shape == m.shape: m_mole = m_mole[:, lx.min():lx.max() + 1]
    m = m[:, lx.min():lx.max() + 1]; wid = m.shape[1]
    hi = None if (j.get('ital') or j.get('rot') or j.get('baixa')) else (M, lx.min())
    if al == 'c': px = (bx0 + bx1) / 2 - wid / 2
    elif al == 'd': px = bx1 - wid
    else: px = bx0
    px = pos_x(j, px, x0)
    vc = (cap0 - cap) / 2 if j.get('vert', 'meio') == 'meio' else (cap0 - cap if j.get('vert') == 'base' else 0)
    px = int(round(px + float(j.get('dx', 0)))); py = int(round(t0 + vc - ytop1 + float(j.get('dy', 0))))
    if j.get('ital') or j.get('rot'): py = int(round((t0 + t1) / 2 - (ytop1 + cap / 2) + float(j.get('dy', 0))))
    Mc = np.zeros(om.shape, np.float32)
    ya, xa = max(0, py), max(0, px); yb, xb = min(Mc.shape[0], py + m.shape[0]), min(Mc.shape[1], px + m.shape[1])
    Mc[ya:yb, xa:xb] = m[ya - py:yb - py, xa - px:xb - px]
    perdeu = float(m.sum() - Mc.sum()) / max(1.0, float(m.sum()))
    ULTX[0] = x0 + px + wid
    if furo:
        B = j['_limpo'].astype(np.float64); a0 = B[..., 3]
        if j.get('barra') == 'estica':
            # alonga a barra para a direita: repete uma coluna de dentro e mantém as duas pontas originais (cantos)
            sp = (a0 > 10); cols = np.where(sp.sum(0) > 0.5 * sp.sum(0).max())[0]; b1_ = int(cols.max()) + 1
            pad_ = max(1, b1_ - bx1) + int(j.get('folga', 0)); fim = min(B.shape[1], int(px + wid + pad_))
            if fim > b1_:
                xm = b1_ - int(j.get('ponta', 8)); n_ = fim - b1_
                B2 = np.concatenate([B[:, :xm], np.repeat(B[:, xm:xm + 1], n_, 1), B[:, xm:b1_]], 1)
                B = np.concatenate([B2, B[:, b1_:]], 1)[:, :B.shape[1]]
            a0 = B[..., 3]; j['_limpo'] = B.astype(np.uint8)
        if j.get('barra') == 'refaz':
            # barra do tamanho da palavra: refaz com o valor de cada linha, do início da barra original até o fim do texto novo
            sp = (a0 > 10)
            cols = np.where(sp.sum(0) > 0.5 * sp.sum(0).max())[0]; b0_, b1_ = int(cols.min()), int(cols.max()) + 1
            pad_ = max(1, b1_ - bx1)                 # folga original entre o fim do texto e o fim da barra
            fim = min(B.shape[1], int(px + wid + pad_))
            linha = np.median(B[:, b0_:b1_], axis=1)             # (h,4)
            okl = np.median(a0[:, b0_:b1_], axis=1) > 10
            B[...] = 0; B[..., :3] = 255
            for r in np.where(okl)[0]: B[r, b0_:fim] = linha[r]
            a0 = B[..., 3]; j['_limpo'] = B.astype(np.uint8)
        if os.environ.get('DEBUGLIMPO'):
            Image.fromarray((np.clip(Mc, 0, 1) * 255).astype(np.uint8)).resize((Mc.shape[1] * 6, Mc.shape[0] * 6), Image.NEAREST).save(os.environ['DEBUGLIMPO'] + f"_{x0}_{y0}_mc.png")
        if j.get('_corfuro') is not None and j.get('furocor', '1') == '1':
            Bp = B.copy(); Bp[..., :3] *= Bp[..., 3:4] / 255.0
            Fp = np.broadcast_to(j['_corfuro'][:, None, :], Bp.shape)
            # o furo só existe onde há barra: em cima/embaixo dela a letra nova não pinta nada
            dentro = np.clip(a0 / max(1.0, 0.6 * float(np.percentile(a0, 95))), 0, 1)[..., None]
            if j.get('inv'): dentro = np.ones_like(dentro)     # letra mais clara que a barra: pode sair dela (acentos)
            Mk = Mc[..., None] * dentro
            Rp = Bp * (1 - Mk) + Fp * Mk
            al_ = np.maximum(Rp[..., 3:4], 1e-3); B2 = Rp.copy(); B2[..., :3] = np.where(Rp[..., 3:4] > 0, Rp[..., :3] * 255.0 / al_, 0)
            B = np.where(Mk > 1e-3, np.round(B2), B)
        else:
            rel = float(np.median((txt / np.maximum(barra, 1))[okr])) if okr.any() else 0.2
            B[..., 3] = a0 * (1 - Mc * (1 - rel))
        im.paste(Image.fromarray(np.clip(B, 0, 255).astype(np.uint8), 'RGBA'), (x0, y0))
        log.append(f"{j['hash']} '{j['orig']}'->'{j['new']}' (furo) {j.get('_cal', '')} cap {cap}/{cap0} sx {sx:.2f} larg {wid:.0f}/{maxw:.0f}" + (f" CORTADO {perdeu:.0%}" if perdeu > 0.01 else ''))
        return
    if j.get('chapado'):
        c = j['chapado']; col = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float64)
        lay = np.zeros(O.shape); lay[..., :3] = col; lay[..., 3] = Mc * 255
        layer = Image.fromarray(lay.astype(np.uint8), 'RGBA')
    else:
        G = int(j.get('marg', 16)); Mhi = None
        if hi is not None:
            Mh, l0 = hi; Mhi = np.zeros((om.shape[0] * SS, om.shape[1] * SS), np.float32)
            oy, ox = py * SS, (px - l0) * SS
            ha, wa = max(0, oy), max(0, ox); hb_, wb = min(Mhi.shape[0], oy + Mh.shape[0]), min(Mhi.shape[1], ox + Mh.shape[1])
            if hb_ > ha and wb > wa: Mhi[ha:hb_, wa:wb] = Mh[ha - oy:hb_ - oy, wa - ox:wb - ox]
        layer = copia_estilo(O, om, Mc, G, SS=SS if Mhi is not None else 3, Mhi=Mhi).crop((G, G, G + O.shape[1], G + O.shape[0]))
        if Mhi is not None and m_mole.shape == m.shape and k != 1:
            # o estilo em alta resolução sai macio: devolve a nitidez (afia) no alfa, na proporção nítido/macio
            Mm = np.zeros(om.shape, np.float32); Mm[ya:yb, xa:xb] = m_mole[ya - py:yb - py, xa - px:xb - px]
            rz = np.where(Mm > 0.04, np.clip(Mc / np.maximum(Mm, 1e-3), 0.35, 1.8), 1.0)
            L_ = np.asarray(layer).astype(np.float32); L_[..., 3] = np.clip(L_[..., 3] * rz, 0, 255)
            layer = Image.fromarray(L_.astype(np.uint8), 'RGBA')
    if j.get('brilhomax'):
        # brilho só até n px da letra (o estilo copiado de um fundo com faixa pintaria a caixa inteira)
        from scipy import ndimage
        d_ = ndimage.distance_transform_edt(Mc < 0.5); n_ = float(j['brilhomax'])
        L_ = np.asarray(layer).astype(np.float32); L_[..., 3] *= np.clip((n_ + 1 - d_), 0, 1)
        layer = Image.fromarray(L_.astype(np.uint8), 'RGBA')
    ULTX[0] = x0 + px + wid
    if j.get('efeito'): layer = efeitos(layer, j['efeito'], t0, t1)
    im.alpha_composite(layer, (x0, y0))
    log.append(f"{j['hash']} '{j['orig']}'->'{j['new']}' {j.get('_cal', '')} cap {cap}/{cap0} sx {sx:.2f} vão {gap / alf.gap:.2f} larg {wid:.0f}/{maxw:.0f}" + (f" CORTADO {perdeu:.0%}" if perdeu > 0.01 else ''))

def le(tsv):
    jobs = collections.OrderedDict()
    for l in open(tsv, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        p = l.split('\t')
        j = dict(hash=p[0], box=tuple(map(int, p[1:5])), orig=p[5], new=p[6], font=p[7])
        for o in p[8:]:
            if o: k, _, v = o.partition('='); j[k] = v
        jobs.setdefault(p[0], []).append(j)
    return jobs

def main(filtro=None, prev=None):
    from dxt import encode_patch, check_dxt5
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    src = os.path.join(R, 'trabalho', '2d'); out = os.path.join(R, 'trabalho', '2d_pt')
    prev = prev or os.path.join(R, 'trabalho', 'previa')
    jobs = le(os.path.join(R, 'texturas', 'trabalhos.tsv'))
    log = []
    for h, js in jobs.items():
        if filtro and filtro != '-' and not any(f in h for f in filtro.split(',')): continue
        orig = Image.open(os.path.join(src, h + '.orig.png')).convert('RGBA')
        im = orig.copy()
        # guarda os originais antes de apagar (caixas que se sobrepõem)
        for j in js:
            j['_orig'] = np.asarray(orig.crop(j['box'])).astype(np.float64); j['_fonte'] = orig
            if j.get('estilode'): j['_ref'] = np.asarray(orig.crop(tuple(map(int, j['estilode'].split(','))))).astype(np.float64)
        # apaga primeiro todas as caixas 'alfa' (senão uma caixa apaga o brilho de um texto vizinho já desenhado)
        for j in js:
            if j['font'] != '-' and not j.get('limpagiro') and j.get('limpa', 'furo' if j.get('modo') == 'furo' else 'alfa') == 'alfa':
                x0_, y0_, x1_, y1_ = j['box']; im.paste(Image.new('RGBA', (x1_ - x0_, y1_ - y0_), (0, 0, 0, 0)), (x0_, y0_))
        for j in js:
            if j.get('giro'):
                # texto vertical: gira a caixa, trabalha na horizontal e desvira
                g = int(j['giro']); x0_, y0_, x1_, y1_ = j['box']
                ROT = {90: Image.ROTATE_90, 270: Image.ROTATE_270}
                DES = {90: Image.ROTATE_270, 270: Image.ROTATE_90}
                sub = im.crop(j['box']).transpose(ROT[g]); subo = orig.crop(j['box']).transpose(ROT[g])
                j2 = dict(j); j2['box'] = (0, 0, sub.width, sub.height); j2.pop('giro')
                j2['_orig'] = np.asarray(subo).astype(np.float64); j2['_fonte'] = subo
                if j2.get('limpa', 'alfa') == 'alfa': sub = Image.new('RGBA', sub.size, (0, 0, 0, 0))
                do_job(sub, j2, log)
                im.paste(sub.transpose(DES[g]), (x0_, y0_))
                continue
            if j.get('girolivre'):
                # texto em ângulo qualquer: limpa no lugar (inpaint com limpachave), desgira a caixa só para medir e
                # desenhar a camada do texto na horizontal, gira a camada de volta e compõe (o fundo não é reamostrado)
                import cv2
                ang = float(j['girolivre']); x0_, y0_, x1_, y1_ = j['box']
                if j.get('subbox') == 'auto':
                    # faixa de texto (no quadro desgirado) mais perto do centro; palavra (grupo de colunas) mais perto do centro
                    sa_ = np.asarray(orig.crop(j['box']).rotate(ang, resample=Image.BICUBIC, expand=True))[..., 3] > 40
                    rows_ = sa_.sum(1) > 0; bands_ = []; y_ = 0
                    while y_ < len(rows_):
                        if rows_[y_]:
                            y2_ = y_
                            while y2_ + 1 < len(rows_) and rows_[y2_ + 1]: y2_ += 1
                            bands_.append((y_, y2_ + 1)); y_ = y2_ + 1
                        else: y_ += 1
                    bands_ = [b_ for b_ in bands_ if b_[1] - b_[0] >= 4]
                    hl_ = float(j.get('alturagiro', 11.5)); pr_ = sa_.sum(1); nb_ = []
                    for b0_, b1_ in bands_:      # linhas coladas (sem linha vazia entre elas): corta nos mínimos do perfil
                        n_ = max(1, int(round((b1_ - b0_) / hl_))); cs_ = [b0_]
                        for k_ in range(1, n_):
                            c_ = int(round(b0_ + k_ * (b1_ - b0_) / n_)); w_ = range(max(b0_ + 1, c_ - 3), min(b1_ - 1, c_ + 4))
                            cs_.append(min(w_, key=lambda r_: pr_[r_]))
                        cs_.append(b1_); nb_ += [(cs_[i_], cs_[i_ + 1]) for i_ in range(n_)]
                    bands_ = nb_
                    cy_ = len(rows_) / 2; bt_, bb_ = bands_[int(j['faixan'])] if j.get('faixan') else min(bands_, key=lambda b_: abs((b_[0] + b_[1]) / 2 - cy_))
                    cols_ = np.where(sa_[bt_:bb_].any(0))[0]; grp_ = [[cols_[0], cols_[0]]]
                    for c_ in cols_[1:]:
                        if c_ - grp_[-1][1] > int(j.get('vaogiro', 9)): grp_.append([c_, c_])
                        else: grp_[-1][1] = c_
                    cx_ = sa_.shape[1] / 2; gl_, gr_ = min(grp_, key=lambda g_: 0 if g_[0] <= cx_ <= g_[1] else min(abs(g_[0] - cx_), abs(g_[1] - cx_)))
                    pv_ = int(j.get('padsub', 4))
                    ex_ = int(j.get('margiro', 60)); j['subbox'] = f'{gl_ - pv_ - ex_},{bt_ - pv_},{gr_ + pv_ + ex_},{bb_ + pv_}'
                    j['_subtxt'] = (gl_, bt_, gr_ + 1, bb_)
                    if j.get('limpatodas'): j['_subtxt'] = (gl_, bands_[0][0], gr_ + 1, bands_[-1][1])
                reg = np.asarray(im.crop(j['box'])).copy()
                mk = (A.cobertura(reg, j.get('limpachave', 'alfa')) > 0.05).astype(np.uint8) * 255
                mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=int(j.get('dil', 1)))
                if j.get('limpagiro') == 'ret':
                    # só o retângulo (girado) da própria linha: não toca nas linhas vizinhas dentro da caixa
                    so_ = orig.crop(j['box']).rotate(ang, resample=Image.BICUBIC, expand=True)
                    sa_ = np.asarray(so_)[..., 3]
                    if j.get('subbox'):
                        sb_ = j.get('_subtxt') or tuple(map(int, j['subbox'].split(','))); z_ = np.zeros_like(sa_); z_[sb_[1]:sb_[3], sb_[0]:sb_[2]] = sa_[sb_[1]:sb_[3], sb_[0]:sb_[2]]; sa_ = z_
                    ys_, xs_ = np.where(sa_ > 25); pd_ = int(j.get('padgiro', 1))
                    r_ = np.zeros_like(sa_); r_[max(0, ys_.min() - pd_):ys_.max() + 1 + pd_, max(0, xs_.min() - pd_):xs_.max() + 1 + pd_] = 255
                    rv_ = Image.fromarray(r_).rotate(-ang, resample=Image.BILINEAR, expand=True)
                    ox_ = (rv_.width - (x1_ - x0_)) // 2; oy_ = (rv_.height - (y1_ - y0_)) // 2
                    R_ = np.asarray(rv_.crop((ox_, oy_, ox_ + x1_ - x0_, oy_ + y1_ - y0_))) > 60
                    # componentes do original (na caixa) que estão majoritariamente dentro do retângulo da linha
                    ao_ = (np.asarray(orig.crop(j['box']))[..., 3] > 20).astype(np.uint8)
                    n_, lab_ = cv2.connectedComponents(cv2.dilate(ao_, np.ones((2, 2), np.uint8)), connectivity=8)
                    km_ = np.zeros(ao_.shape, bool)
                    for i_ in range(1, n_):
                        c_ = lab_ == i_
                        if (c_ & R_).sum() > 0.5 * c_.sum(): km_ |= c_
                    mk = cv2.dilate(km_.astype(np.uint8) * 255, np.ones((3, 3), np.uint8), iterations=int(j.get('dil', 2)))
                    if j.get('protege'):
                        for pr in j['protege'].split(';'):
                            a0, b0, a1, b1 = map(int, pr.split(',')); mk[max(0, b0 - y0_):max(0, b1 - y0_), max(0, a0 - x0_):max(0, a1 - x0_)] = 0
                    if j.get('limpa0', '1') == '1': reg[mk > 0] = 0; mk[:] = 0
                elif j.get('limpagiro') == 'nada': mk[:] = 0
                if j.get('limpaperiodo'):
                    # fundo com padrão repetido (xadrez): cada pixel do texto recebe o pixel a ±P (ou ±2P) dali
                    P_ = int(j['limpaperiodo']); H_, W_ = mk.shape; m_ = mk > 0; ok_ = (~m_) & (reg[..., 3] > 200)
                    novo_ = reg.copy(); feito = ~m_
                    for dy_, dx_ in [(0, P_), (0, -P_), (P_, 0), (-P_, 0), (0, 2 * P_), (0, -2 * P_), (P_, P_), (-P_, -P_), (P_, -P_), (-P_, P_), (2 * P_, 0), (-2 * P_, 0)]:
                        ys_, xs_ = np.where(~feito)
                        y2, x2 = ys_ + dy_, xs_ + dx_; v_ = (y2 >= 0) & (y2 < H_) & (x2 >= 0) & (x2 < W_)
                        ys_, xs_, y2, x2 = ys_[v_], xs_[v_], y2[v_], x2[v_]; b_ = ok_[y2, x2]
                        novo_[ys_[b_], xs_[b_]] = reg[y2[b_], x2[b_]]; feito[ys_[b_], xs_[b_]] = True
                    rest = (~feito).astype(np.uint8) * 255
                    if rest.any():
                        for c in range(4): novo_[..., c] = cv2.inpaint(np.ascontiguousarray(novo_[..., c]), rest, 3, cv2.INPAINT_TELEA)
                    reg = novo_
                else:
                    for c in range(4): reg[..., c] = cv2.inpaint(np.ascontiguousarray(reg[..., c]), mk, 4, cv2.INPAINT_TELEA)
                subo = orig.crop(j['box']).rotate(ang, resample=Image.BICUBIC, expand=True)
                MG = int(j.get('margiro', 60))      # margem: texto mais longo que o original cabe na camada
                sp_ = Image.new('RGBA', (subo.width + 2 * MG, subo.height + 2 * MG), (0, 0, 0, 0)); sp_.paste(subo, (MG, MG)); subo = sp_
                if j.get('subbox'):
                    q_ = list(map(int, j['subbox'].split(','))); j['subbox'] = f'{q_[0] + MG},{q_[1] + MG},{q_[2] + MG},{q_[3] + MG}'
                camada = Image.new('RGBA', subo.size, (0, 0, 0, 0))
                j2 = dict(j); j2['box'] = (0, 0, subo.width, subo.height); j2.pop('girolivre'); j2['limpa'] = 'nada'
                if j.get('subbox'): j2['box'] = tuple(map(int, j['subbox'].split(',')))
                bx = j2['box']; j2['_orig'] = np.asarray(subo.crop(bx)).astype(np.float64); j2['_fonte'] = subo
                do_job(camada, j2, log)
                volta = camada.rotate(-ang, resample=Image.BICUBIC, expand=True)
                ox = (volta.width - (x1_ - x0_)) // 2; oy = (volta.height - (y1_ - y0_)) // 2
                im.paste(Image.fromarray(reg, 'RGBA'), (x0_, y0_))
                # a camada inteira (texto maior que o original não é cortado pela caixa), centrada na caixa
                gx0, gy0 = x0_ - ox, y0_ - oy
                cx0, cy0 = max(0, gx0), max(0, gy0); cx1, cy1 = min(im.width, gx0 + volta.width), min(im.height, gy0 + volta.height)
                pedaco = im.crop((cx0, cy0, cx1, cy1)); pedaco.alpha_composite(volta.crop((cx0 - gx0, cy0 - gy0, cx1 - gx0, cy1 - gy0)))
                im.paste(pedaco, (cx0, cy0))
                if os.environ.get('DEBUGGIRO'): subo.save(os.environ['DEBUGGIRO'] + '_subo.png'); camada.save(os.environ['DEBUGGIRO'] + '_cam.png')
                continue
            if j.get('clipx'):
                # tinta só entre as colunas a..b (o jogo recorta/espalha pedaços fixos da textura em volta da palavra)
                ca, cb = map(int, j['clipx'].split(',')); x0_, y0_, x1_, y1_ = j['box']
                antes = im.crop(j['box']).copy(); do_job(im, j, log); depois = np.asarray(im.crop(j['box'])).copy()
                A_ = np.asarray(antes); xs_ = np.arange(x0_, x1_)
                fora = (xs_ < ca) | (xs_ > cb); depois[:, fora] = A_[:, fora]
                im.paste(Image.fromarray(depois), (x0_, y0_))
                continue
            do_job(im, j, log)
        os.makedirs(prev, exist_ok=True)
        bg = (70, 70, 80, 255)
        a = Image.new('RGBA', orig.size, bg); a.alpha_composite(orig)
        b = Image.new('RGBA', orig.size, bg); b.alpha_composite(im)
        sh = Image.new('RGB', (orig.width * 2 + 8, orig.height), (255, 0, 255)); sh.paste(a.convert('RGB'), (0, 0)); sh.paste(b.convert('RGB'), (orig.width + 8, 0))
        sh.save(os.path.join(prev, h.replace('/', '__') + '.png'))
        b = open(os.path.join(src, h + '.dds'), 'rb').read()
        assert b[84:88] == b'DXT5' and len(b) == 128 + im.width * im.height, h
        data, nblk, chg = encode_patch(im, b[128:])
        nbad, worst = check_dxt5(im, data, chg)
        log.append(f'{h}: {nblk} blocos recodificados, ruins {nbad}, pior erro {worst:.1f}')
        os.makedirs(os.path.dirname(os.path.join(out, h)), exist_ok=True)
        open(os.path.join(out, h + '.dds'), 'wb').write(b[:128] + data)
        im.save(os.path.join(out, h + '.png'))
    print('\n'.join(log))

if __name__ == '__main__':
    main(*sys.argv[1:])
