"""acha.py chave [x0 y0 x1 y1] [lim] -> caixas dos blocos de tinta (alfa>lim), juntando letras próximas na horizontal"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
a = sys.argv; t = a[1]
A = np.asarray(Image.open('trabalho/2d/' + t + '.orig.png').convert('RGBA'))
x0, y0, x1, y1 = map(int, a[2:6]) if len(a) > 5 else (0, 0, A.shape[1], A.shape[0])
lim = int(a[6]) if len(a) > 6 else 60
m = A[y0:y1, x0:x1, 3] > lim
d = ndimage.binary_dilation(m, structure=np.ones((3, 9)))
lab, n = ndimage.label(d)
for sl in sorted(ndimage.find_objects(lab), key=lambda s: (s[0].start // 8, s[1].start)):
    ys, xs = sl; h = ys.stop - ys.start; w = xs.stop - xs.start
    if h * w < 30: continue
    print(f'{xs.start + x0 + 4:4d} {ys.start + y0 + 1:4d} {xs.stop + x0 - 4:4d} {ys.stop + y0 - 1:4d}   ({w - 8}x{h - 2})')
