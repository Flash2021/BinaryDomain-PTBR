"""Extrai de backup/2d.par as texturas (.dds) que a tradução refaz (lista = chaves de texturas/trabalhos.tsv)
para trabalho/2d/<par>/<dds>.dds, mais o PNG <dds>.orig.png que o tex_bd.py usa como original.
Uso: python ferramentas/extrai_2d.py   (antes: ferramentas/copia_originais.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parc
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAI = os.path.join(R, 'trabalho', '2d')
quer = {}
for l in open(os.path.join(R, 'texturas', 'trabalhos.tsv'), encoding='utf-8'):
    c = l.split('\t')[0].strip()
    if not c or c.startswith('#') or '/' not in c:
        continue
    par, dds = c.split('/')
    quer.setdefault(par, set()).add(dds + '.dds')
d = open(os.path.join(R, 'backup', '2d.par'), 'rb').read()
_, _, arqs = parc.listar(d)
por_nome = {a['nome']: a for a in arqs}
n = 0
for par in sorted(quer):
    inn = parc.extrair(d, por_nome[par + '.par'])
    _, _, a2 = parc.listar(inn)
    tem = {x['nome']: x for x in a2}
    for nome in sorted(quer[par]):
        dst = os.path.join(SAI, par); os.makedirs(dst, exist_ok=True)
        f = os.path.join(dst, nome)
        open(f, 'wb').write(parc.extrair(inn, tem[nome]))
        Image.open(f).save(f[:-4] + '.orig.png')
        n += 1
print(n, 'texturas extraídas em trabalho/2d/')
