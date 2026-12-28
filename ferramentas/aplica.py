"""Monta o texto PT-BR no slot inglês.

Lê texto/unidades.tsv (ref -> EN) e texto/pt/lote_*.txt (ref|PT); toda entrada com o mesmo EN
recebe a mesma tradução. Grava a partir dos originais em backup/:
  saida/string_tbl/string_tbl_en.stb
  saida/update/string_tbl_patch_en.stb
Uso: python -I ferramentas/aplica.py [pasta_do_jogo]   (a pasta do jogo só é usada para ler o patch original)
"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stb

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO_PADRAO = r'C:\Program Files (x86)\Steam\steamapps\common\Binary Domain'


def esc(s):
    return s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t').replace('\r', '\\r')


def desesc(s):
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            n = s[i + 1]
            out.append({'n': '\n', 't': '\t', 'r': '\r', '\\': '\\'}.get(n, '\\' + n)); i += 2
        else:
            out.append(c); i += 1
    return ''.join(out)


def carrega_mapa():
    en_de = {}
    for l in open(os.path.join(R, 'texto/unidades.tsv'), encoding='utf-8').read().split('\n')[1:]:
        if l:
            ref, _, en = l.split('\t', 2)
            en_de[ref] = en
    mapa = {}
    for f in sorted(glob.glob(os.path.join(R, 'texto/pt/lote_*.txt'))):
        for l in open(f, encoding='utf-8').read().split('\n'):
            if not l.strip():
                continue
            ref, pt = l.split('|', 1)
            assert ref in en_de, (f, ref)
            mapa[en_de[ref]] = pt
    faltam = [r for r, en in en_de.items() if en not in mapa]
    assert not faltam, 'refs sem tradução: %s' % faltam[:10]
    return mapa


def aplica(origem, destino, mapa):
    base = stb.ler(origem)
    novas = []; trad = 0; sem = []
    for s in base['strs']:
        en = esc(s.decode('cp1252'))
        if en in mapa:
            novas.append(desesc(mapa[en]).encode('cp1252')); trad += 1
        else:
            novas.append(s)
            if s:
                sem.append(en)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tam = stb.gravar(base, novas, destino)
    # confere lendo de volta
    rel = stb.ler(destino)
    assert rel['strs'] == novas and [b for b in rel['baixos']] == base['baixos']
    print(f'{os.path.relpath(destino, R)}: {trad}/{len(novas)} traduzidas, {len(sem)} não vazias sem tradução, {tam} bytes, texto {rel["cab"][9]} bytes')
    for e in sem[:10]:
        print('   sem tradução:', e[:80])


def main():
    jogo = sys.argv[1] if len(sys.argv) > 1 else JOGO_PADRAO
    mapa = carrega_mapa()
    aplica(os.path.join(R, 'backup/string_tbl/string_tbl_en.stb'), os.path.join(R, 'saida/string_tbl/string_tbl_en.stb'), mapa)
    patch = os.path.join(R, 'backup/update/string_tbl_patch_en.stb')
    if not os.path.exists(patch):
        import shutil
        os.makedirs(os.path.dirname(patch), exist_ok=True)
        shutil.copy2(os.path.join(jogo, 'update', 'string_tbl_patch_en.stb'), patch)
    aplica(patch, os.path.join(R, 'saida/update/string_tbl_patch_en.stb'), mapa)


if __name__ == '__main__':
    main()
