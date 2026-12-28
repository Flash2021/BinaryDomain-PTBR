"""ver.py <png> <saida.png> [x0 y0 x1 y1] [escala] [passo] -> recorte sobre fundo cinza com grade"""
import sys
from PIL import Image, ImageDraw
a = sys.argv; im = Image.open(a[1]).convert('RGBA')
box = tuple(map(int, a[3:7])) if len(a) > 6 else (0, 0) + im.size
s = float(a[7]) if len(a) > 7 else 1.0; passo = int(a[8]) if len(a) > 8 else 50
c = im.crop(box); bg = Image.new('RGBA', c.size, (70, 70, 80, 255)); bg.alpha_composite(c)
bg = bg.resize((int(c.width * s), int(c.height * s)), Image.NEAREST); d = ImageDraw.Draw(bg)
for x in range((box[0] // passo + 1) * passo, box[2], passo):
    X = (x - box[0]) * s; d.line([(X, 0), (X, bg.height)], fill=(255, 255, 0, 90)); d.text((X + 2, 2), str(x), fill=(255, 255, 0))
for y in range((box[1] // passo + 1) * passo, box[3], passo):
    Y = (y - box[1]) * s; d.line([(0, Y), (bg.width, Y)], fill=(0, 255, 255, 90)); d.text((2, Y + 2), str(y), fill=(0, 255, 255))
bg.convert('RGB').save(a[2])
