import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import alfabeto as A, numpy as np
from PIL import Image
def img(t): return np.asarray(Image.open('trabalho/2d/'+t+'.orig.png').convert('RGBA'))
ch = os.environ.get('CH', 'norm')
def norm(I):
    m = float(I[..., 3].max()); return f'expr=np.clip((a-{0.35*m:.1f})/{0.45*m:.1f},0,1)'
for arg in sys.argv[1:]:
    t, b, s = arg.split('|'); x0, y0, x1, y1 = map(int, b.split(','))
    try:
        I = img(t)[y0:y1, x0:x1]; c = norm(I) if ch == 'norm' else ch
        a = A.extrai(I, s, c, k=float(os.environ['K']) if 'K' in os.environ else None, depura='trabalho/alfabetos/depura.png')
        print(s, 'cap', a['cap'], 'traço', round(a['traco'], 2), 'razão', round(a['traco'] / a['cap'], 3), 'k', a['k'], 'vão', a['gaps'][:3])
    except Exception as e: print(s, 'ERRO', e)
