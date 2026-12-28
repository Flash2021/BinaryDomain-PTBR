"""Monta saida/2d.par: pega backup/2d.par e troca as .dds de trabalho/2d_pt/<par>/<dds>.dds."""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parc, parc_grava
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = open(os.path.join(R, 'backup', '2d.par'), 'rb').read()
_, _, arqs = parc.listar(d); por = {a['nome']: a for a in arqs}
novos = {}
base = os.path.join(R, 'trabalho', '2d_pt')
# mesma textura repetida em outro PAR (ex.: preset de ícones do PS3 tem cópia própria do PRESS AND HOLD)
ESPELHOS = {'button_ps3_e': {'2d_button_hold_e.dds': 'button_360_e/2d_button_hold_e.dds'}}
for pasta in sorted(set(os.listdir(base)) | set(ESPELHOS)):
    tr = {os.path.basename(f): open(f, 'rb').read() for f in glob.glob(os.path.join(base, pasta, '*.dds'))}
    for dds, src in ESPELHOS.get(pasta, {}).items():
        tr[dds] = open(os.path.join(base, src), 'rb').read()
    if not tr: continue
    inn = parc.extrair(d, por[pasta + '.par'])
    novos[pasta + '.par'] = parc_grava.troca(inn, tr)
    print(pasta, len(tr), 'dds')
o = parc_grava.remonta(d, novos)
# confere
_, _, b = parc.listar(o)
for x, y in zip(arqs, b):
    i2 = parc.extrair(o, y)
    if x['nome'] in novos:
        _, _, q = parc.listar(i2); pasta = x['nome'][:-4]
        for v in q:
            f = os.path.join(base, pasta, v['nome'])
            if v['nome'] in ESPELHOS.get(pasta, {}): f = os.path.join(base, ESPELHOS[pasta][v['nome']])
            if os.path.exists(f): assert parc.extrair(i2, v) == open(f, 'rb').read()
    else:
        assert i2 == parc.extrair(d, x)
os.makedirs(os.path.join(R, 'saida'), exist_ok=True)
open(os.path.join(R, 'saida', '2d.par'), 'wb').write(o)
print('saida/2d.par', len(o), 'bytes,', len(novos), 'PAR internos trocados; conferido')
