"""Gera texto/base.tsv: id (entrada), chave (nº do jogo, tabela 0x440), a, EN, JP, FR, PT_tribo (quebra de linha = \\n literal)."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stb

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def esc(s):
    return s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t').replace('\r', '\\r')


def main():
    en = stb.ler(os.path.join(R, 'backup/string_tbl/string_tbl_en.stb'))
    jp = stb.ler(os.path.join(R, 'backup/string_tbl/string_tbl_jp.stb'))
    fr = stb.ler(os.path.join(R, 'backup/string_tbl/string_tbl_fr.stb'))
    pt = stb.ler(os.path.join(R, 'tribo/string_tbl/string_tbl_en.stb'))
    B = struct.unpack('>%dI' % len(en['strs']), en['dados'][0x440:0x440 + 4 * len(en['strs'])])
    os.makedirs(os.path.join(R, 'texto'), exist_ok=True)
    with open(os.path.join(R, 'texto/base.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('id\tchave\ta\tEN\tJP\tFR\tPT_tribo\n')
        for i in range(len(en['strs'])):
            a = en['baixos'][i][0]
            f.write('\t'.join([str(i), str(B[i]), '%08x' % a,
                               esc(en['strs'][i].decode('cp1252')),
                               esc(jp['strs'][i].decode('cp932', 'replace')),
                               esc(fr['strs'][i].decode('cp1252', 'replace')),
                               esc(pt['strs'][i].decode('cp1252'))]) + '\n')


if __name__ == '__main__':
    main()
