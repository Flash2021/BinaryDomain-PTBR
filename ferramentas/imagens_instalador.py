"""Imagens do instalador com a arte do próprio jogo (arte e logo da biblioteca da Steam):
logo em cima sobre fundo escuro desfocado da própria arte, Dan e Bo embaixo. icone.ico e creditos.bmp são os de todos os projetos."""
import os
from PIL import Image, ImageFilter, ImageEnhance
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L = 'C:/Program Files (x86)/Steam/appcache/librarycache/203750/'
h = Image.open(L + 'library_hero.jpg').convert('RGB')
logo = Image.open(L + 'logo.png').convert('RGBA')
W, H = 410, 785
# fundo: robôs escuros do canto esquerdo da arte, bem desfocados
can = h.crop((0, 0, 400, 620)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(12))
can = ImageEnhance.Brightness(can).enhance(0.7)
cena = h.crop((620, 0, 1340, 620)).resize((W, round(620 * W / 720)), Image.LANCZOS)
m = Image.linear_gradient('L').resize(cena.size).point(lambda v: min(255, v * 4))
can.paste(cena, (0, H - cena.height), m)
bb = logo.getbbox(); lg = logo.crop(bb)
lw = 360; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
can.paste(lg, ((W - lw) // 2, 70), lg)
can.save('instalador/imagens/wizard.bmp')
h.crop((840, 0, 1180, 340)).resize((138, 138), Image.LANCZOS).save('instalador/imagens/wizard_pequena.bmp')
print('ok', lg.size)
