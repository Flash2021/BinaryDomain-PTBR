# Binary Domain PT-BR: glossário e ficha de personagens

**Base:** INGLÊS. O japonês só entra para revisar as cenas em que os personagens
japoneses conversam entre si (ex.: C1_0250, o comissário e a polícia; C3_0710, Kurosawa e o policial).
Tradução feita do zero; nenhum texto de traduções antigas é usado.

**Marcação de fala em japonês:** as legendas originais NÃO marcam isso (nem no EN, nem no JP).
A versão em inglês tem dublagem inglesa completa (CS_VOICE.cpk), inclusive dos personagens japoneses;
o áudio japonês fica separado em CS_VOICE_J.cpk (nenhum arquivo é igual entre os dois).

## Regras gerais
- Só PT-BR; sem "tu" e sem ênclise lusitana; personagem formal = "você" culto.
- Ênclise ("Segurem-nos", "deixá-los") só na boca de quem fala formal: Cain, Charlie e oficiais. Personagem informal fala como no Brasil ("Segurem eles", "Deixa eu...").
- Comandos de voz ficam em inglês, entre aspas ("fire", "charge", "regroup"): o reconhecimento de voz do jogo só entende inglês.
- Nomes de conquistas e de itens usam o mesmo termo (ex.: "Mestre da Bomba Remota" = item "Bomba Remota").
- Sem censura: palavrão, insulto, violência e morte com o mesmo peso do original.
- Manter intactos: `{t123}` (tempo da legenda, inclusive no meio da linha), `\n`, `[[KIGOU:...]]`, `%d`, `%s`, `%08x`.
- Quebras de linha: seguir o desenho do inglês (mesmo nº de linhas); linha de legenda até ~60 caracteres.
- Honoríficos e palavras estrangeiras do original ficam: "Daniel-san", "monsieur", "oui", "mon ami".
- Caixa alta só onde o inglês usa caixa alta.
- Apóstrofo sempre `'`, nunca `´`. Reticências: manter o caractere do original (… ou ...).

## Personagens (gênero, voz, tratamento)
IDs das falas de jogo (10 dígitos/5 dígitos 4Xnnn): 41=Big Bo, 42=Faye, 43=Charlie, 44=Rachael (segue a ordem dos rótulos 11–14).
Faye: "estou/está/para", sem "tô/tá/pra". Rachael: solta, "tô/tá", "garoto". Charlie: culto, "está", imperativo formal.

**Quem fala pelo código da chave:**
- Falas de combate de 10 dígitos (10XXXXXXXX): o ÚLTIMO dígito é o falante — 1 Bo, 2 Faye, 3 Charlie, 4 Rachael, 5 Cain, 6 Shindo, 7 Kurosawa, 9 NPC/sistema.
- Nos grupos de fala, o 2º dígito do grupo é o personagem, na mesma ordem (igual aos rótulos 11–17).
- Grupo 205N/206N: N = falante; 2057 = Kurosawa; 2068 = Base (QG).
- 900xxx = respostas do Sistema de Consequências (o que o Dan responde pelo microfone/menu).

**Cain:** fica como na versão em inglês (formal e cheio de francês), mesmo o japonês não tendo o francês.

**Cenas em que os japoneses conversam entre si** (revisadas com o japonês do `base.tsv`): C1_0250 (comissário e polícia), C2_0480 (porteiro e Yuki), C3_0710 (Kurosawa e o policial), C4_0860, C4_1260 e parte de C5_1340. Nas falas de Kurosawa em C5_1340 dirigidas ao Dan, vale o inglês. As legendas originais não marcam quando a fala é em japonês; a dublagem inglesa cobre todos, e o áudio japonês fica em CS_VOICE_J.cpk.

