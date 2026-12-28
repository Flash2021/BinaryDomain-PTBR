"""Gera instalador/BinaryDomain_PTBR.iss (modelo comum dos instaladores Flash21, com lista de arquivos e SHA-1)
e copia os 3 arquivos traduzidos de saida/ para instalador/arquivos/. O LEIAME fica em instalador/LEIAME.txt (escrito à mão).
Antes: ferramentas/aplica.py (texto) e ferramentas/monta_2d.py (imagens).
Compilar: ISCC.exe BinaryDomain_PTBR.iss  (e /DTeste para o teste em cópia)."""
import hashlib, os, re, shutil, argparse

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
_ap = argparse.ArgumentParser(); _ap.add_argument('--versao', default='1.0'); VERSAO = _ap.parse_args().versao
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()

# (caminho no jogo, original guardado em backup/, traduzido em saida/)
ARQS = [('2d.par', 'backup/2d.par', 'saida/2d.par'),
        ('string_tbl/string_tbl_en.stb', 'backup/string_tbl/string_tbl_en.stb', 'saida/string_tbl/string_tbl_en.stb'),
        ('update/string_tbl_patch_en.stb', 'backup/update/string_tbl_patch_en.stb', 'saida/update/string_tbl_patch_en.stb')]

if os.path.isdir('instalador/arquivos'): shutil.rmtree('instalador/arquivos')
lista = []
for jogo, orig, pt in ARQS:
    d = os.path.join('instalador/arquivos', jogo)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(pt, d)
    o, p = sha(orig), sha(pt)
    assert o != p, jogo
    lista.append((jogo.replace('/', '\\'), o, p))

s = open('instalador/modelo/modelo_base.iss', encoding='utf-8-sig').read()
s = s.replace('#define AppVer "1.0"', f'#define AppVer "{VERSAO}"')


def t(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b)


def corta(a, b, novo=''):
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + novo + s[j:]


corta('; Instalador da', '\n#define AppVer', """; Instalador da tradução PT-BR de Binary Domain (Steam)
; Compilar: ISCC.exe BinaryDomain_PTBR.iss   (antes: ferramentas\\aplica.py, ferramentas\\monta_2d.py e ferramentas\\monta_instalador.py)
; Troca 3 arquivos: 2d.par (imagens), string_tbl\\string_tbl_en.stb e update\\string_tbl_patch_en.stb (textos; o português entra no lugar do inglês).
; Originais em PTBR_Traducao\\original. Desinstalar devolve os originais.
""")
t('"Scarygirl-PTBR"', '"BinaryDomain-PTBR"')
t('5C6A2F31-0000-4B8E-9D27-202370A1B0AA', 'DF9EAE80-0000-40A9-86F3-203750000BAA')
t('5C6A2F31-8E41-4B8E-9D27-202370A1B062', '27E1A1EE-5B0F-4D3F-8D79-E6E92FC6964C')
t('Scarygirl_Traducao', 'BinaryDomain_Traducao')
FIM = ('É só abrir o jogo pela Steam. O português entra no lugar do inglês (deixe o jogo em inglês na Steam, que é o padrão).%n%n'
       'Os comandos de voz pelo microfone continuam sendo falados em inglês.%n%n'
       'As conquistas da Steam e o jogo salvo não são afetados. Se a Steam restaurar os arquivos, execute este instalador de novo.')
corta('WelcomeLabel2=', 'BeveledLabel=', f"""WelcomeLabel2=Este assistente vai instalar em Binary Domain (versão Steam) a tradução para português do Brasil, feita do zero a partir do inglês, sem cortes nem suavizações.%n%nTextos: legendas da história e dos combates, Sistema de Consequências, menus, opções, tutoriais, loja, habilidades, fichas e conquistas, além das imagens com texto (menus, capítulos, armas, ações e telas do modo online), refeitas com as letras do próprio jogo.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel={FIM}
FinishedLabelNoIcons={FIM}
""")
linhas = ''.join(f"  Lista[{i}] := '{a}'; ShaO[{i}] := '{o}'; ShaP[{i}] := '{p}';\n" for i, (a, o, p) in enumerate(lista))
corta('procedure InitLista;', 'function JogoEm(Dir: String): Boolean;', f"""procedure InitLista;
begin
  if GetArrayLength(Lista) > 0 then exit;
  SetArrayLength(Lista, {len(lista)}); SetArrayLength(ShaO, {len(lista)}); SetArrayLength(ShaP, {len(lista)});
{linhas}end;

""")
corta('  GAMEDIR =', '  GUARDA =', "  GAMEDIR = 'Binary Domain';\n  GAMEEXE = 'BinaryDomain.exe';\n  PASTA = '';\n  GAM = '2d.par';\n")
t("DirExists(AddBackslash(Dir) + 'Maps\\eng');", "FileExists(AddBackslash(Dir) + 'string_tbl\\string_tbl_en.stb');")
t("'Selecione o executável de Scarygirl.'", "'Selecione o executável de Binary Domain.'")
t("'Scarygirl|'", "'Binary Domain|'")
t('Não encontrei os arquivos do jogo (pastas Games e Maps) na pasta do executável escolhido.',
  'Não encontrei os arquivos do jogo (2d.par e a pasta string_tbl) na pasta do executável escolhido.')
t('Scarygirl', 'Binary Domain')
assert not re.search(r'Scarygirl|narrador|Games e Maps|\.loc|\.gam\b', s), \
    re.findall(r'.*(?:Scarygirl|narrador|Games e Maps|\.loc|\.gam\b).*', s)
open('instalador/BinaryDomain_PTBR.iss', 'w', encoding='utf-8-sig').write(s)
assert open('instalador/LEIAME.txt', encoding='utf-8-sig').read().startswith(f'BINARY DOMAIN - TRADUÇÃO PT-BR v{VERSAO}')
print('ok', len(lista), 'arquivo(s)')
for x in lista: print(' ', x)
