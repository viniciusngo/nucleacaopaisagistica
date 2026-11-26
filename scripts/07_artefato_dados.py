"""Exporta saidas/artefato/dados.json para a página interativa (coordenadas UTM 22S, metros, relativas ao canto SW)."""
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

R = Path(__file__).resolve().parents[1]
BR, PR, OUT = R / "dados" / "brutos", R / "dados" / "processados", R / "saidas" / "artefato"
OUT.mkdir(parents=True, exist_ok=True)
CRS = 31982


def nn(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    return v


def limpa(o):
    """NaN/NaT/numpy -> tipos JSON válidos (NaN vira null)."""
    import math
    if isinstance(o, dict):
        return {k: limpa(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [limpa(v) for v in o]
    if hasattr(o, "item") and not isinstance(o, (str, bytes)):
        o = o.item()
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    return o


def main():
    grade = gpd.read_file(PR / "grade_aridez.gpkg")
    x0, y0 = grade.total_bounds[0] - 600, grade.total_bounds[1] - 600
    x1, y1 = grade.total_bounds[2] + 600, grade.total_bounds[3] + 600

    def rings(geom, tol):
        g = geom.simplify(tol, preserve_topology=True)
        polys = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
        out = []
        for p in polys:
            if p.geom_type != "Polygon" or p.is_empty:
                continue
            out.append([[round(x - x0), round(y - y0)] for x, y in p.exterior.coords])
        return out

    cel = [dict(id=r.cel_id, x=round(r.x_utm - x0), y=round(r.y_utm - y0), a=r.aridez, reg=nn(r.regiao), b=nn(r.bairro),
                lst=r.LST_C, ndvi=r.NDVI, fc=r.frac_construida, fa=r.frac_arvores, dp=nn(r.dist_praca_m),
                m2=r.m2_espaco_publico, d=bool(r.deserto_arido_so_pracas), de=bool(r.deserto_arido))
           for r in grade.itertuples()]

    pr = gpd.read_file(PR / "pracas.gpkg")
    cand = pd.read_csv(R / "saidas" / "candidatas_casos.csv").set_index("pid")
    top = pd.read_csv(PR / "top10.csv")
    top_ids = list(top.pid)
    pracas = []
    for r in pr.itertuples():
        rg = rings(r.geometry, 4)
        if not rg:
            continue
        pt = r.geometry.representative_point()
        pracas.append(dict(id=r.pid, n=r.nome, c=r.categoria, e=nn(r.escala), ar=round(r.area_m2), a=nn(r.aridez),
                           reg=nn(r.regiao), ad=nn(r.adocao_situacao), adt=nn(r.adocao_adotante), t=nn(r.adocao_termo),
                           pdf=nn(r.adocao_termo_pdf), av=int(r.arv_dentro), av50=int(r.arv_buffer50m), cam=int(r.cameras_100m),
                           sc=nn(cand.pontuacao.get(r.pid)), rk=int(cand["rank"].get(r.pid)) if r.pid in cand.index else None,
                           px=round(pt.x - x0), py=round(pt.y - y0), g=rg))

    bp = gpd.read_file(PR / "pracas_adocao.geojson").to_crs(CRS)
    adoc = []
    for r in bp.itertuples():
        if r.geometry is None:
            continue
        p = r.geometry.representative_point()
        if not (x0 < p.x < x1 and y0 < p.y < y1):
            continue
        adoc.append(dict(n=r.nome, s=r.situacao, adt=nn(r.adotante), t=nn(r.termo), v=nn(r.vigencia), tp=nn(r.tipo),
                         pdf=nn(r.termo_pdf), p=nn(r.programa), x=round(p.x - x0), y=round(p.y - y0), gm=nn(r.geocod_metodo)))

    reg = gpd.read_file(BR / "regioes_lei13718.geojson").to_crs(CRS)
    col = [c for c in reg.columns if c.upper().startswith("REGI")][0]
    from shapely.geometry import box
    clip = box(x0, y0, x1, y1)
    regs = []
    for r in reg.itertuples():
        g = r.geometry.intersection(clip)
        if g.is_empty:
            continue
        lp = g.representative_point()
        regs.append(dict(n=getattr(r, col), g=rings(g, 25), lx=round(lp.x - x0), ly=round(lp.y - y0)))

    rr = pd.read_csv(R / "saidas" / "regioes_resumo.csv")
    rr["regiao"] = rr.regiao.fillna("(fora das regiões)")
    tcols = ["pid", "rank", "nome", "categoria", "escala", "area_m2", "aridez", "regiao", "bairro_lei13718", "arv_dentro",
             "arv_buffer50m", "cameras_100m", "m2_espaco_publico_400m", "adocao_situacao", "adocao_adotante", "adocao_termo",
             "adocao_termo_pdf", "aridez_n", "carencia_n", "viabilidade_n", "pontuacao", "rank_na_escala", "lat", "lon"]
    cel_df = pd.read_csv(R / "saidas" / "celulas_aridez.csv")
    des = cel_df[cel_df.deserto_arido_so_pracas][["cel_id", "aridez", "regiao", "bairro", "dist_praca_m",
                                                  "dist_espaco_publico_m", "espaco_mais_proximo", "lat", "lon"]].sort_values("aridez", ascending=False)
    meta = json.loads((PR / "meta_cruzamentos.json").read_text())
    ad_csv = pd.read_csv(PR / "pracas_adocao.csv")
    dados = dict(
        ext=[0, 0, round(x1 - x0), round(y1 - y0)], origem=[round(x0), round(y0)], meta=meta,
        boapraca=ad_csv.situacao.value_counts().to_dict(),
        celulas=cel, pracas=pracas, adocao=adoc, regioes=regs, top=top_ids,
        top10=top[tcols].where(top[tcols].notna(), None).to_dict("records"),
        porEscala=cand.reset_index()[cand.reset_index().rank_na_escala <= 3][tcols].where(lambda d: d.notna(), None).to_dict("records"),
        desertos=des.where(des.notna(), None).to_dict("records"),
        regioesResumo=rr.where(rr.notna(), None).to_dict("records"),
    )
    p = OUT / "dados.json"
    p.write_text(json.dumps(limpa(dados), ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    print(p, p.stat().st_size // 1024, "KB;", len(cel), "células,", len(pracas), "espaços,", len(adoc), "adoção,", len(regs), "regiões")


if __name__ == "__main__":
    main()
