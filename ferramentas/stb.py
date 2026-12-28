"""Leitura e gravação do string_tbl_*.stb do Binary Domain (formato STRB, big-endian).

Cabeçalho (0x10..0x40, 12 x u32):
  [0] flag de idioma (1 = alfabeto latino, 0 = jp)
  [1] 0x40  tabela A          [2] 0x440 tabela B   [3] nº de entradas (0x5af8)
  [4] tabela de strings (8 bytes por entrada)       [5] 0
  [6] tabela C   [7] nº de C  [8] início do texto   [9] tamanho do texto
  [10] tabela D  [11] tamanho de D
Entrada da tabela de strings: u32 (dados do jogo, mantido) + u32 (offset_no_texto << 12 | baixo12 mantido).
O texto é uma sequência de strings terminadas em \\x00; o offset 0 é a string vazia.
Só a tabela de strings, o texto e os campos [9] e o tamanho do arquivo (0x0c) mudam.
"""
import struct

ENC = {'jp': 'cp932'}


def enc_de(lang):
    return ENC.get(lang, 'cp1252')


def ler(caminho):
    d = open(caminho, 'rb').read()
    assert d[:4] == b'STRB'
    h = struct.unpack('>12I', d[0x10:0x40])
    n, tab, ini = h[3], h[4], h[8]
    ents = [struct.unpack('>II', d[tab + 8 * i: tab + 8 * i + 8]) for i in range(n)]
    texto = d[ini:]
    strs = []
    for a, b in ents:
        off = b >> 12
        fim = texto.index(b'\x00', off)
        strs.append(texto[off:fim])
    baixos = [(a, b & 0xFFF) for a, b in ents]
    return {'dados': d, 'cab': h, 'strs': strs, 'baixos': baixos}


def gravar(base, novas, caminho):
    """base = resultado de ler() do arquivo modelo; novas = lista de bytes (uma por entrada)."""
    d = bytearray(base['dados'])
    h = base['cab']
    n, tab, ini = h[3], h[4], h[8]
    assert len(novas) == n
    texto = bytearray(b'\x00')
    vistos = {b'': 0}
    offs = []
    for s in novas:
        assert b'\x00' not in s
        if s not in vistos:
            vistos[s] = len(texto)
            texto += s + b'\x00'
        offs.append(vistos[s])
    assert len(texto) < (1 << 20), 'texto passou de 1 MiB (limite do offset de 20 bits)'
    # alinhamento igual ao original (tamanho do texto múltiplo de 0x20)
    while len(texto) % 0x20:
        texto += b'\x00'
    out = d[:ini]
    for i, off in enumerate(offs):
        a, baixo = base['baixos'][i]
        struct.pack_into('>II', out, tab + 8 * i, a, (off << 12) | baixo)
    struct.pack_into('>I', out, 0x10 + 4 * 9, len(texto))
    out += texto
    struct.pack_into('>I', out, 0x0c, len(out))
    open(caminho, 'wb').write(out)
    return len(out)
