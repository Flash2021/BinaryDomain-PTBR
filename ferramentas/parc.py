"""Leitor de PARC (Binary Domain / Yakuza 3), big-endian. Lista e extrai (com descompressão SLLZ/'yakuza')."""
import struct, sys, os

def listar(d):
    assert d[:4] == b'PARC', d[:4]
    nfo, ofo, nfi, ofi = struct.unpack('>4I', d[0x10:0x20])
    pastas = [d[0x20 + 64 * i:0x20 + 64 * i + 64].split(b'\0')[0].decode('latin-1') for i in range(nfo)]
    nomes_base = 0x20 + 64 * nfo
    finfo = []
    for i in range(nfo):
        a, b, nf, fo, *_ = struct.unpack('>8I', d[ofo + 32 * i:ofo + 32 * i + 32])
        finfo.append((a, b, nf, fo))
    arqs = []
    for i in range(nfi):
        flag, tam, tamc, off, *_ = struct.unpack('>8I', d[ofi + 32 * i:ofi + 32 * i + 32])
        nome = d[nomes_base + 64 * i:nomes_base + 64 * i + 64].split(b'\0')[0].decode('latin-1')
        arqs.append(dict(i=i, nome=nome, flag=flag, tam=tam, tamc=tamc, off=off))
    return pastas, finfo, arqs

if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    p, f, a = listar(d)
    print('pastas', p[:20])
    for x in a[:200]: print(x['nome'], hex(x['flag']), x['tam'], x['tamc'])
    print(len(a), 'arquivos')


def sllz(c):
    """SLLZ v1 (igual ao ParTool): o próximo byte de flags é lido logo depois do 8º bit, antes dos dados."""
    assert c[:4] == b'SLLZ'
    import struct as s
    fmt = '<' if c[4] == 0 else '>'
    assert c[5] == 1, c[5]
    hs, = s.unpack(fmt + 'H', c[6:8])
    usz, csz = s.unpack(fmt + 'II', c[8:16])
    out = bytearray()
    i = hs
    flags = c[i]; i += 1; nb = 8
    while len(out) < usz:
        bit = flags & 0x80
        flags = (flags << 1) & 0xFF; nb -= 1
        if nb == 0:
            flags = c[i]; i += 1; nb = 8
        if bit:
            t = c[i] | (c[i + 1] << 8); i += 2
            dist = 1 + (t >> 4); cnt = 3 + (t & 0xF)
            st = len(out) - dist
            for k in range(cnt):
                out.append(out[st + k])
        else:
            out.append(c[i]); i += 1
    return bytes(out[:usz])


def extrair(d, a):
    raw = d[a['off']:a['off'] + a['tamc']]
    if a['flag'] & 0x80000000:
        r = sllz(raw)
        assert len(r) == a['tam']
        return r
    return raw
