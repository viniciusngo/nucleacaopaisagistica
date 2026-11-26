# Cruzamento aridez × SIGLON × praças em adoção — Londrina

*Gerado por `scripts/06_relatorio.py` em 26/11/2026. Passo 2 do método ("onde intervir" → "com o quê / com quem").*

## Método (resumo)

A grade de aridez urbana (459 células de 500 m, índice 0–100) foi recriada em SIRGAS 2000 / UTM 22S (EPSG:31982)
a partir dos centros do CSV (desvio do reticulado < 1 m) e cruzada com camadas abertas do SIGLON. Como **espaço
público de permanência** usou-se a camada *CMTU Dir Oper – Áreas verdes* (cadastro municipal de áreas públicas),
filtrada para `TIPO` ∈ {PRAÇA, ÁREA PÚBLICA, FUNDO DE VALE} (descartados canteiros, rotatórias, laterais, vielas,
lotes e equipamentos), somada às 6 Unidades de Conservação: 878 espaços
(525 praça, 209 área pública (verde/livre), 138 fundo de vale, 6 parque / unidade de conservação). Para cada espaço, calculou-se: a aridez da célula do
ponto interno, a área, a região da Lei 13.718/2023, as árvores do Inventário Proverde 2017 dentro e num buffer de
50 m, as câmeras municipais a 100 m e a situação de adoção. A adoção vem da camada
*CMTU – Boa Praça* do SIGLON e do Chamamento CMTU 004/2025, ligados ao espaço pela posição. Por célula, mediram-se os
m² de espaço público e a distância do centro à borda da praça mais próxima. **"Deserto árido"** = aridez ≥ 85
e nenhuma **praça** a 400 m; a versão "estrita" exige nenhum espaço público de qualquer categoria. O
**ranking** considera espaços com aridez ≥ 75 e área ≥ 200 m² e pondera aridez
(40%; normalizada entre 75 e o máximo), carência (30%; 1 − percentil
dos m² de outros espaços públicos num raio de 400 m) e viabilidade (30%; adotada = 1,0;
ofertada = 0,7; adotada com vigência vencida = 0,6; mantida pela CMTU-LD = 0,3; nenhuma = 0). Pesos e limiares estão
no topo de `scripts/04_cruzamentos.py`.

## Resultados principais

- **220 espaços candidatos** (aridez ≥ 75): 164 bairro, 38 bolso, 18 parque/fundo de vale.
- **16 "desertos áridos"** (≥ 85 sem praça a 400 m). Na versão estrita,
  **6**, concentrados no Centro/Vila Nova/Vila Brasil, no Parque das Indústrias Leves e no Leonor.
- **Adoção é rara justamente onde é mais árido.** O Programa Boa Praça tem 162 áreas mapeadas: 63
  adotadas com termo vigente, 38 com vigência vencida no cadastro,
  48 mantidas pela CMTU-LD e 13 sem adotante. A maioria são
  **canteiros e rotatórias** em eixos comerciais (JK, Higienópolis, Gleba Palhano). Entre os 878
  espaços de permanência, só 12
  aparecem como adotados.
- **Região Central**: a mais árida (média 78.9; 51.7% das células ≥ 85)
  e a que concentra as adoções. **Norte 2** (Parigot de Souza, Cinco Conjuntos): muitas praças, porém áridas e quase
  sem adoção (ver tabela por região).

## Top 10 candidatas a caso (pelo menos uma por escala)

