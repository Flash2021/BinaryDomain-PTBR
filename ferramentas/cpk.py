"""Leitor mínimo de CPK (CRI) para listar arquivos (TOC). Uso: cpk.py arquivo.cpk [caminho_interno ...]"""
import struct, sys


def utf(b):
    assert b[:4] == b'@UTF', b[:4]
    size, = struct.unpack('>I', b[4:8])
    t = b[8:8 + size]
    _, rows_off, str_off, data_off, name_off, ncol, rowlen, nrows = struct.unpack('>HHIIIHHI', t[:24])

    def s(o):
        e = t.index(b'\0', str_off + o)
        return t[str_off + o:e].decode('cp932', 'replace')

    def val(tipo, buf, p):
        f = {0: '>B', 1: '>b', 2: '>H', 3: '>h', 4: '>I', 5: '>i', 6: '>Q', 7: '>q', 8: '>f'}
        if tipo in f:
            sz = struct.calcsize(f[tipo]); return struct.unpack(f[tipo], buf[p:p + sz])[0], sz
        if tipo == 0xA:
            o, = struct.unpack('>I', buf[p:p + 4]); return s(o), 4
        if tipo == 0xB:
            o, l = struct.unpack('>II', buf[p:p + 8]); return (data_off + o, l), 8
        raise ValueError(tipo)

    cols = []
    p = 24
    for _ in range(ncol):
        fl = t[p]; nm, = struct.unpack('>I', t[p + 1:p + 5]); p += 5
        st, tp = fl & 0xF0, fl & 0x0F
        const = None
        if st == 0x30:
            const, sz = val(tp, t, p); p += sz
        cols.append((s(nm), st, tp, const))
    out = []
    for r in range(nrows):
        q = rows_off + r * rowlen
        row = {}
        for nm, st, tp, const in cols:
            if st == 0x50:
                v, sz = val(tp, t, q); q += sz
                row[nm] = v
            elif st == 0x30:
                row[nm] = const
            else:
                row[nm] = None
        out.append(row)
    return out, t


def listar(d, base=0):
    assert d[base:base + 4] == b'CPK '
    h, _ = utf(d[base + 0x10:])
    h = h[0]
    toc = h['TocOffset']
    content = h.get('ContentOffset') or toc
    rows, _ = utf(d[base + toc + 0x10:])
    arqs = []
    for r in rows:
        nome = ((r.get('DirName') or '') + '/' + (r.get('FileName') or '')).lstrip('/')
        off = base + min(toc, content) + r['FileOffset']
        arqs.append(dict(nome=nome, off=off, tam=r['FileSize'], ext=r.get('ExtractSize'), id=r.get('ID')))
    return arqs


if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    a = listar(d)
    for path in sys.argv[2:]:
        x = [y for y in a if y['nome'].endswith(path)][0]
        a = listar(d, x['off'])
    for x in a:
        print(x['nome'], x['tam'], x['ext'])
