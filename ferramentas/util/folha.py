import os, sys, glob
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nomes = sys.argv[2:]; out = sys.argv[1]
ims = [Image.open(os.path.join(R, 'trabalho/compara', n + '.png')) for n in nomes]
W = max(i.width for i in ims); H = sum(i.height + 20 for i in ims)
c = Image.new('RGB', (W, H), (90, 90, 90)); d = ImageDraw.Draw(c); y = 0
for n, i in zip(nomes, ims):
    d.text((4, y + 4), n, fill=(255, 255, 0)); y += 20; c.paste(i, (0, y)); y += i.height
c.save(out)
