"""Divide as frases EN únicas (em ordem de chave = ordem de cena) em lotes de revisão.

Saída: texto/lotes/lote_NNN.tsv  colunas: ref, chave, EN, PT_tribo, JP (JP só nas falas de cena, chave de 8 dígitos)
       texto/unidades.tsv        ref -> EN (todas as entradas com o mesmo EN recebem a mesma tradução)
ref = id da primeira entrada (ordem de chave) que tem aquele EN.
"""
import os

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITE = 9000  # caracteres EN por lote


def main():
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'texto/base.tsv'), encoding='utf-8')][1:]
    rows.sort(key=lambda r: int(r[1]))
    vistos = {}
    unidades = []
    for r in rows:
        en = r[3]
        if not en or en in vistos:
            continue
        vistos[en] = r[0]
        unidades.append(r)
    os.makedirs(os.path.join(R, 'texto/lotes'), exist_ok=True)
    with open(os.path.join(R, 'texto/unidades.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('ref\tchave\tEN\n')
        for r in unidades:
            f.write(f'{r[0]}\t{r[1]}\t{r[3]}\n')
    n = 0; buf = []; tam = 0

    def grava():
        nonlocal n, buf, tam
        if not buf:
            return
        n += 1
        with open(os.path.join(R, f'texto/lotes/lote_{n:03d}.tsv'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('ref\tchave\tEN\tPT_tribo\tJP\n')
            for r in buf:
                jp = r[4] if len(r[1]) == 8 else ''
                f.write(f'{r[0]}\t{r[1]}\t{r[3]}\t{r[6]}\t{jp}\n')
        buf = []; tam = 0

    for r in unidades:
        buf.append(r); tam += len(r[3])
        if tam >= LIMITE:
            grava()
    grava()
    print(len(unidades), 'unidades em', n, 'lotes')


if __name__ == '__main__':
    main()
