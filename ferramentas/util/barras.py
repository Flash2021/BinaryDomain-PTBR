"""barras.py chave x0 x1 -> faixas de linhas onde a barra opaca existe (alfa mediano > 60) e onde há furos"""
import sys, numpy as np
from PIL import Image
t, x0, x1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
A = np.asarray(Image.open('trabalho/2d/' + t + '.orig.png').convert('RGBA')).astype(int)[:, x0:x1, 3]
med = np.median(A, 1); p10 = np.percentile(A, 5, 1)
on = med > 60; d = np.diff(np.r_[0, on.astype(int), 0])
for s, e in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
    furo = [y for y in range(s, e) if med[y] - p10[y] > 40]
    cols = np.where((A[s:e] < np.median(A[s:e], 1)[:, None] - 40).any(0))[0]
    print(f'barra y {s}-{e}  furos y {furo[0] if furo else "-"}-{furo[-1] + 1 if furo else "-"}  x {cols.min() + x0 if len(cols) else "-"}-{cols.max() + x0 + 1 if len(cols) else "-"}')
