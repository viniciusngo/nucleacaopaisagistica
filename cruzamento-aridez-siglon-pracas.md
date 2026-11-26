# Tarefa: cruzar o mapa de aridez de Londrina com o SIGLON e as praças em adoção

> Brief para rodar no Claude Code. Coloque este arquivo numa pasta de trabalho
> (ex.: `~/mestrado/aridez/`) junto com `aridez_londrina_municipio.csv` e peça:
> "Leia o cruzamento-aridez-siglon-pracas.md e execute."

## Contexto

Pesquisa de mestrado em arquitetura (PPU UEM/UEL): **paisagismo e iluminação como partido de
projeto do espaço público**, com Londrina como campo de aplicação. O 1º passo do método
("onde intervir") já foi feito: um **índice de aridez urbana** (0–100) numa grade de 500 m.

- Arquivo: `aridez_londrina_municipio.csv` (459 células, separador vírgula)
- Colunas: `aridez, calor_n, semverde_n, LST_C, NDVI, frac_construida, frac_arvores, lat, lon`
- `lat/lon` = centro da célula (WGS84). A grade foi gerada em **EPSG:31982 (SIRGAS 2000 / UTM 22S)**
  com células de 500 m. Para recriar os quadrados: converter o centro para 31982 e fazer ±250 m.
- Índice = média de calor da superfície (Landsat 8/9, verões 2021/22–2025/26), falta de verde
  (NDVI Sentinel-2) e fração construída (ESA WorldCover 2021).
- Manchas mais áridas (índice ≥ 85): 1 Centro/Vila Nova/Jd. Agari/Jamaica · 2 Parigot de Souza ·
  3 Cinco Conjuntos · 4 Antares/Jd. Morumbi · 5 Cafezal/Jd. Del Rey · 6–8 parques industriais.

**Pergunta deste passo:** nas áreas mais áridas, quais espaços públicos (praças, áreas verdes,
fundos de vale) existem, em que estado estão (árvores, câmeras), e quais estão ou podem entrar
em programas de adoção/parceria? Isso vai apontar os **3 casos** do mestrado.

## Ambiente

- Python 3 com `geopandas`, `shapely`, `pyproj`, `requests`, `pandas`, `matplotlib`, `folium`
  (instale o que faltar).
- Estrutura: `dados/brutos/` (downloads), `dados/processados/`, `saidas/`.
- Não versionar nada sensível. Tudo aqui é dado público.

## Passo 1 — Inventariar o SIGLON (não chutar nomes de camada)

Servidor ArcGIS REST da Prefeitura: `https://geo.londrina.pr.gov.br/server/rest/services`

1. Liste o catálogo com `?f=pjson` (pastas e serviços). Em 26/11/2026 havia 49 pastas, entre elas:
   `abertos_zoneamento`, `abertos_sist_transporte`, `abe_limites`, `abe_perfil`,
   `abe_planejamento_urbano`, `abe_sistema_ambiental`, `BBB_SistemaAmbiental`, `BBB_Cartografico`,
   `IPPUL`, `PlanoDiretor`, `Publico`, `Portal_Publico`, `PortalAmbiental`, `SMAA`.
   Serviços na raiz: `Arborização_Urbana_MIL1`, `SemaInvetarioArboreoProverde2017` (FeatureServer),
   `Vegetação_e_Unidades_de_Conservação`, `Unidades_de_Conservação_MIL1`,
   `Divisão_Territorial_de_Londrina___Lei_13_718` (FeatureServer), `SmdsNovoCamerasSeguranca`
   (FeatureServer), `SMCPatrimHistoricoPublico`.
2. Percorra **todas** as pastas (`/<pasta>?f=pjson`) e cada serviço (`/<pasta>/<serviço>/MapServer?f=pjson`)
   e monte `dados/brutos/siglon_catalogo.csv` com: pasta, serviço, id da camada, nome, tipo de
   geometria, nº de feições (`/query?where=1=1&returnCountOnly=true&f=json`).
   Algumas pastas são intranet e vão negar acesso: registre e siga em frente.
3. No catálogo, procure camadas cujo nome contenha: `praça|praca|area verde|área verde|lazer|
   parque|fundo de vale|APP|logradouro|equipamento|arboriz|árvore|ilumin|poste|câmera`.
   **Mostre a lista e me pergunte quais usar antes de baixar tudo.**

## Passo 2 — Baixar as camadas escolhidas

- Use `/<camada>/query?where=1=1&outFields=*&outSR=4326&f=geojson`, paginando com
  `resultOffset` / `resultRecordCount` (respeite `maxRecordCount` do serviço).
