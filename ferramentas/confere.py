"""Confere texto/pt/lote_NNN.txt contra texto/lotes/lote_NNN.tsv.
Uso: confere.py 1 2 3 ...  (sem argumentos = todos os que existem)
Checa: todas as refs presentes, códigos {tN} iguais e na mesma ordem, nº de \\n, [[KIGOU..]], %x,
caracteres fora do cp1252, ´, restos de "tu", linhas de legenda longas."""
import os, re, sys, glob

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COD = re.compile(r'\{t\d+\}|\[\[[A-Z]+:[A-Z0-9_]+\]\]?|%[0-9]*[a-z]')
PTPT = re.compile(r'\b(tu|teu|tua|teus|tuas|contigo|vós)\b|-(me|te|se|lhe|nos|vos|o|a|los|las)\b(?=[ ,.!?])', re.I)


def ler_pt(n):
    d = {}
    for i, l in enumerate(open(os.path.join(R, f'texto/pt/lote_{n:03d}.txt'), encoding='utf-8'), 1):
        l = l.rstrip('\n')
        if not l:
            continue
        ref, _, pt = l.partition('|')
        if ref in d:
            print(f'  lote {n} linha {i}: ref {ref} repetida')
        d[ref] = pt
    return d


def confere(n):
    lote = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, f'texto/lotes/lote_{n:03d}.tsv'), encoding='utf-8')][1:]
    pt = ler_pt(n)
    erros = 0
    refs = {r[0] for r in lote}
    for ref in pt:
        if ref not in refs:
            print(f'  lote {n}: ref {ref} não pertence ao lote'); erros += 1
    for r in lote:
        ref, en = r[0], r[2]
        if ref not in pt:
            print(f'  lote {n}: FALTA ref {ref}: {en[:60]}'); erros += 1; continue
        p = pt[ref]
        if COD.findall(en) != COD.findall(p):
            print(f'  lote {n} ref {ref}: códigos diferentes\n    EN {en}\n    PT {p}'); erros += 1
        if en.count('\\n') != p.count('\\n'):
            print(f'  lote {n} ref {ref}: \\n EN={en.count(chr(92)+"n")} PT={p.count(chr(92)+"n")}\n    PT {p}')
        try:
            p.encode('cp1252')
        except UnicodeEncodeError as e:
            print(f'  lote {n} ref {ref}: caractere fora do cp1252: {e}'); erros += 1
        if '´' in p or '\t' in p:
            print(f'  lote {n} ref {ref}: ´ ou tab'); erros += 1
        m = PTPT.search(p)
        if m and m.group(0).lower() not in ('-se', '-a', '-o'):
            print(f'  lote {n} ref {ref}: possível PT-PT "{m.group(0)}": {p[:80]}')
        if re.search(r'\{t\d+\}', en) or len(r[1]) == 8:
            for ln in re.split(r'\\n|\{t\d+\}', p):
                if len(ln) > 66:
                    print(f'  lote {n} ref {ref}: linha longa ({len(ln)}): {ln}')
    print(f'lote {n}: {len(pt)}/{len(lote)} frases, {erros} erro(s)')
    return erros


if __name__ == '__main__':
    ns = [int(a) for a in sys.argv[1:]] or sorted(int(re.search(r'(\d+)', os.path.basename(f)).group(1)) for f in glob.glob(os.path.join(R, 'texto/pt/lote_*.txt')))
    sys.stdout.reconfigure(encoding='utf-8')
    tot = sum(confere(n) for n in ns)
    print('TOTAL de erros:', tot)
