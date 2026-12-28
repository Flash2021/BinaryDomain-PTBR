"""folha_previa.py saida.png filtro1 [filtro2...] [--y y0,y1 por filtro: filtro@y0-y1] -> junta prévias (orig | PT) recortadas"""
import sys, os, glob
from PIL import Image
out = sys.argv[1]; ims = []
for f in sys.argv[2:]:
    nome, _, faixa = f.partition('@')
    for p in sorted(glob.glob('trabalho/previa/*' + nome + '*.png')):
        im = Image.open(p)
        if faixa:
            a, b = map(int, faixa.split('-')); im = im.crop((0, a, im.width, b))
        s = min(2.0, 1500 / im.width); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        ims.append(im)
W = max(i.width for i in ims); H = sum(i.height + 6 for i in ims)
o = Image.new('RGB', (W, H), (20, 20, 20)); y = 0
for i in ims: o.paste(i, (0, y)); y += i.height + 6
o.save(out); print(o.size)
