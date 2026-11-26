"""Passo 4 — Cruzamentos aridez × espaço público × adoção (tudo em EPSG:31982).

Entradas (dados/brutos): aridez_londrina_municipio.csv, areas_verdes_cmtu.geojson, unidades_conservacao.geojson,
  regioes_lei13718.geojson, bairros_lei13718.geojson, arvores_proverde2017.geojson, cameras_seguranca.geojson,
  limite_municipal_iat2026.geojson, perimetro_urbano_sede.geojson
  + dados/processados/pracas_adocao.geojson (Passo 3)
Saídas: dados/processados/{grade_aridez,pracas}.gpkg ; saidas/{pracas_x_aridez,celulas_aridez,regioes_resumo,candidatas_casos}.csv
"""
import json
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

# ----------------------------------------------------------------- PARÂMETROS
CRS = 31982
LADO = 500                      # m, célula da grade
LIM_ARIDO = 85                  # "mancha mais árida"
LIM_CANDIDATA = 75              # praças candidatas a caso
AREA_MIN_CANDIDATA = 200        # m²; descarta fragmentos/sobras de loteamento do ranking
RAIO_DESERTO = 400              # m (~5 min a pé)
BUFFER_ARVORES = 50             # m
RAIO_CAMERAS = 100              # m
RAIO_CARENCIA = 400             # m, oferta de espaço público no entorno da praça
ESCALAS = [(0, 1_000, "bolso"), (1_000, 10_000, "bairro"), (10_000, np.inf, "parque/fundo de vale")]
PESO_ARIDEZ, PESO_CARENCIA, PESO_VIABILIDADE = 0.40, 0.30, 0.30
# pontuação de viabilidade por situação de adoção/parceria
VIABILIDADE = {"adotada": 1.0, "ofertada": 0.7, "adotada (vigência vencida no cadastro)": 0.6,
               "manutenção CMTU-LD": 0.3, None: 0.0}
# tipos da camada CMTU "Áreas verdes" tratados como espaço público de permanência
TIPOS_PRACA = {"PRAÇA": "praça", "ÁREA PÚBLICA": "área pública (verde/livre)", "FUNDO DE VALE": "fundo de vale"}
# -----------------------------------------------------------------------------

R = Path(__file__).resolve().parents[1]
BR, PR, OUT = R / "dados" / "brutos", R / "dados" / "processados", R / "saidas"
OUT.mkdir(exist_ok=True)
PR.mkdir(parents=True, exist_ok=True)


def ler(nome):
    p = BR / f"{nome}.geojson"
    if not p.exists():
        print("  (ausente)", nome)
        return None
    g = gpd.read_file(p)
    g = g[g.geometry.notna() & ~g.geometry.is_empty]
    return g.to_crs(CRS)


def txt(v):
    return v.strip() if isinstance(v, str) and v.strip() and v.strip().upper() != "NAN" else None


def escala(a):
    for lo, hi, n in ESCALAS:
        if lo <= a < hi:
            return n


def macro(reg):
    return re.sub(r"\s*\d+$", "", str(reg)).strip() if pd.notna(reg) else None


