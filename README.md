# Binary Domain — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/BinaryDomain-PTBR/releases/latest)** (`BinaryDomain_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o `BinaryDomain.exe` na pasta do jogo).
3. Abra o jogo pela Steam com o idioma em **English** (o padrão). O português entra no lugar do inglês; as vozes podem continuar em inglês ou japonês.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

> **Comandos de voz:** o reconhecimento de voz do jogo só entende inglês. Fale os comandos em inglês ("Fire!", "Charge!", "Regroup!"...), mesmo com o jogo em português.
>
> **Tela-título:** o ícone com "?" em "APERTE [?] PARA JOGAR" é a tecla do Start (por padrão, Backspace). Isso também acontece no jogo original em inglês.

## Sobre a tradução

Tradução **nova, feita do zero**, com instalador próprio (não usa nenhum arquivo nem programa de traduções antigas). A base é o **inglês**, o idioma das vozes; nas cenas em que os personagens japoneses conversam entre si, o texto foi revisado com o japonês original. Cada personagem mantém o seu jeito de falar (o Cain continua formal e cheio de francês: "monsieur", "oui", "s'il vous plaît"), sem cortes nem suavizações.

- Todas as legendas da história e das conversas em combate, com as respostas do Sistema de Consequências
- Menus, opções, tutoriais, loja, habilidades (nanomáquinas), armas, fichas de personagens, robôs e locais, dicas, conquistas e modo online
- Imagens com texto refeitas com as letras e as cores do próprio jogo: tela-título e menus, dificuldades, títulos e cartelas dos capítulos, nomes das armas, ações de combate, créditos, loja, inventário, habilidades, salvar/carregar, pausa, fim de jogo, avisos de botão, tutoriais e telas do modo online

Continuam no original: os logotipos, o vídeo promocional da tela-título, os nomes de modelos de armas e robôs, o nome de dificuldade SURVIVOR (também o apelido do Dan), algumas telas de imagem do modo online e o que a Steam mostra fora do jogo. A tradução não mexe nos controles nem nos ícones de botão.

![Tela-título: original e tradução](docs/comparacao/titulo.png)

![Menu principal: original e tradução](docs/comparacao/menu.png)

![Armas: original e tradução](docs/comparacao/armas.png)

![Ações de combate: original e tradução](docs/comparacao/acoes.png)

![Abertura: original e tradução](docs/comparacao/abertura.png)

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

Tudo o que é preciso para refazer ou corrigir a tradução, menos os arquivos do jogo (é só ter o jogo instalado pela Steam).

| Pasta | Conteúdo |
|---|---|
| `texto/` | A tradução no formato das ferramentas (`pt/lote_*.txt`: `ref|português`), as frases únicas do inglês (`unidades.tsv`), o texto original de cada entrada (`base.tsv`: inglês, japonês e francês), os lotes de trabalho, as cenas com inglês e japonês lado a lado e o glossário com a ficha e o jeito de falar de cada personagem, quem fala em cada código de fala e as cenas em japonês |
| `traducao/` | A mesma tradução em uma tabela só para leitura: `pt.tsv` (`ref`, chave, inglês, japonês e português) e o glossário |
| `texturas/` | `trabalhos.tsv`: cada texto de imagem (posição, original, tradução, alfabeto e ajustes) |
| `imagens/` | As texturas com texto: `original/` e `pt/` (PNG) |
| `docs/` | Comparações original x tradução, as notas técnicas (`notas_tecnicas.md`: formato dos arquivos, descobertas e cuidados) e, em `steam/`, o texto e a capa do guia da Steam |
| `ferramentas/` | Scripts Python: leitura e gravação das tabelas de texto (`stb.py`), pacotes PARC (`parc.py`, `parc_grava.py`), DXT5 (`dxt.py`), as imagens com texto (`tex_bd.py`, alfabetos tirados das letras do próprio jogo em `alfabetos/`), conferência dos lotes, montagem e teste do instalador |
| `instalador/` | Script do Inno Setup, modelo, LEIAME e imagens do instalador |

Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como refazer a tradução a partir daqui

Requer Windows, Python 3.12 (`pip install -r requirements.txt`), Inno Setup 6 e o jogo instalado pela Steam **sem** a tradução.

1. `python ferramentas/copia_originais.py "C:/Program Files (x86)/Steam/steamapps/common/Binary Domain"` — copia `2d.par`, `string_tbl/*.stb` e `update/string_tbl_patch_en.stb` para `backup/` e confere a assinatura. Se a Steam tiver atualizado o jogo, ele avisa.
2. Corrija o que precisar em `texto/pt/lote_*.txt` (`\n` = quebra de linha; mantenha os códigos `{tNN}` e `[[...]]`). `python ferramentas/confere.py` confere todos os lotes (códigos, quebras de linha, restos de "tu"...). Para trocar linhas pelo `ref`: `python ferramentas/util/fixa.py N < arquivo` com linhas `ref|português`.
3. `python ferramentas/aplica.py` — grava o texto no lugar do inglês em `saida/string_tbl/string_tbl_en.stb` e `saida/update/string_tbl_patch_en.stb`.
4. Imagens: `python ferramentas/extrai_2d.py` (tira de `backup/2d.par` as texturas originais para `trabalho/2d/`), `python ferramentas/tex_bd.py` (refaz as texturas de `texturas/trabalhos.tsv` em `trabalho/2d_pt/`, com prévias em `trabalho/previa/`; dá para passar parte do nome para refazer só uma) e `python ferramentas/monta_2d.py` (monta `saida/2d.par`).
5. `python ferramentas/monta_instalador.py` (com `--versao 1.1` para mudar a versão) — atualiza as assinaturas no `.iss` e copia os 3 arquivos de `saida/` para `instalador/arquivos/`. Se mudar a versão, atualize também o cabeçalho do `instalador/LEIAME.txt`.
6. Compile `instalador/BinaryDomain_PTBR.iss` no Inno Setup 6 (`ISCC.exe`); o instalador sai em `instalador/saida/`. Para testar numa cópia do jogo, compile também com `/DTeste` e rode `ferramentas/testa.sh` (Git Bash).

Para voltar ao original, desinstale ou use "Verificar integridade dos arquivos" na Steam.

## Aviso

Tradução feita por fã, gratuita e sem vínculo com a SEGA.
Binary Domain é um jogo da SEGA (Ryu Ga Gotoku Studio); os direitos do jogo, dos textos originais e das imagens originais pertencem a ela.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