- Pausa de ~1 s entre requisições. Salve cada uma em `dados/brutos/<nome>.geojson`.
- Prioridade:
  1. **Praças / áreas verdes / áreas de lazer** (polígonos) ← essencial
  2. **Divisão territorial** (regiões e sub-regiões, Lei 13.718/2023) ← para agregar e nomear
  3. **Inventário arbóreo** (`SemaInvetarioArboreoProverde2017`) ou `Arborização_Urbana_MIL1`
  4. **Câmeras de segurança** (`SmdsNovoCamerasSeguranca`) ← proxy de vigilância e uso noturno
  5. Iluminação pública / postes, **se existir** camada aberta
  6. Limite municipal / perímetro urbano (para trocar o limite FAO/GAUL usado na grade)

## Passo 3 — Áreas de adoção / parceria

Em Londrina não encontrei um programa chamado "Adote uma Praça" com lista pública. O que existe:
- **Termos de Cooperação via CMTU-LD**, com base no **Decreto Municipal nº 817/2017**.
  Exemplo: Chamamento Público CMTU nº 004/2025 (parques infantis inclusivos), áreas:
  Praça Nishinomiya (nº 300); Aterro do Lago Igapó (R. Prof. Joaquim de Matos Barreto, 1330);
  praça ao lado do CRAS Norte A, Conj. José Giordano (Av. Saul Elkind, 4992).
  Fonte: https://cmtu.londrina.pr.gov.br/images/conteudo/2025/edc004-2025.pdf
- Programa **Comemora Londrina** (CODEL, Lei 13.494/2022), para decoração de áreas públicas.

Tarefas:
1. Procure no site da CMTU (`cmtu.londrina.pr.gov.br`), no Jornal Oficial e no repositório
   (`repositorio.londrina.pr.gov.br`) outros chamamentos e termos de cooperação para
   praças/áreas públicas (busque "termo de cooperação", "adoção", "Decreto 817").
2. Confirme se existe um programa formal de adoção de praças em Londrina, com qual lei/decreto e
   qual secretaria. **Não invente:** se não achar, registre "não encontrado".
3. Monte `dados/processados/pracas_adocao.csv` com: nome, endereço, programa, instrumento,
   ano, situação (ofertada / adotada / desconhecida), fonte (URL).
4. Geocodifique pelo nome da praça cruzando com a camada de praças do SIGLON. Use o endereço
   (Nominatim, 1 req/s, com User-Agent) só se não houver match. Marque `geocod_metodo`.
5. Se você (usuário) tiver uma lista própria de praças adotadas, coloque em
   `dados/brutos/adocao_usuario.csv`, e ela tem prioridade.

## Passo 4 — Cruzamentos

Tudo em EPSG:31982 para medir áreas e distâncias.

1. **Grade de aridez**: recriar os quadrados de 500 m a partir do CSV.
2. **Praças × aridez**: para cada praça/área verde, `aridez` da célula onde está o centróide,
   área (m²), região/sub-região, nº de árvores dentro e num buffer de 50 m, nº de câmeras a 100 m.
3. **Aridez × oferta de espaço público** por célula: m² de praça/área verde por célula e
   distância até a praça mais próxima (centro da célula → borda da praça).
   Destacar **"desertos áridos"**: aridez ≥ 85 **e** nenhuma praça a 400 m (~5 min a pé).
4. **Por região/sub-região** (Lei 13.718): aridez média, % de células ≥ 85, m² de praça por
   célula, nº de praças, nº de praças em adoção.
5. **Ranking de candidatas a caso**: praças em células com aridez ≥ 75, com coluna de escala
   (bolso < 1.000 m²; bairro 1.000–10.000 m²; parque/fundo de vale > 10.000 m²). Ponderar:
   aridez (40%), carência no entorno (30%), viabilidade (adoção/parceria existente = bônus, 30%).
   Deixe os pesos como parâmetros no topo do script.

## Passo 5 — Saídas (em `saidas/`)

- `mapa_aridez_pracas.html`: mapa folium com a grade colorida, praças (cor por situação de
  adoção), câmeras e árvores (camadas liga/desliga) e popups com os atributos.
- `mapa_aridez_pracas.png`: versão estática para o pré-projeto (com legenda, escala e norte).
- `pracas_x_aridez.csv`, `regioes_resumo.csv`, `candidatas_casos.csv`.
- `RELATORIO.md`: método em 1 parágrafo, fontes com URL e data de acesso, tabela das 10
  melhores candidatas (pelo menos uma por escala), "desertos áridos" e limitações.

## Cuidados

- Confira o CRS de cada camada (`spatialReference` no pjson); o SIGLON pode servir em 31982 ou 4674.
- Não troque silenciosamente o limite municipal. Se usar o do SIGLON, recalcule quais células
  entram e avise a diferença.
- Os nomes de bairro do mapa de aridez vieram do OpenStreetMap; use a divisão territorial do
  SIGLON como referência oficial.
- Registre no relatório o que **não** foi encontrado (ex.: camada de iluminação pública aberta).
- Antes de concluir, abra o PNG e confira legenda, rótulos e se as praças caem no lugar certo.
