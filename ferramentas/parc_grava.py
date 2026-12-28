"""Grava PARC (Binary Domain): troca arquivos dentro de um PAR (sem compressão, flag 0) e
remonta o 2d.par anexando os PAR internos alterados no fim (resto do arquivo intacto)."""
import struct
import parc

AL = 0x800
def _al(n): return (n + AL - 1) // AL * AL

def troca(d, trocas):
    """d = bytes de um PAR; trocas = {nome: bytes novos}. Devolve PAR novo; arquivos não trocados
    mantêm os bytes (comprimidos ou não) e o flag originais."""
    _, _, arqs = parc.listar(d)
    nfo, ofo, nfi, ofi = struct.unpack('>4I', d[0x10:0x20])
    falta = set(trocas) - {a['nome'] for a in arqs}
    assert not falta, falta
    ini = min(a['off'] for a in arqs) if arqs else _al(len(d))
    cab = bytearray(d[:ini])
    dados = bytearray(); pos = ini
    for a in sorted(arqs, key=lambda a: a['off']):
        e = ofi + 32 * a['i']
        flag, tam, tamc, off, at, z1, z2, ts = struct.unpack('>8I', d[e:e + 32])
        if a['nome'] in trocas:
            raw = trocas[a['nome']]; flag = 0; tam = tamc = len(raw)
        else:
            raw = d[off:off + tamc]
        struct.pack_into('>8I', cab, e, flag, tam, tamc, pos, at, z1, z2, ts)
        dados += raw + b'\0' * (_al(len(raw)) - len(raw)); pos += _al(len(raw))
    return bytes(cab + dados)

def remonta(d, novos):
    """d = 2d.par original; novos = {nome do PAR interno: bytes}. Anexa no fim e reaponta."""
    _, _, arqs = parc.listar(d)
    nfo, ofo, nfi, ofi = struct.unpack('>4I', d[0x10:0x20])
    por = {a['nome']: a for a in arqs}
    out = bytearray(d); out += b'\0' * (_al(len(out)) - len(out))
    for nome, raw in novos.items():
        a = por[nome]; e = ofi + 32 * a['i']
        flag, tam, tamc, off, at, z1, z2, ts = struct.unpack('>8I', d[e:e + 32])
        pos = len(out)
        struct.pack_into('>8I', out, e, 0, len(raw), len(raw), pos, at, z1, z2, ts)
        out += raw + b'\0' * (_al(len(raw)) - len(raw))
    return bytes(out)
