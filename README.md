# Nucleação paisagística — Londrina

Pesquisa de mestrado (PPU UEM/UEL): paisagismo e iluminação como partido de projeto do espaço público.
Este repositório contém o **cruzamento do índice de aridez urbana com o SIGLON e as praças em adoção**
(brief: `cruzamento-aridez-siglon-pracas.md`).

**Leia primeiro:** [`saidas/RELATORIO.md`](saidas/RELATORIO.md) · mapa estático `saidas/mapa_aridez_pracas.png` ·
mapa interativo `saidas/mapa_aridez_pracas.html` (abrir no navegador).

## Estrutura

```
dados/brutos/        downloads (SIGLON, CMTU) + aridez_londrina_municipio.csv + siglon_catalogo.csv
dados/processados/   pracas_adocao.csv, grade/praças/candidatas (.gpkg, EPSG:31982)
saidas/              mapas, CSVs de resultado e RELATORIO.md
scripts/             pipeline 01→06
```

## Reproduzir

```bash
pip install -r requirements.txt
python scripts/01_catalogo_siglon.py          # inventário do SIGLON (~30 min; servidor lento nas contagens)
B=https://geo.londrina.pr.gov.br/server/rest/services
python scripts/02_baixar_camadas.py "$B/SemaInvetarioArboreoProverde2017/MapServer/0" arvores_proverde2017
# (as demais camadas já estão em dados/brutos; a lista completa de URLs está no RELATORIO.md, seção Fontes)
python scripts/03_pracas_adocao.py            # Boa Praça + Chamamento 004/2025 -> pracas_adocao.csv
python scripts/04_cruzamentos.py              # pesos e limiares no topo do arquivo
python scripts/05_mapas.py
python scripts/06_relatorio.py
```

Para priorizar uma lista própria de praças adotadas, crie `dados/brutos/adocao_usuario.csv` com as colunas
`nome, endereco, programa, situacao, lat, lon` e rode de novo a partir do passo 03.
