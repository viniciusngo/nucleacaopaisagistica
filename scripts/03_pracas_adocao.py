"""Passo 3 — Áreas de adoção / parceria em Londrina.

Fontes:
  * Camada SIGLON CMTUGeral/CmtuBoaPraca (Programa Boa Praça — Lei 10.966/2010, Decreto 817/2017),
    campos ADOTANTE, SOBADOCAO (1=Sim, 2=Não, 3=CMTU-LD, conforme o renderer do serviço), TERMO, VIGENCIACO.
  * Lista de Termos de Cooperação vigentes publicada pela CMTU-LD (link do PDF de cada termo).
  * Edital de Chamamento CMTU nº 004/2025 (parques infantis inclusivos) — 3 áreas ofertadas.
  * dados/brutos/adocao_usuario.csv (opcional; tem prioridade).
Saída: dados/processados/pracas_adocao.csv  e  dados/processados/pracas_adocao.geojson
"""
import re
import sys
import time
import unicodedata
from datetime import date
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import Point

R = Path(__file__).resolve().parents[1]
BR, PR = R / "dados" / "brutos", R / "dados" / "processados"
HOJE = date(2026, 11, 26)
URL_LAYER = "https://geo.londrina.pr.gov.br/server/rest/services/CMTUGeral/CmtuBoaPraca/MapServer/0"
URL_PAGINA = "https://cmtu.londrina.pr.gov.br/index.php/boa-praca/8-assuntos/2112-termo-cooperacao-vigente-boa-praca.html"
URL_ED004 = "https://cmtu.londrina.pr.gov.br/images/conteudo/2025/edc004-2025.pdf"
# camada de praças/áreas verdes do SIGLON usada para geocodificar por nome (definida no Passo 2)
PRACAS = BR / "areas_verdes_cmtu.geojson"
CAMPO_NOME_PRACA = "LOGRADOURO"  # nome/logradouro da área na camada CMTU Áreas verdes

SITUACAO = {1: "adotada", 2: "ofertada", 3: "manutenção CMTU-LD"}

CHAMAMENTO_004 = [
    dict(nome="Praça Nishinomiya", endereco="Praça Nishinomiya, 300, Londrina - PR", chave="NISHINOMIYA"),
    dict(nome="Aterro do Lago Igapó", endereco="Rua Professor Joaquim de Matos Barreto, 1330, Londrina - PR",
         chave="ATERRO"),
    dict(nome="Praça ao lado do CRAS Norte A (Conj. José Giordano)",
         endereco="Avenida Saul Elkind, 4992, Londrina - PR", chave="GIORDANO"),
]


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().upper()
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", s)).strip()


def t(v):
    """texto ou None (NaN/vazio -> None)."""
    return v.strip() if isinstance(v, str) and v.strip() else None


def termo_chave(t):
    """'023/2025' -> (23, 2025); '027/23' -> (27, 2023); '2026-01' -> (1, 2026)."""
    t = str(t or "").strip()
    m = re.match(r"^(\d{1,3})\s*/\s*(\d{2,4})$", t)
    if m:
        a = int(m.group(2))
        return int(m.group(1)), a + 2000 if a < 100 else a
    m = re.match(r"^(20\d\d)\s*[-/]\s*(\d{1,3})$", t)
    if m:
        return int(m.group(2)), int(m.group(1))
    return None


def url_chave(u):
    nome = u.rsplit("/", 1)[-1]
    m = re.search(r"Cooperac\w*_-_(20\d\d)-(\d{1,3})_", nome)
    if m:
        return int(m.group(2)), int(m.group(1))
    m = re.search(r"(?:Coop|Cooperac\w*)_+-?_?(\d{1,3})[-_](20\d\d)", nome)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def vig_fim(v):
    v = str(v or "").strip()
    for fmt in ("%d/%m/%Y", "%m/%Y"):
        try:
            d = pd.to_datetime(v, format=fmt)
            if pd.notna(d):
                return d.date()
        except (ValueError, TypeError):
            pass
    return None


def nominatim(endereco):
    r = requests.get("https://nominatim.openstreetmap.org/search",
                     params=dict(q=endereco, format="json", limit=1, countrycodes="br"),
                     headers={"User-Agent": "pesquisa-academica-aridez/0.1"}, timeout=60)
    time.sleep(1.1)
    j = r.json()
    return (float(j[0]["lon"]), float(j[0]["lat"])) if j else None


