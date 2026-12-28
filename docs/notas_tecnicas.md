# Notas técnicas — Binary Domain PT-BR

Descobertas feitas durante a tradução, para quem for corrigir ou continuar o trabalho.

## Texto (`string_tbl/*.stb`)
- Formato STRB, documentado e lido/gravado por `ferramentas/stb.py` (ida e volta conferida byte a byte).
- 23.288 entradas, 16.553 frases únicas em inglês (cerca de 770 mil caracteres); 14.198 têm voz (campo `a` ≠ 0).
- Texto em cp1252 (a fonte das legendas, `inochi_ascii_p`, tem ã, õ, ç e todos os acentos). O japonês (`string_tbl_jp.stb`) é cp932 e está na mesma ordem de entradas do inglês.
- O deslocamento do texto tem 20 bits: o texto inteiro precisa caber em 1 MiB (o PT ocupa 797.216 bytes).
- Os bits 4..11 de cada entrada são iguais em todos os idiomas: o gravador os copia do inglês. Zerá-los quebra coisas no jogo.
- O português vai no lugar do inglês (`string_tbl_en.stb`). Há também `update/string_tbl_patch_en.stb` (4 frases), traduzido junto.
- Largura das legendas: em `inochi_ascii_p.fpd`, a largura do caractere `c` é o byte `21 + c`. A maior linha em PT ocupa cerca de 87% da tela.
- A lógica do jogo (lua.par, db.par) não compara nenhum texto em inglês; só `voice_command.par` contém frases (é a gramática do reconhecimento de voz, que não deve ser mexida).

## Imagens (`2d.par`)
- `2d.par` é um pacote PARC com outros PARC dentro. As texturas são DDS DXT5.
- `ferramentas/parc_grava.py` troca um arquivo dentro de um PAR interno (sem compressão) e anexa o PAR novo no fim do `2d.par`. `monta_2d.py` faz isso para todas as texturas de `trabalho/2d_pt` e confere o resultado.
- `ESPELHOS` em `monta_2d.py`: o predefinido de botões do PS3 tem cópia própria de `2d_button_hold_e.dds`; ela recebe a mesma tradução do Xbox 360.
- Os ícones de botão (`2d_button*`, `kigou` do `font.par`) não são tocados: controles e predefinições de ícones continuam iguais ao original.
- No PC, a tela-título e a barra VOLTAR/OK desenham só pedaços fixos da textura, do tamanho da palavra em inglês: tinta fora deles aparece como pontinhos soltos. Por isso existe a opção `clipx=a,b` do `tex_bd.py` (PRESS 634–715, BUTTON 812–916, BACK 2–48), junto com `maxw`.
- O ícone "?" em "APERTE [?] PARA JOGAR" aparece para qualquer tecla do teclado ligada ao Start, também no jogo original sem tradução. Quem desenha é o executável, então não dá para corrigir sem mexer no exe.
- Alfabetos montados com as letras do próprio jogo: `ferramentas/alfabetos_bd.py` (`larga`, `larga_min`, `cond_negrito`, `sans_new`). Nas amostras, sempre `sx=1`, senão a normalização do traço estreita as letras.
- `tex_bd.py`: rodar com `OPENBLAS_NUM_THREADS=1` se faltar memória. As opções estão descritas no começo do arquivo.

## Testar no jogo
- Rodar `BinaryDomain.exe` direto pula o diálogo "Jogar/Configurar" da Steam. Modo janela 1280x720 em `BinaryDomainConfiguration.exe`.
- `ferramentas/util/foto_janela.py` captura só a janela do jogo (PrintWindow), sem foco nem teclas.
- O jogo ignora mensagens de teclado enviadas à janela: para ver telas além do título, é preciso jogar.

## Ainda em inglês (de propósito)
Logotipos, o vídeo promocional da tela-título (`advertise.sfd`), nomes de modelos de armas e robôs, a dificuldade SURVIVOR (é também o apelido do Dan) e algumas telas de imagem do modo online (`net_1st_menu`, `net_class`, `net_room`...), que podem ser feitas numa versão futura.