| # | rank geral | nome | escala | área (m²) | aridez | região / bairro | árv. dentro / +50 m | câmeras 100 m | esp. público 400 m (m²) | adoção | pontuação |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Praça – Rua Acre (Centro) | bolso | 652 | 97.5 | Central / Centro | 3 / 40 | 0 | 8713 | adotada (vigência vencida no cadastro) (Igreja Nova Aliança), termo 15/2024 | 80.1 |
| 2 | 2 | Área Pública – S/ Logradouro (Do Cafe) | bairro | 2.986 | 91.8 | Norte 2 / Parigot | 0 / 0 | 0 | 10360 | ofertada | 72.4 |
| 3 | 3 | Praça – Rua Grajaú (Vila Nalin) | bairro | 3.906 | 95.4 | Central / Vila Nova | 4 / 89 | 0 | 0 | — | 64.1 |
| 4 | 4 | Área Pública – Rua Aracaju (Vila Shimabokuro) | bolso | 692 | 95.0 | Central / Vila Nova | 7 / 79 | 1 | 281 | — | 63.3 |
| 5 | 5 | Área Pública – Avenida Arcebispo Dom Geraldo Fernandes (Vila Conceicao 1) | bolso | 281 | 95.0 | Central / Vila Nova | 1 / 47 | 1 | 692 | — | 62.8 |
| 6 | 6 | Praça – S/ Logradouro (Parigot De Souza 3) | bairro | 2.797 | 95.6 | Norte 2 / Parigot | 0 / 0 | 0 | 3531 | — | 62.4 |
| 7 | 7 | Praça – Rua Luiz Delfino (Shangri - La A) | bairro | 2.595 | 80.8 | Central / Shangri-lá | 0 / 25 | 1 | 13743 | adotada (Instituto Adventista Sul Brasileira), termo 023/2025 | 61.0 |
| 8 | 8 | Praça – S/ Logradouro (Vila Yara) | bolso | 631 | 93.0 | Leste 1 / Ideal | 0 / 0 | 0 | 381 | — | 59.7 |
| 9 | 9 | Praça – Avenida Rio Branco (Jardim Agari) | bairro | 1.293 | 94.1 | Central / Shangri-lá | 0 / 7 | 0 | 3733 | — | 59.4 |
| 10 | 20 | Praça – Rua Firmino Lemes De Oliveira (Parque Das Industrias) | parque/fundo de vale | 15.703 | 90.5 | Sul 1 / São Lourenço | 0 / 0 | 0 | 3152 | — | 54.0 |

*A 10ª posição foi ocupada pela melhor da escala "parque/fundo de vale" (rank geral 20), para garantir
uma candidata por escala. A escala é definida só pela área do polígono; por isso uma praça de 15 mil m² entra como
"parque".*

**Leitura para a escolha dos 3 casos** (sugestão, para discutir):
1. **Bolso, com parceria existente** — *Praça da Rua Acre (Centro)*, adotada pela Igreja Nova Aliança (Termo 15/2024,
   vigência vencida no cadastro, a confirmar), na célula mais árida do Centro (97,5).
2. **Bairro, sem parceria, Norte** — *Praça sem logradouro em Parigot de Souza 3* (95,6), ou a *área pública ofertada
   no Chamamento 004/2025* junto ao CRAS Norte A (localização aproximada, ver Limitações).
3. **Parque/fundo de vale** — *Praça da R. Firmino Lemes de Oliveira (Parque das Indústrias, 15,7 mil m², aridez 90,5)*,
   o *fundo de vale da R. Eládio Yanes Peres (Norte 2, aridez 95,3)* ou a *praça da Av. Santos Dumont (Vila Operária,
   23 mil m²)*, que é a **Praça Nishinomiya**, ofertada no Chamamento 004/2025 para parque infantil inclusivo.

### Três melhores por escala

