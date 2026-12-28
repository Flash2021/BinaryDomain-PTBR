"""busca.py termo [termo...] -> EN | PT das unidades cujo EN contém o termo (sem diferenciar maiúsc.); EN curto primeiro"""
import sys, glob, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding='utf-8')
en = {}
for l in open(os.path.join(R, 'texto/unidades.tsv'), encoding='utf-8').read().splitlines()[1:]:
    r, k, e = l.split('\t', 2); en[r] = e
pt = {}
for f in glob.glob(os.path.join(R, 'texto/pt/*.txt')):
    for l in open(f, encoding='utf-8').read().splitlines():
        if '|' in l: r, p = l.split('|', 1); pt[r] = p
for t in sys.argv[1:]:
    hits = sorted([(len(e), r) for r, e in en.items() if t.lower() in e.lower()])[:int(os.environ.get('N', 8))]
    for _, r in hits: print(f'{r}\t{en[r][:90]}\t=> {pt.get(r, "?")[:90]}')
    print('--')
