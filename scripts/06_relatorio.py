"""Gera saidas/RELATORIO.md a partir das saídas dos Passos 1–5."""
import json
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
BR, PR, OUT = R / "dados" / "brutos", R / "dados" / "processados", R / "saidas"
ACESSO = "26/11/2026"


def md(df):
    df = df.fillna("—")
    linhas = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    for _, r in df.iterrows():
        linhas.append("| " + " | ".join(str(v).replace("|", "/") for v in r.values) + " |")
    return "\n".join(linhas)


def main():
    meta = json.loads((PR / "meta_cruzamentos.json").read_text())
    cand = pd.read_csv(OUT / "candidatas_casos.csv")
    top = pd.read_csv(PR / "top10.csv")
    cel = pd.read_csv(OUT / "celulas_aridez.csv")
    reg = pd.read_csv(OUT / "regioes_resumo.csv")
    ad = pd.read_csv(PR / "pracas_adocao.csv")
    cat = pd.read_csv(BR / "siglon_catalogo.csv")
    import importlib.util
    spec = importlib.util.spec_from_file_location("c", R / "scripts" / "04_cruzamentos.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)

    t = top.assign(
        **{"#": range(1, len(top) + 1),
           "área (m²)": top.area_m2.round(0).astype(int).map("{:,}".format).str.replace(",", "."),
           "região / bairro": top.regiao.fillna("—") + " / " + top.bairro_lei13718.fillna("—"),
           "árv. dentro / +50 m": top.arv_dentro.astype(str) + " / " + top.arv_buffer50m.astype(str),
           "esp. público 400 m (m²)": top.m2_espaco_publico_400m.round(0).astype(int),
           "adoção": top.adocao_situacao.fillna("—") + top.adocao_adotante.map(lambda v: f" ({v})" if isinstance(v, str) else "")
                     + top.adocao_termo.map(lambda v: f", termo {v}" if isinstance(v, str) else "")})
    t = t[["#", "rank", "nome", "escala", "área (m²)", "aridez", "região / bairro", "árv. dentro / +50 m",
           "cameras_100m", "esp. público 400 m (m²)", "adoção", "pontuacao"]].rename(
        columns={"rank": "rank geral", "cameras_100m": "câmeras 100 m", "pontuacao": "pontuação"})

    esc = cand[cand.rank_na_escala <= 3][["escala", "rank_na_escala", "rank", "nome", "area_m2", "aridez", "regiao",
                                          "adocao_situacao", "pontuacao"]].sort_values(["escala", "rank_na_escala"])
    esc["area_m2"] = esc.area_m2.round(0).astype(int)

    d = cel[cel.deserto_arido_so_pracas][["cel_id", "aridez", "regiao", "bairro", "dist_praca_m",
                                         "dist_espaco_publico_m", "espaco_mais_proximo", "lat", "lon"]] \
        .sort_values("aridez", ascending=False)
    d["estrito (sem nenhum espaço público a 400 m)"] = (d.dist_espaco_publico_m > c.RAIO_DESERTO).map({True: "sim", False: ""})

    rr = reg.copy()
    rr["regiao"] = rr.regiao.fillna("(fora das regiões)")
    rr = rr[["regiao", "celulas", "aridez_media", "pct_cel_ge85", "m2_praca_por_cel", "m2_espaco_publico_por_cel",
             "n_pracas", "n_espacos", "n_em_adocao", "n_ofertadas", "boapraca_areas_adotadas", "desertos_aridos"]]
    rr.columns = ["região", "células", "aridez média", "% células ≥85", "m² praça/célula", "m² esp. público/célula",
                  "nº praças", "nº espaços públicos", "nº espaços em adoção", "nº ofertados", "áreas Boa Praça adotadas (todas)",
                  "desertos (estrito)"]

    sit = ad.situacao.value_counts().to_dict()
    n_err_pasta = cat.obs.fillna("").str.startswith("ERRO pasta").sum()
    n_err_serv = cat.obs.fillna("").str.startswith("ERRO serviço").sum()
    n_cam = cat[cat.n_feicoes.astype(str).str.match(r"^\d+$")].shape[0]

    txt = f"""# Cruzamento aridez × SIGLON × praças em adoção — Londrina

*Gerado por `scripts/06_relatorio.py` em {ACESSO}. Passo 2 do método ("onde intervir" → "com o quê / com quem").*

## Método (resumo)

A grade de aridez urbana (459 células de 500 m, índice 0–100) foi recriada em SIRGAS 2000 / UTM 22S (EPSG:31982)
a partir dos centros do CSV (desvio do reticulado < 1 m) e cruzada com camadas abertas do SIGLON. Como **espaço
público de permanência** usou-se a camada *CMTU Dir Oper – Áreas verdes* (cadastro municipal de áreas públicas),
filtrada para `TIPO` ∈ {{PRAÇA, ÁREA PÚBLICA, FUNDO DE VALE}} (descartados canteiros, rotatórias, laterais, vielas,
lotes e equipamentos), somada às 6 Unidades de Conservação: {meta['n_espacos']} espaços
({', '.join(f'{v} {k}' for k, v in meta['categorias'].items())}). Para cada espaço, calculou-se: a aridez da célula do
ponto interno, a área, a região da Lei 13.718/2023, as árvores do Inventário Proverde 2017 dentro e num buffer de
{c.BUFFER_ARVORES} m, as câmeras municipais a {c.RAIO_CAMERAS} m e a situação de adoção. A adoção vem da camada
*CMTU – Boa Praça* do SIGLON e do Chamamento CMTU 004/2025, ligados ao espaço pela posição. Por célula, mediram-se os
m² de espaço público e a distância do centro à borda da praça mais próxima. **"Deserto árido"** = aridez ≥ {c.LIM_ARIDO}
e nenhuma **praça** a {c.RAIO_DESERTO} m; a versão "estrita" exige nenhum espaço público de qualquer categoria. O
**ranking** considera espaços com aridez ≥ {c.LIM_CANDIDATA} e área ≥ {c.AREA_MIN_CANDIDATA} m² e pondera aridez
({c.PESO_ARIDEZ:.0%}; normalizada entre {c.LIM_CANDIDATA} e o máximo), carência ({c.PESO_CARENCIA:.0%}; 1 − percentil
dos m² de outros espaços públicos num raio de {c.RAIO_CARENCIA} m) e viabilidade ({c.PESO_VIABILIDADE:.0%}; adotada = 1,0;
ofertada = 0,7; adotada com vigência vencida = 0,6; mantida pela CMTU-LD = 0,3; nenhuma = 0). Pesos e limiares estão
no topo de `scripts/04_cruzamentos.py`.

## Resultados principais

- **{len(cand)} espaços candidatos** (aridez ≥ {c.LIM_CANDIDATA}): {', '.join(f'{v} {k}' for k, v in cand.escala.value_counts().items())}.
- **{meta['desertos_so_pracas']} "desertos áridos"** (≥ {c.LIM_ARIDO} sem praça a {c.RAIO_DESERTO} m). Na versão estrita,
  **{meta['desertos']}**, concentrados no Centro/Vila Nova/Vila Brasil, no Parque das Indústrias Leves e no Leonor.
- **Adoção é rara justamente onde é mais árido.** O Programa Boa Praça tem 162 áreas mapeadas: {sit.get('adotada', 0)}
  adotadas com termo vigente, {sit.get('adotada (vigência vencida no cadastro)', 0)} com vigência vencida no cadastro,
  {sit.get('manutenção CMTU-LD', 0)} mantidas pela CMTU-LD e {sit.get('ofertada', 0) - 3} sem adotante. A maioria são
  **canteiros e rotatórias** em eixos comerciais (JK, Higienópolis, Gleba Palhano). Entre os {meta['n_espacos']}
  espaços de permanência, só {meta['adocao'].get('adotada', 0) + meta['adocao'].get('adotada (vigência vencida no cadastro)', 0)}
  aparecem como adotados.
- **Região Central**: a mais árida (média {reg.loc[reg.regiao == 'Central', 'aridez_media'].iloc[0]}; {reg.loc[reg.regiao == 'Central', 'pct_cel_ge85'].iloc[0]}% das células ≥ 85)
  e a que concentra as adoções. **Norte 2** (Parigot de Souza, Cinco Conjuntos): muitas praças, porém áridas e quase
  sem adoção (ver tabela por região).

## Top 10 candidatas a caso (pelo menos uma por escala)

{md(t)}

*A 10ª posição foi ocupada pela melhor da escala "parque/fundo de vale" (rank geral {top.iloc[-1]['rank']}), para garantir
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

{md(esc.rename(columns={'rank_na_escala': 'rank na escala', 'rank': 'rank geral', 'area_m2': 'área (m²)', 'adocao_situacao': 'adoção', 'pontuacao': 'pontuação'}))}

## "Desertos áridos" (aridez ≥ {c.LIM_ARIDO} e nenhuma praça a {c.RAIO_DESERTO} m)

{md(d.rename(columns={'dist_praca_m': 'dist. praça (m)', 'dist_espaco_publico_m': 'dist. qualquer esp. público (m)', 'espaco_mais_proximo': 'espaço público mais próximo'}))}

Nesses lugares a intervenção não é "requalificar a praça": é **criar** espaço público (lote vago, recuo, rua,
estacionamento) ou **reforçar a arborização viária**.

## Resumo por região (Lei 13.718/2023)

{md(rr)}

*A camada oficial de "Regiões" já vem subdividida (Norte 1–3, Sul 1–3, Leste 1–2, Oeste 1–2, Central); não há camada
aberta de "sub-regiões" além dessa. As 5 células fora das regiões estão fora do perímetro urbano da sede.*

## Programas de adoção / parceria — o que existe

| Programa | Base legal | Executor | Situação | Fonte |
|---|---|---|---|---|
| **Programa Boa Praça** (adoção de praças, canteiros, jardins, rotatórias) | Lei Municipal 10.966/2010 (art. 29) e **Decreto 817/2017**; Edital de Credenciamento — Ato Executivo 288/2017-CMTU | **CMTU-LD** | **Programa formal, ativo.** Termo de Cooperação com vigência máxima de 2 anos, prorrogável (art. 17); placa de identificação como contrapartida (art. 10); termos publicados no site e no Jornal Oficial | [página](https://cmtu.londrina.pr.gov.br/index.php/boa-praca.html) · [Decreto 817/2017](https://cmtu.londrina.pr.gov.br/images/conteudo/2023/Decreto_817_2017_Boa_Pra%C3%A7a.pdf) · [Edital 288/2017](https://cmtu.londrina.pr.gov.br/images/conteudo/2023/Edital_de_Credenciamento_288_2017_Boa_Pra%C3%A7a_.pdf) · [termos vigentes]({'https://cmtu.londrina.pr.gov.br/index.php/boa-praca/8-assuntos/2112-termo-cooperacao-vigente-boa-praca.html'}) · [mapa SIGLON](https://geo.londrina.pr.gov.br/portal/apps/webappviewer/index.html?id=27a12430f469471d933b9e7c78e98a9a) |
| Chamamento CMTU **004/2025** — parques infantis inclusivos | Decreto 817/2017; Lei 10.966/2010 | CMTU-LD | 3 áreas ofertadas: Praça Nishinomiya; Aterro do Lago Igapó; praça ao lado do CRAS Norte A (Conj. José Giordano) | [edital](https://cmtu.londrina.pr.gov.br/images/conteudo/2025/edc004-2025.pdf) |
| **Comemora Londrina** | Lei 13.494/2022; Decreto 1.266/2022 | CODEL | Decoração temporária de áreas públicas em datas comemorativas; **não é adoção de praça**, não entrou no cruzamento | [Edital 02/2023](https://codel.londrina.pr.gov.br/images/CHAMAMENTO_P%C3%9ABLICO_EDITAL_02_2023_-_Para_Publica%C3%A7%C3%A3o_Site_da_Codel.pdf) |
| "Adote uma Praça" | — | — | **Não encontrado** com esse nome em Londrina (o equivalente local é o Boa Praça) | — |

`dados/processados/pracas_adocao.csv` tem {len(ad)} linhas (162 do Boa Praça + 3 do Chamamento 004/2025). Dos
{ad.termo.notna().sum()} termos citados no cadastro, {ad.termo_pdf.notna().sum()} foram ligados ao PDF publicado pela
CMTU (pelo número/ano). Nenhuma lista própria (`dados/brutos/adocao_usuario.csv`) foi fornecida.

## Fontes (acesso em {ACESSO})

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
- Catálogo completo: `dados/brutos/siglon_catalogo.csv` ({len(cat)} linhas; {n_cam} camadas com contagem; {n_err_pasta}
  pastas e {n_err_serv} serviço negados por exigirem login/intranet).

## O que NÃO foi encontrado / limitações

- **Iluminação pública / postes:** nenhuma camada aberta no SIGLON. As pastas que poderiam tê-la (ex.: `SiglonIntranet`, `PlanoDiretor`,
  `BBB_Cartografico`, `int_drenagem_urbana`) exigem login. Pedir à SMOP ou à concessionária de iluminação pública.
- **Camada só de "praças":** não existe. O cadastro de Áreas verdes da CMTU é o mais completo, mas `ÁREA PÚBLICA`
  mistura áreas verdes e áreas livres sem uso; confirmar em campo ou por imagem antes de escolher um caso.
- **Geometria do Boa Praça:** o serviço devolve só atributos, sem geometria. A posição de cada área é o **retângulo
  envolvente** (via `returnExtentOnly`). A área exata vem do campo `AREAM2`.
- **Situação "ofertada":** para as 13 áreas do Boa Praça com `SOBADOCAO = 2` ("Não" no mapa do programa), interpretei
  "listada pela CMTU como disponível, sem adotante". O Decreto 817 (art. 4) diz que cabe à CMTU indicar as áreas disponíveis.
- **Vigência:** "vencida no cadastro" compara `VIGENCIACO` com {ACESSO}. Termos prorrogados podem não estar atualizados no SIGLON.
- **Chamamento 004/2025:** Praça Nishinomiya e Aterro do Igapó foram geocodificados pelo endereço (Nominatim), sem
  correspondência por nome no SIGLON. A "praça ao lado do CRAS Norte A" é **aproximada**: área pública mais próxima do
  CRAS da Av. Saul Elkind (100 m, OBJECTID 805). É a candidata nº 2, então **verificar antes de usar**.
- **Árvores:** o Proverde 2017 é um inventário de arborização **viária** (calçadas), com 9 anos. "0 árvores dentro"
  significa "nenhuma árvore inventariada", não "praça sem árvore". Não baixei as 123 mil árvores isoladas do
  Paranacidade 2021, sem espécie; ficam para uma próxima rodada, se necessário.
- **Câmeras:** só 91 pontos, sem data. Servem como indicador fraco de vigilância/uso noturno.
- **Limite municipal:** a grade **não foi recortada**. Das 459 células, {meta['limites'].get('limite_municipal_iat2026')}
  têm o centro dentro do limite municipal IAT 2026 e {meta['limites'].get('perimetro_urbano_sede')} dentro do perímetro
  urbano da sede (Lei 13.718). A diferença é pequena: 1 e 5 células.
- **Zoneamento:** a camada "Praça, canteiros e outros" é da Lei 12.236/2015 (revogada). O zoneamento vigente (2024) não
  tem classe de praça. Por isso usei o cadastro da CMTU.
- **Distância** = euclidiana até a borda, não por rede de ruas. O tempo a pé real é maior.
- Nomes de bairro do mapa de aridez (OSM) foram substituídos pela divisão territorial oficial (Lei 13.718).

## Arquivos

- `saidas/mapa_aridez_pracas.html` (interativo; camadas liga/desliga), `saidas/mapa_aridez_pracas.png`
- `saidas/pracas_x_aridez.csv` ({meta['n_espacos']} espaços), `saidas/candidatas_casos.csv`, `saidas/regioes_resumo.csv`,
  `saidas/celulas_aridez.csv`
- `dados/processados/pracas_adocao.csv`, `dados/brutos/siglon_catalogo.csv`
- Reprodução: `scripts/01_catalogo_siglon.py` → `02_baixar_camadas.py` → `03_pracas_adocao.py` → `04_cruzamentos.py`
  → `05_mapas.py` → `06_relatorio.py` (ver `README.md`).
"""
    (OUT / "RELATORIO.md").write_text(txt)
    print("RELATORIO.md ok")


if __name__ == "__main__":
    main()