def main():
    bp = gpd.read_file(BR / "boa_praca.geojson")
    for c in bp.columns.drop("geometry"):
        if not pd.api.types.is_numeric_dtype(bp[c]):
            bp[c] = bp[c].map(lambda v: v.strip() if isinstance(v, str) and v.strip() else None).astype(object)
    urls = (BR / "cmtu_boapraca_termos_urls.txt").read_text().split()
    mapa_url = {}
    for u in urls:
        k = url_chave(u)
        if k:
            mapa_url.setdefault(k, u)

    linhas = []
    for _, f in bp.iterrows():
        k = termo_chave(f.TERMO)
        fim = vig_fim(f.VIGENCIACO)
        sit = SITUACAO.get(f.SOBADOCAO, "desconhecida")
        if sit == "adotada" and fim and fim < HOJE:
            sit = "adotada (vigência vencida no cadastro)"
        nome = " ".join(x for x in [(t(f.TIPO) or "").title(), "–", (t(f.LOGRADOURO) or "").title()] if x).strip(" –")
        linhas.append(dict(
            nome=nome, tipo=f.TIPO, endereco=", ".join(x for x in [t(f.LOGRADOURO), t(f.COMPLEMENT), t(f.NOMELOTEAM)] if x),
            loteamento=f.NOMELOTEAM, area_m2=f.AREAM2, adotante=t(f.ADOTANTE),
            programa="Boa Praça (CMTU-LD)", instrumento="Termo de Cooperação — Lei 10.966/2010; Decreto 817/2017",
            termo=f.TERMO, ano=k[1] if k else None, vigencia=f.VIGENCIACO, situacao=sit, sobadocao_cod=f.SOBADOCAO,
            fonte=f"{URL_LAYER} (OBJECTID={f.OBJECTID})", termo_pdf=mapa_url.get(k) if k else None,
            geocod_metodo="SIGLON Boa Praça (bbox)", geometry=f.geometry))
    gdf = gpd.GeoDataFrame(linhas, crs=4326)

    # Chamamento 004/2025 — geocodifica pelo nome na camada de praças do SIGLON; senão Nominatim
    pr = gpd.read_file(PRACAS) if PRACAS.exists() else None
    campo = CAMPO_NOME_PRACA
    if pr is not None and campo is None:
        cand = [c for c in pr.columns if re.search(r"NOME|DENOM|LOGRAD|DESCR", c, re.I)]
        campo = cand[0] if cand else None
        print("campo de nome das praças:", campo, "candidatos:", cand)
    extras = []
    for a in CHAMAMENTO_004:
        geom, met = None, None
        if pr is not None and campo:
            hit = pr[pr[campo].map(norm).str.contains(a["chave"], na=False)]
            if len(hit):
                geom, met = hit.geometry.union_all(), f"SIGLON praças ({campo}~'{a['chave']}')"
            elif a["chave"] == "GIORDANO":
                # "praça ao lado do CRAS Norte A": polígono do CRAS na Av. Saul Elkind (C. Hab. José Giordano,
                # grafado 'JOSE JORDAN0' no cadastro) -> praça/área pública mais próxima a até 100 m
                p31 = pr.to_crs(31982)
                cras = p31[(p31.TIPO == "CRAS") & p31[campo].map(norm).str.contains("SAUL ELKIND", na=False)]
                viz = p31[p31.TIPO.isin(["PRAÇA", "ÁREA PÚBLICA"])]
                if len(cras):
                    d = viz.distance(cras.geometry.iloc[0])
                    if d.min() <= 100:
                        geom = gpd.GeoSeries([viz.loc[d.idxmin()].geometry], crs=31982).to_crs(4326).iloc[0]
                        met = f"SIGLON áreas públicas — APROXIMADO: área pública mais próxima do CRAS da Av. Saul Elkind ({d.min():.0f} m; OBJECTID={viz.loc[d.idxmin()].OBJECTID}); verificar"
        if geom is None:
            ll = nominatim(a["endereco"])
            if ll:
                geom, met = Point(ll), "Nominatim (endereço)"
            else:
                met = "não geocodificado"
        extras.append(dict(nome=a["nome"], tipo="PRAÇA/ÁREA PÚBLICA", endereco=a["endereco"], programa="Chamamento CMTU 004/2025 — parques infantis inclusivos",
                           instrumento="Termo de Cooperação — Decreto 817/2017", ano=2025, situacao="ofertada",
                           fonte=URL_ED004, geocod_metodo=met, geometry=geom))
        print(a["nome"], "->", met)
    gdf = pd.concat([gdf, gpd.GeoDataFrame(extras, crs=4326)], ignore_index=True)

    usr = BR / "adocao_usuario.csv"
    if usr.exists():
        u = pd.read_csv(usr)
        u["programa"] = u.get("programa", "lista do usuário")
        u["geocod_metodo"] = "lista do usuário"
        print("lista do usuário:", len(u), "linhas (prioridade)")
        gdf = pd.concat([gpd.GeoDataFrame(u, geometry=gpd.points_from_xy(u.lon, u.lat), crs=4326), gdf], ignore_index=True)

    PR.mkdir(parents=True, exist_ok=True)
    gdf.to_file(PR / "pracas_adocao.geojson", driver="GeoJSON")
    c = gdf.geometry.to_crs(31982).centroid.to_crs(4326)
    out = gdf.drop(columns="geometry").assign(lon=c.x.round(6), lat=c.y.round(6))
    out.to_csv(PR / "pracas_adocao.csv", index=False)
    print(out.situacao.value_counts(dropna=False).to_string())
    print("termos com PDF ligado:", out.termo_pdf.notna().sum(), "de", out.termo.fillna("").astype(str).str.strip().ne("").sum())


if __name__ == "__main__":
    main()