def main():
    # 1 — grade --------------------------------------------------------------
    a = pd.read_csv(BR / "aridez_londrina_municipio.csv")
    pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a.lon, a.lat), crs=4326).to_crs(CRS)
    x, y = pts.geometry.x, pts.geometry.y
    print(f"grade: {len(a)} células; desvio do centro ao reticulado de {LADO} m: "
          f"x {np.abs(((x - LADO/2) % LADO + LADO/2) % LADO - LADO/2).max():.1f} m / "
          f"y {np.abs(((y - LADO/2) % LADO + LADO/2) % LADO - LADO/2).max():.1f} m")
    grade = gpd.GeoDataFrame(a.assign(x_utm=x.values, y_utm=y.values),
                             geometry=[box(xx - LADO/2, yy - LADO/2, xx + LADO/2, yy + LADO/2) for xx, yy in zip(x, y)],
                             crs=CRS)
    grade.insert(0, "cel_id", [f"C{i:03d}" for i in range(len(grade))])
    centros = gpd.GeoDataFrame(grade[["cel_id"]], geometry=gpd.points_from_xy(grade.x_utm, grade.y_utm), crs=CRS)

    # limites oficiais (só diagnóstico — a grade NÃO é recortada)
    lim = {}
    for nome in ["limite_municipal_iat2026", "perimetro_urbano_sede"]:
        g = ler(nome)
        if g is not None:
            dentro = centros.within(g.union_all())
            grade[f"dentro_{nome}"] = dentro.values
            lim[nome] = int(dentro.sum())
    print("células com centro dentro de:", lim)

    # regiões / bairros
    reg = ler("regioes_lei13718")
    bai = ler("bairros_lei13718")
    col_reg = [c for c in reg.columns if c.upper().startswith("REGI")][0]
    j = gpd.sjoin(centros, reg[[col_reg, "geometry"]], how="left", predicate="within").drop_duplicates("cel_id")
    grade["regiao"] = j[col_reg].values
    j = gpd.sjoin(centros, bai[["BAIRRO", "geometry"]], how="left", predicate="within").drop_duplicates("cel_id")
    grade["bairro"] = j["BAIRRO"].values
    grade["macroregiao"] = grade.regiao.map(macro)

    # 2 — espaços públicos ---------------------------------------------------
    av = ler("areas_verdes_cmtu")
    av = av[av.TIPO.isin(TIPOS_PRACA)].copy()
    av["categoria"] = av.TIPO.map(TIPOS_PRACA)
    av["pid"] = "AV-" + av.OBJECTID.astype(int).astype(str)
    av["nome"] = av.apply(lambda r: f"{r.TIPO.title()} – {(txt(r.LOGRADOURO) or 's/ logradouro').title()}"
                          + (f" ({(txt(r.BAIRRO) or txt(r.NOMELOTEAM)).title()})" if (txt(r.BAIRRO) or txt(r.NOMELOTEAM)) else ""), axis=1)
    av["fonte_geom"] = "SIGLON CMTU Áreas verdes"
    pr = av[["pid", "nome", "categoria", "LOGRADOURO", "BAIRRO", "SOBADOCAO", "ADOTANTE", "TERMO", "fonte_geom", "geometry"]]
    uc = ler("unidades_conservacao")
    if uc is not None:
        uc = gpd.GeoDataFrame(dict(pid="UC-" + uc.OBJECTID.astype(int).astype(str), nome=uc.NMUNIDPROTECAOINTEGRAL,
                                   categoria="parque / unidade de conservação", fonte_geom="SIGLON Unidades de Conservação",
                                   geometry=uc.geometry.values), crs=CRS)
        pr = pd.concat([pr, uc], ignore_index=True)
    pr = gpd.GeoDataFrame(pr, crs=CRS)
    pr["geometry"] = pr.geometry.make_valid()
    pr["area_m2"] = pr.area.round(1)
    pr["escala"] = pr.area_m2.map(escala)
    pr["pt"] = pr.representative_point()

    # aridez da célula do ponto interno (representative_point; o centróide pode cair fora em formas côncavas)
    ptg = pr.set_geometry("pt")
    j = gpd.sjoin(ptg[["pid", "pt"]], grade[["cel_id", "aridez", "geometry"]], how="left", predicate="within").drop_duplicates("pid")
    pr["cel_id"], pr["aridez"] = j.cel_id.values, j.aridez.values
    j = gpd.sjoin(ptg[["pid", "pt"]], reg[[col_reg, "geometry"]], how="left", predicate="within").drop_duplicates("pid")
    pr["regiao"] = j[col_reg].values
    pr["macroregiao"] = pr.regiao.map(macro)
    j = gpd.sjoin(ptg[["pid", "pt"]], bai[["BAIRRO", "geometry"]], how="left", predicate="within").drop_duplicates("pid")
    pr["bairro_lei13718"] = j["BAIRRO"].values

    # árvores e câmeras
    arv = ler("arvores_proverde2017")
    if arv is not None:
        pr["arv_dentro"] = gpd.sjoin(arv[["geometry"]], pr[["pid", "geometry"]], predicate="within") \
            .groupby("pid").size().reindex(pr.pid).fillna(0).astype(int).values
        buf = pr[["pid"]].set_geometry(pr.buffer(BUFFER_ARVORES))
        pr[f"arv_buffer{BUFFER_ARVORES}m"] = gpd.sjoin(arv[["geometry"]], buf, predicate="within") \
            .groupby("pid").size().reindex(pr.pid).fillna(0).astype(int).values
        pr["arv_por_ha"] = (pr.arv_dentro / (pr.area_m2 / 1e4)).round(1)
    cam = ler("cameras_seguranca")
    if cam is not None:
        buf = pr[["pid"]].set_geometry(pr.buffer(RAIO_CAMERAS))
        pr[f"cameras_{RAIO_CAMERAS}m"] = gpd.sjoin(cam[["geometry"]], buf, predicate="within") \
            .groupby("pid").size().reindex(pr.pid).fillna(0).astype(int).values

    # adoção: pracas_adocao (Passo 3) -> praça que contém o ponto interno da área / maior sobreposição
    ad = gpd.read_file(PR / "pracas_adocao.geojson").to_crs(CRS)
    ad = ad[ad.geometry.notna()].copy()
    ad["prio"] = ad.situacao.map({"adotada": 0, "ofertada": 1, "adotada (vigência vencida no cadastro)": 2,
                                  "manutenção CMTU-LD": 3}).fillna(9)
    ad["adp"] = ad.geometry.representative_point()
    j = gpd.sjoin(ad.set_geometry("adp")[["situacao", "programa", "adotante", "termo", "termo_pdf", "fonte", "prio", "adp"]],
                  pr[["pid", "geometry"]], how="inner", predicate="within")
    # pontos (Nominatim) que caem fora: praça mais próxima a até 60 m
    fora = ad.loc[~ad.index.isin(j.index)]
    fora = fora[fora.geom_type == "Point"]
    if len(fora):
        jn = gpd.sjoin_nearest(fora[["situacao", "programa", "adotante", "termo", "termo_pdf", "fonte", "prio", "geometry"]],
                               pr[["pid", "geometry"]], max_distance=60)
        j = pd.concat([j, jn])
    j = j.sort_values("prio").drop_duplicates("pid")
    pr = pr.merge(j[["pid", "situacao", "programa", "adotante", "termo", "termo_pdf", "fonte"]]
                  .rename(columns={"situacao": "adocao_situacao", "programa": "adocao_programa", "adotante": "adocao_adotante",
                                   "termo": "adocao_termo", "termo_pdf": "adocao_termo_pdf", "fonte": "adocao_fonte"}),
                  on="pid", how="left")
    # reforço: o próprio cadastro CMTU marca SOBADOCAO=1
    m = pr.adocao_situacao.isna() & (pr.SOBADOCAO == 1)
    pr.loc[m, "adocao_situacao"] = "adotada"
    pr.loc[m, "adocao_programa"] = "Boa Praça (CMTU-LD) — cadastro Áreas verdes"
    pr.loc[m, "adocao_adotante"] = pr.loc[m, "ADOTANTE"]
    pr.loc[m, "adocao_termo"] = pr.loc[m, "TERMO"]
    print("praças por situação de adoção:", pr.adocao_situacao.value_counts(dropna=False).to_dict())

    # 3 — oferta por célula ---------------------------------------------------
    uni = pr.geometry.union_all()
    grade["m2_espaco_publico"] = grade.geometry.intersection(uni).area.round(0)
    grade["m2_pracas"] = grade.geometry.intersection(pr[pr.categoria == "praça"].geometry.union_all()).area.round(0)
    jn = gpd.sjoin_nearest(centros, pr[["pid", "nome", "geometry"]], distance_col="dist", how="left").drop_duplicates("cel_id")
    grade["dist_espaco_publico_m"] = jn.dist.round(0).values      # 0 se o centro está dentro
    grade["espaco_mais_proximo"] = jn.nome.values
    so_pracas = pr[pr.categoria == "praça"]
    jn = gpd.sjoin_nearest(centros, so_pracas[["pid", "geometry"]], distance_col="dist", how="left").drop_duplicates("cel_id")
    grade["dist_praca_m"] = jn.dist.round(0).values
    grade["deserto_arido"] = (grade.aridez >= LIM_ARIDO) & (grade.dist_espaco_publico_m > RAIO_DESERTO)
    grade["deserto_arido_so_pracas"] = (grade.aridez >= LIM_ARIDO) & (grade.dist_praca_m > RAIO_DESERTO)
    print("desertos áridos:", int(grade.deserto_arido.sum()), "| considerando só PRAÇA:", int(grade.deserto_arido_so_pracas.sum()))

    # 4 — por região -----------------------------------------------------------
    gr = grade.groupby("regiao", dropna=False).agg(
        celulas=("cel_id", "size"), aridez_media=("aridez", "mean"),
        pct_cel_ge85=("aridez", lambda s: 100 * (s >= LIM_ARIDO).mean()),
        m2_espaco_publico_por_cel=("m2_espaco_publico", "mean"), m2_praca_por_cel=("m2_pracas", "mean"),
        desertos_aridos=("deserto_arido", "sum"))
    pg = pr.groupby("regiao", dropna=False).agg(
        n_espacos=("pid", "size"), n_pracas=("categoria", lambda s: (s == "praça").sum()),
        n_em_adocao=("adocao_situacao", lambda s: s.fillna("").str.startswith("adotada").sum()),
        n_ofertadas=("adocao_situacao", lambda s: (s == "ofertada").sum()))
    # todas as áreas do Boa Praça (inclui canteiros/rotatórias), por região
    adr = gpd.sjoin(ad.set_geometry("adp")[["situacao", "adp"]], reg[[col_reg, "geometry"]], predicate="within")
    bpg = adr.groupby(col_reg).agg(boapraca_areas_adotadas=("situacao", lambda s: s.fillna("").str.startswith("adotada").sum()))
    rr = gr.join(pg, how="left").join(bpg, how="left").fillna(0).round(1).reset_index()
    rr.insert(1, "macroregiao", rr.regiao.map(macro))
    rr = rr.sort_values("aridez_media", ascending=False)
    rr.to_csv(OUT / "regioes_resumo.csv", index=False)

    # 5 — ranking -------------------------------------------------------------
    # carência: espaço público num raio de RAIO_CARENCIA da borda, excluindo a própria área
    sidx = pr.sindex
    oferta = []
    for i, g in zip(pr.index, pr.geometry):
        b = g.buffer(RAIO_CARENCIA)
        cand = [k for k in sidx.query(b, predicate="intersects") if pr.index[k] != i]
        viz = pr.geometry.iloc[cand].union_all() if cand else None
        oferta.append(0.0 if viz is None else viz.difference(g).intersection(b.difference(g)).area)
    pr[f"m2_espaco_publico_{RAIO_CARENCIA}m"] = np.round(oferta, 0)
    cand = pr[(pr.aridez >= LIM_CANDIDATA) & (pr.area_m2 >= AREA_MIN_CANDIDATA)].copy()
    cand["aridez_n"] = ((cand.aridez - LIM_CANDIDATA) / (cand.aridez.max() - LIM_CANDIDATA)).clip(0, 1)
    cand["carencia_n"] = 1 - cand[f"m2_espaco_publico_{RAIO_CARENCIA}m"].rank(pct=True)
    cand["viabilidade_n"] = cand.adocao_situacao.map(lambda s: VIABILIDADE.get(s if pd.notna(s) else None, 0.0))
    cand["pontuacao"] = (100 * (PESO_ARIDEZ * cand.aridez_n + PESO_CARENCIA * cand.carencia_n
                                + PESO_VIABILIDADE * cand.viabilidade_n)).round(1)
    cand = cand.sort_values("pontuacao", ascending=False)
    cand.insert(0, "rank", range(1, len(cand) + 1))
    cand["rank_na_escala"] = cand.groupby("escala").pontuacao.rank(ascending=False, method="first").astype(int)
    c4 = cand.drop(columns="pt").to_crs(4326)
    cand["lat"], cand["lon"] = c4.geometry.representative_point().y.round(6).values, c4.geometry.representative_point().x.round(6).values

    # gravação -----------------------------------------------------------------
    p4 = pr.drop(columns="pt").copy()
    rp = p4.to_crs(4326).representative_point()
    p4["lat"], p4["lon"] = rp.y.round(6).values, rp.x.round(6).values
    cols_drop = ["geometry", "SOBADOCAO", "ADOTANTE", "TERMO"]
    p4.drop(columns=cols_drop).sort_values("aridez", ascending=False).to_csv(OUT / "pracas_x_aridez.csv", index=False)
    cand.drop(columns=["geometry", "pt"] + cols_drop[1:], errors="ignore").to_csv(OUT / "candidatas_casos.csv", index=False)
    grade.drop(columns="geometry").to_csv(OUT / "celulas_aridez.csv", index=False)
    grade.to_file(PR / "grade_aridez.gpkg", driver="GPKG")
    p4.to_file(PR / "pracas.gpkg", driver="GPKG")
    cand.drop(columns="pt").to_file(PR / "candidatas.gpkg", driver="GPKG")
    meta = dict(limites=lim, n_celulas=len(grade), n_espacos=len(pr), n_candidatas=len(cand),
                desertos=int(grade.deserto_arido.sum()), desertos_so_pracas=int(grade.deserto_arido_so_pracas.sum()),
                adocao=pr.adocao_situacao.fillna("sem").value_counts().to_dict(),
                categorias=pr.categoria.value_counts().to_dict())
    (PR / "meta_cruzamentos.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1, default=int))
    print(json.dumps(meta, ensure_ascii=False, default=int))
    print(cand[["rank", "nome", "categoria", "escala", "area_m2", "aridez", "regiao", "adocao_situacao", "pontuacao"]].head(15).to_string())


if __name__ == "__main__":
    main()
