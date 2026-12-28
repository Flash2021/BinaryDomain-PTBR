"""colunas.py textura x0 y0 x1 y1 -> trechos de colunas com tinta (alfa > 60) — acha o último algarismo etc."""
import sys
import numpy as np
from PIL import Image
t, x0, y0, x1, y1 = sys.argv[1], *map(int, sys.argv[2:6])
A = np.asarray(Image.open(f'trabalho/2d/{t}.orig.png').convert('RGBA'))[y0:y1, x0:x1, 3].max(0) > 60
d = np.diff(np.r_[0, A.astype(np.int8), 0]); s = np.where(d == 1)[0]; e = np.where(d == -1)[0]
print(' '.join(f'{a + x0}-{b + x0}' for a, b in zip(s, e)))