| escala | rank na escala | rank geral | nome | área (m²) | aridez | regiao | adoção | pontuação |
|---|---|---|---|---|---|---|---|---|
| bairro | 1 | 2 | Área Pública – S/ Logradouro (Do Cafe) | 2986 | 91.8 | Norte 2 | ofertada | 72.4 |
| bairro | 2 | 3 | Praça – Rua Grajaú (Vila Nalin) | 3906 | 95.4 | Central | — | 64.1 |
| bairro | 3 | 6 | Praça – S/ Logradouro (Parigot De Souza 3) | 2797 | 95.6 | Norte 2 | — | 62.4 |
| bolso | 1 | 1 | Praça – Rua Acre (Centro) | 652 | 97.5 | Central | adotada (vigência vencida no cadastro) | 80.1 |
| bolso | 2 | 4 | Área Pública – Rua Aracaju (Vila Shimabokuro) | 692 | 95.0 | Central | — | 63.3 |
| bolso | 3 | 5 | Área Pública – Avenida Arcebispo Dom Geraldo Fernandes (Vila Conceicao 1) | 281 | 95.0 | Central | — | 62.8 |
| parque/fundo de vale | 1 | 20 | Praça – Rua Firmino Lemes De Oliveira (Parque Das Industrias) | 15703 | 90.5 | Sul 1 | — | 54.0 |
| parque/fundo de vale | 2 | 34 | Praça – Avenida Santos Dumont (Vila Operaria) | 23234 | 78.8 | Leste 2 | ofertada | 48.4 |
| parque/fundo de vale | 3 | 45 | Fundo De Vale – Rua Eladio Yanes Peres | 15106 | 95.3 | Norte 2 | — | 44.6 |

## "Desertos áridos" (aridez ≥ 85 e nenhuma praça a 400 m)

| cel_id | aridez | regiao | bairro | dist. praça (m) | dist. qualquer esp. público (m) | espaço público mais próximo | lat | lon | estrito (sem nenhum espaço público a 400 m) |
|---|---|---|---|---|---|---|---|---|---|
| C002 | 98.5 | Leste 1 | Parque das Indústrias Leves | 912.0 | 786.0 | Fundo De Vale – Rua Ortigueira (Lindoia) | -23.29109 | -51.12957 | sim |
| C005 | 98.3 | Oeste 2 | Leonor | 401.0 | 401.0 | Praça – Rua Oleo Pardo (Jad Leonor) | -23.29554 | -51.19803 | sim |
| C015 | 95.3 | Norte 2 | Cinco Conjuntos | 437.0 | 376.0 | Área Pública – Rua Rudolf Keilhold (Cj. Hab. Semiramis Barros Braga I) | -23.25946 | -51.14421 |  |
| C017 | 95.0 | Central | Vila Nova | 439.0 | 185.0 | Área Pública – Rua Aracaju (Vila Shimabokuro) | -23.30009 | -51.1687 |  |
| C028 | 92.3 | Norte 2 | Cinco Conjuntos | 516.0 | 58.0 | Área Pública – S/ Logradouro (Conjunto Habitacional Luis De Sa) | -23.25495 | -51.1442 |  |
| C036 | 91.0 | Central | Vila Nova | 429.0 | 429.0 | Praça – Rua Grajaú (Vila Nalin) | -23.29557 | -51.16869 | sim |
| C043 | 90.5 | Leste 1 | Parque das Indústrias Leves | 605.0 | 579.0 | Área Pública – Rua Rutilo (Sao Gabriel) | -23.29109 | -51.13446 | sim |
| C044 | 90.4 | Central | Centro | 663.0 | 489.0 | Área Pública – Acesso Avenida Dez De Dezembro | -23.31817 | -51.15405 | sim |
| C047 | 90.3 | Norte 2 | Alpes | 517.0 | 305.0 | Fundo De Vale – Rua Edmur Elias Neder | -23.29105 | -51.16869 |  |
| C048 | 90.2 | Central | Vila Brasil | 576.0 | 496.0 | Área Pública – Acesso Avenida Dez De Dezembro | -23.32268 | -51.15405 | sim |
| C049 | 90.1 | Norte 2 | Alpes | 511.0 | 368.0 | Área Pública – Avenida Henrique Mansano (Gleba Jacutinga) | -23.28203 | -51.1589 |  |
| C059 | 88.7 | Central | Centro | 440.0 | 324.0 | Área Pública – Rua Professor Joao Candido (Ipiranga) | -23.31816 | -51.16383 |  |
| C063 | 88.5 | Central | Centro | 523.0 | 204.0 | Área Pública – Avenida Rio De Janeiro (Gpl Lote 128-B 128-B-1) | -23.31816 | -51.15894 |  |
| C085 | 85.9 | Central | Centro | 582.0 | 36.0 | Área Pública – Avenida Martiniano Do Valle Filho (Gleba Patrimonio Londrina) | -23.31366 | -51.14915 |  |
| C086 | 85.9 | Oeste 2 | Leonor | 464.0 | 150.0 | Área Pública – Avenida Cruzeiro Do Sul (Jardim Leste Oeste) | -23.29553 | -51.20292 |  |
| C094 | 85.2 | Central | Centro | 464.0 | 145.0 | Área Pública – Rua Amapa (Recreio) | -23.30461 | -51.15892 |  |