| Personagem | Gênero | Origem | Jeito de falar |
|---|---|---|---|
| Dan Marshall ("Survivor") | M | EUA, sargento de 1ª classe | Confiante, piadista, informal ("cara", "beleza"). Chamado de "sargento", "Survivor", "ianque". |
| Roy "Big Bo" Boateng | M | EUA, sargento de 1ª classe | Gírias, fala solta: "irmão"/"mano" (brother), "aí"/"ô" (yo), "tá", "pra", "cê" antes de verbo. Chama Dan de "Danny Boy", "Dan-o". |
| Charles "Charlie" Gregory | M | Reino Unido, comandante, ex-MI6 | Britânico polido e irônico; "você" culto, sem gíria. Chama Dan de "ianque". |
| Rachael Townsend | F | Reino Unido, tenente, ex-MI6, demolição | Durona, sarcástica, direta. |
| Faye Lee | F | China, tenente do Exército de Libertação Popular | Fria e profissional; depois se aproxima de Dan. |
| Cain (CN-7) | robô, voz M | França | Educado, cheio de francês: "monsieur", "oui", "mon ami", "s'il vous plaît". |
| Akira Shindo | M | Japão, líder da Resistência | Firme, decidido. |
| Yoshiki | M | Japão, Resistência (é robô) | Braço direito de Shindo. |
| Kurosawa | M | Japão, detetive do Departamento de Polícia do Ministério | Durão, faro de "cão"; chamado de "sargento" pelo policial. |
| Policial (Constable) | M | Japão | Jovem, inexperiente, auxiliar de Kurosawa. |
| Comissário (Commissioner) | M | Japão | Chefe da polícia (本部長). |
| Yoji Amada | M | Japão, fundador da Amada Corp. | Velho, solene, filosófico. |
| Mifune | M | Japão, chefe yakuza de Shibuya | Malandro, pragmático. |
| Yuki | F | Japão, 15 anos | Ousada, líder de um grupo de jovens. |
| Major Philips (HQ / Base) | M | EUA | Militar, comando. |
| Jean | M | França (Rust Crew francesa) | |
| Alexander Bergen | M | EUA, CEO da Bergen Corp. | |
| Presidente | M | EUA, 55º presidente | |

## Termos
| Inglês | PT-BR | Obs. |
|---|---|---|
| Beetle 1/2/3 (indicativo de rádio) | Beetle 1/2/3 | mantido, é o que a voz diz |
| Rust Crew(s) | Rust Crew | nome próprio (JP ラストクルー) |
| Hollow Child / Hollow Children | Hollow Child / Hollow Children | nome próprio (JP ホロウチルドレン) |
| Survivor (apelido) | Survivor | apelido; "the Survivor" = "o Survivor" |
| IRTA | IRTA | Associação Internacional de Tecnologia Robótica |
| International Robotics Technology Association | Associação Internacional de Tecnologia Robótica | |
| New Geneva Convention | Nova Convenção de Genebra | |
| Geneva Code | Código de Genebra | |
| Clause 21 / Article 21 | Cláusula 21 / Artigo 21 | |
| New Order | Nova Ordem | |
| National Order Restoration | Restauração da Ordem Nacional | |
| Ministry of Homeland Affairs | Ministério do Interior | 内務省; "Homeland Affairs" sozinho = "Interior"/"o Ministério" |
| the Ministry | o Ministério | |
| Resistance | Resistência | |
| Upper City | Cidade Alta | |
| Lower City | Cidade Baixa | |
| Flood Zone | Zona Alagada | |
| slums | favelas / periferia | |
| seawall | dique | 大堤防 |
| Amada Corporation / Amada Corp. | Amada Corporation / Amada Corp. | nome da empresa |
| Bergen Corp. | Bergen Corp. | |
| scrap-head(s) | lata-velha / latas-velhas | gíria para robô |
| Yankee / Yank | ianque | |
| Sergeant | sargento | maiúscula só no começo da frase |
| HQ | QG | "Base" = "Base" |
| Shock Burst | Rajada de Choque | |
| Bosonic Cells | Células Bosônicas | moeda |
| Bosonic Charge | Carga Bosônica | |
| Consequence System | Sistema de Consequências | |
| Trust | Confiança | |
| first aid kit | kit de primeiros socorros | |
| Medi-Pouch | Bolsa Médica | |
| nanomachine | nanomáquina | |
| Grand Lancer, Spider, etc. | igual | nomes de robôs ficam |
| Commissioner | Comissário | |
| Constable | Policial | |
| Intelligence Office | Departamento de Inteligência | |
| Agro-Center | Agrocentro | |
| Treatment Tank | Tanque de Tratamento | |
| NC Vessel | Navio NC | |
| Chapel | Capela | |
| Frankenstein Complex | Complexo de Frankenstein | |
| Hybrid | Híbrido | |
