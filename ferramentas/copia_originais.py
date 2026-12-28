"""Copia do jogo instalado (versão Steam, SEM a tradução) para backup/ os arquivos que a tradução usa:
2d.par (imagens), string_tbl/*.stb (textos de todos os idiomas; o japonês serve de referência) e
update/string_tbl_patch_en.stb. Confere 2d.par e os dois .stb do inglês pela assinatura (SHA-1) guardada no instalador.
Uso: python ferramentas/copia_originais.py "C:/Program Files (x86)/Steam/steamapps/common/Binary Domain"
Se a assinatura não bater, o jogo foi atualizado pela Steam (ou ainda está com a tradução instalada): o script avisa."""
import glob, hashlib, os, re, shutil, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2:
    raise SystemExit(__doc__)
J = sys.argv[1]
if not (os.path.isfile(os.path.join(J, 'BinaryDomain.exe')) and os.path.isfile(os.path.join(J, '2d.par'))):
    raise SystemExit(f'Não achei o BinaryDomain.exe e o 2d.par em {J}')
iss = open(os.path.join(R, 'instalador', 'BinaryDomain_PTBR.iss'), encoding='utf-8-sig').read()
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
ok = True
copiar = ['2d.par', 'update/string_tbl_patch_en.stb'] + \
         ['string_tbl/' + os.path.basename(f) for f in sorted(glob.glob(os.path.join(J, 'string_tbl', '*.stb')))]
for rel in copiar:
    a = os.path.join(J, rel)
    m = re.search(r"Lista\[\d+\] := '%s'; ShaO\[\d+\] := '([0-9a-f]+)'; ShaP\[\d+\] := '([0-9a-f]+)'"
                  % re.escape(rel.replace('/', '\\')), iss)
    if m:
        h = sha(a)
        if h == m.group(2):
            raise SystemExit(f'{rel} está com a tradução instalada. Desinstale a tradução '
                             '(ou use "Verificar integridade dos arquivos" na Steam) e rode de novo.')
        if h != m.group(1):
            print(f'ATENÇÃO: {rel} é diferente da versão da tradução (o jogo foi atualizado?).')
            ok = False
    dst = os.path.join(R, 'backup', rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(a, dst)
print(len(copiar), 'arquivos copiados para backup/')
if not ok:
    print('A tradução precisa ser conferida antes de gerar o instalador.')
    sys.exit(1)
print('Assinaturas conferem com a versão da tradução.')