Nesses lugares a intervenção não é "requalificar a praça": é **criar** espaço público (lote vago, recuo, rua,
estacionamento) ou **reforçar a arborização viária**.

## Resumo por região (Lei 13.718/2023)

| região | células | aridez média | % células ≥85 | m² praça/célula | m² esp. público/célula | nº praças | nº espaços públicos | nº espaços em adoção | nº ofertados | áreas Boa Praça adotadas (todas) | desertos (estrito) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Central | 58 | 78.9 | 51.7 | 3418.3 | 7087.4 | 61 | 98 | 3 | 0 | 49.0 | 3 |
| Norte 2 | 107 | 63.3 | 28.0 | 5867.4 | 10908.4 | 156 | 275 | 0 | 1 | 5.0 | 0 |
| Sul 1 | 29 | 63.1 | 17.2 | 4487.2 | 13781.8 | 39 | 52 | 1 | 0 | 4.0 | 0 |
| Leste 2 | 52 | 62.2 | 15.4 | 4438.7 | 9339.3 | 71 | 112 | 1 | 1 | 3.0 | 0 |
| Oeste 2 | 80 | 60.0 | 17.5 | 4915.7 | 7013.8 | 67 | 89 | 6 | 1 | 16.0 | 1 |
| Leste 1 | 42 | 59.6 | 14.3 | 2568.7 | 5821.6 | 32 | 70 | 0 | 3 | 2.0 | 2 |
| Norte 1 | 7 | 55.6 | 0.0 | 1916.9 | 3471.6 | 7 | 12 | 0 | 0 | 0.0 | 0 |
| (fora das regiões) | 5 | 54.8 | 0.0 | 538.0 | 538.0 | 21 | 37 | 0 | 0 | 0.0 | 0 |
| Sul 3 | 26 | 50.7 | 0.0 | 2525.5 | 4337.0 | 25 | 40 | 0 | 0 | 16.0 | 0 |
| Sul 2 | 21 | 47.7 | 14.3 | 3975.3 | 6842.8 | 30 | 54 | 0 | 0 | 0.0 | 0 |
| Norte 3 | 4 | 45.3 | 0.0 | 0.0 | 0.0 | 0 | 3 | 0 | 0 | 0.0 | 0 |
| Oeste 1 | 28 | 42.3 | 3.6 | 2382.2 | 5539.6 | 16 | 36 | 1 | 0 | 5.0 | 0 |

*A camada oficial de "Regiões" já vem subdividida (Norte 1–3, Sul 1–3, Leste 1–2, Oeste 1–2, Central); não há camada
aberta de "sub-regiões" além dessa. As 5 células fora das regiões estão fora do perímetro urbano da sede.*

## Programas de adoção / parceria — o que existe

| Programa | Base legal | Executor | Situação | Fonte |
|---|---|---|---|---|
| **Programa Boa Praça** (adoção de praças, canteiros, jardins, rotatórias) | Lei Municipal 10.966/2010 (art. 29) e **Decreto 817/2017**; Edital de Credenciamento — Ato Executivo 288/2017-CMTU | **CMTU-LD** | **Programa formal, ativo.** Termo de Cooperação com vigência máxima de 2 anos, prorrogável (art. 17); placa de identificação como contrapartida (art. 10); termos publicados no site e no Jornal Oficial | [página](https://cmtu.londrina.pr.gov.br/index.php/boa-praca.html) · [Decreto 817/2017](https://cmtu.londrina.pr.gov.br/images/conteudo/2023/Decreto_817_2017_Boa_Pra%C3%A7a.pdf) · [Edital 288/2017](https://cmtu.londrina.pr.gov.br/images/conteudo/2023/Edital_de_Credenciamento_288_2017_Boa_Pra%C3%A7a_.pdf) · [termos vigentes](https://cmtu.londrina.pr.gov.br/index.php/boa-praca/8-assuntos/2112-termo-cooperacao-vigente-boa-praca.html) · [mapa SIGLON](https://geo.londrina.pr.gov.br/portal/apps/webappviewer/index.html?id=27a12430f469471d933b9e7c78e98a9a) |
| Chamamento CMTU **004/2025** — parques infantis inclusivos | Decreto 817/2017; Lei 10.966/2010 | CMTU-LD | 3 áreas ofertadas: Praça Nishinomiya; Aterro do Lago Igapó; praça ao lado do CRAS Norte A (Conj. José Giordano) | [edital](https://cmtu.londrina.pr.gov.br/images/conteudo/2025/edc004-2025.pdf) |
| **Comemora Londrina** | Lei 13.494/2022; Decreto 1.266/2022 | CODEL | Decoração temporária de áreas públicas em datas comemorativas; **não é adoção de praça**, não entrou no cruzamento | [Edital 02/2023](https://codel.londrina.pr.gov.br/images/CHAMAMENTO_P%C3%9ABLICO_EDITAL_02_2023_-_Para_Publica%C3%A7%C3%A3o_Site_da_Codel.pdf) |
| "Adote uma Praça" | — | — | **Não encontrado** com esse nome em Londrina (o equivalente local é o Boa Praça) | — |

`dados/processados/pracas_adocao.csv` tem 165 linhas (162 do Boa Praça + 3 do Chamamento 004/2025). Dos
94 termos citados no cadastro, 77 foram ligados ao PDF publicado pela
CMTU (pelo número/ano). Nenhuma lista própria (`dados/brutos/adocao_usuario.csv`) foi fornecida.

## Fontes (acesso em 26/11/2026)

- Índice de aridez: `aridez_londrina_municipio.csv` (elaboração própria; Landsat 8/9, Sentinel-2, ESA WorldCover 2021).
- SIGLON — ArcGIS REST da Prefeitura: <https://geo.londrina.pr.gov.br/server/rest/services>
  - Áreas verdes (CMTU): `CMTUInternet/CMTUDirOperServicos/MapServer/0`
  - Boa Praça (CMTU): `CMTUGeral/CmtuBoaPraca/MapServer/0` (pasta **não listada** no catálogo raiz; achada pelo webmap do portal)
  - Unidades de Conservação: `Vegetação_e_Unidades_de_Conservação/MapServer/0`
  - Regiões / Bairros / Perímetro urbano sede (Lei 13.718/2023): `Divisão_Territorial_de_Londrina___Lei_13_718/MapServer/11, 10, 12`
  - Limite municipal IAT 2026: `Portal_Publico/Limites_do_Município_de_Londrina/MapServer/5`
  - Inventário arbóreo Proverde 2017: `SemaInvetarioArboreoProverde2017/MapServer/0` (41.077 árvores)
  - Câmeras de segurança (SMDS): `SmdsNovoCamerasSeguranca/MapServer/0` (91 pontos)
  - Contexto (baixados, não usados no ranking): `Gerais/ZoneamentoInterativo/MapServer/24` (ZE4 Fundos de Vale, Lei 12.236/2015) e `/25` (Praça, canteiros e outros, Lei 12.236/2015)
- CMTU-LD — Boa Praça, Decreto 817/2017, Edital 288/2017, termos de cooperação e Chamamento 004/2025 (links acima).
- CODEL — Comemora Londrina (link acima).
- Geocodificação de apoio: Nominatim/OpenStreetMap (2 endereços).
- Catálogo completo: `dados/brutos/siglon_catalogo.csv` (473 linhas; 419 camadas com contagem; 17
  pastas e 1 serviço negados por exigirem login/intranet).

## O que NÃO foi encontrado / limitações

- **Iluminação pública / postes:** nenhuma camada aberta no SIGLON. As pastas que poderiam tê-la (ex.: `SiglonIntranet`, `PlanoDiretor`,
  `BBB_Cartografico`, `int_drenagem_urbana`) exigem login. Pedir à SMOP ou à concessionária de iluminação pública.
- **Camada só de "praças":** não existe. O cadastro de Áreas verdes da CMTU é o mais completo, mas `ÁREA PÚBLICA`
  mistura áreas verdes e áreas livres sem uso; confirmar em campo ou por imagem antes de escolher um caso.
- **Geometria do Boa Praça:** o serviço devolve só atributos, sem geometria. A posição de cada área é o **retângulo
  envolvente** (via `returnExtentOnly`). A área exata vem do campo `AREAM2`.
- **Situação "ofertada":** para as 13 áreas do Boa Praça com `SOBADOCAO = 2` ("Não" no mapa do programa), interpretei
  "listada pela CMTU como disponível, sem adotante". O Decreto 817 (art. 4) diz que cabe à CMTU indicar as áreas disponíveis.
- **Vigência:** "vencida no cadastro" compara `VIGENCIACO` com 26/11/2026. Termos prorrogados podem não estar atualizados no SIGLON.
- **Chamamento 004/2025:** Praça Nishinomiya e Aterro do Igapó foram geocodificados pelo endereço (Nominatim), sem
  correspondência por nome no SIGLON. A "praça ao lado do CRAS Norte A" é **aproximada**: área pública mais próxima do
  CRAS da Av. Saul Elkind (100 m, OBJECTID 805). É a candidata nº 2, então **verificar antes de usar**.
- **Árvores:** o Proverde 2017 é um inventário de arborização **viária** (calçadas), com 9 anos. "0 árvores dentro"
  significa "nenhuma árvore inventariada", não "praça sem árvore". Não baixei as 123 mil árvores isoladas do
  Paranacidade 2021, sem espécie; ficam para uma próxima rodada, se necessário.
- **Câmeras:** só 91 pontos, sem data. Servem como indicador fraco de vigilância/uso noturno.
- **Limite municipal:** a grade **não foi recortada**. Das 459 células, 458
  têm o centro dentro do limite municipal IAT 2026 e 454 dentro do perímetro
  urbano da sede (Lei 13.718). A diferença é pequena: 1 e 5 células.
- **Zoneamento:** a camada "Praça, canteiros e outros" é da Lei 12.236/2015 (revogada). O zoneamento vigente (2024) não
  tem classe de praça. Por isso usei o cadastro da CMTU.
- **Distância** = euclidiana até a borda, não por rede de ruas. O tempo a pé real é maior.
- Nomes de bairro do mapa de aridez (OSM) foram substituídos pela divisão territorial oficial (Lei 13.718).

## Arquivos

- `saidas/mapa_aridez_pracas.html` (interativo; camadas liga/desliga), `saidas/mapa_aridez_pracas.png`
- `saidas/pracas_x_aridez.csv` (878 espaços), `saidas/candidatas_casos.csv`, `saidas/regioes_resumo.csv`,
  `saidas/celulas_aridez.csv`
- `dados/processados/pracas_adocao.csv`, `dados/brutos/siglon_catalogo.csv`
- Reprodução: `scripts/01_catalogo_siglon.py` → `02_baixar_camadas.py` → `03_pracas_adocao.py` → `04_cruzamentos.py`
  → `05_mapas.py` → `06_relatorio.py` (ver `README.md`).
