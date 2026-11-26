"""Passo 5 — Mapas: saidas/mapa_aridez_pracas.html (folium) e saidas/mapa_aridez_pracas.png (estático)."""
import json
from pathlib import Path

import folium
import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from branca.colormap import LinearColormap
from folium.plugins import MarkerCluster
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrow, Patch, Rectangle

R = Path(__file__).resolve().parents[1]
BR, PR, OUT = R / "dados" / "brutos", R / "dados" / "processados", R / "saidas"
CRS = 31982
N_TOP = 10

# cores (validadas com o validador da skill dataviz: azul/magenta passam CVD all-pairs)
COR_PRACA = "#008a17"
COR_ADOC = {"adotada": "#257de0", "adotada (vigência vencida no cadastro)": "#257de0",
            "ofertada": "#e24d8b", "manutenção CMTU-LD": "#7a7a7a"}
RAMPA = ["#fff1e6", "#fdd0a2", "#fdae6b", "#f16913", "#d94801", "#8c2d04"]  # laranja, 1 matiz, claro->escuro


def top_por_escala(cand, n=N_TOP):
    """Top n pela pontuação, garantindo pelo menos uma por escala."""
    top = cand.nsmallest(n, "rank").copy()
    for esc in cand.escala.dropna().unique():
        if esc not in set(top.escala):
            melhor = cand[cand.escala == esc].nsmallest(1, "rank")
            cont = top.escala.value_counts()
            sai = top[top.escala == cont.idxmax()].nlargest(1, "rank").index
            top = pd.concat([top.drop(sai), melhor])
    return top.sort_values("rank")


def main():
    grade = gpd.read_file(PR / "grade_aridez.gpkg")
    pr = gpd.read_file(PR / "pracas.gpkg")
    cand = gpd.read_file(PR / "candidatas.gpkg")
    reg = gpd.read_file(BR / "regioes_lei13718.geojson").to_crs(CRS)
    col_reg = [c for c in reg.columns if c.upper().startswith("REGI")][0]
    bp = gpd.read_file(PR / "pracas_adocao.geojson").to_crs(CRS)
    cam = gpd.read_file(BR / "cameras_seguranca.geojson").to_crs(CRS)
    arv = gpd.read_file(BR / "arvores_proverde2017.geojson").to_crs(CRS)
    perim = gpd.read_file(BR / "perimetro_urbano_sede.geojson").to_crs(CRS)
    top = top_por_escala(cand)
    top.drop(columns="geometry").to_csv(PR / "top10.csv", index=False)

    # ------------------------------------------------------------------ PNG
    fig, ax = plt.subplots(figsize=(11, 12.5), dpi=200)
    fig.patch.set_facecolor("white")
    cmap = mpl.colors.LinearSegmentedColormap.from_list("aridez", RAMPA)
    norm = mpl.colors.Normalize(0, 100)
    grade.plot(ax=ax, column="aridez", cmap=cmap, norm=norm, edgecolor="white", linewidth=0.3)
    perim.boundary.plot(ax=ax, color="#555", linewidth=0.6, linestyle=(0, (4, 2)))
    reg.boundary.plot(ax=ax, color="#333", linewidth=0.9)
    pr.plot(ax=ax, color=COR_PRACA, edgecolor=COR_PRACA, linewidth=0.2, alpha=0.9)
    des = grade[grade.deserto_arido_so_pracas.astype(bool)]
    des.plot(ax=ax, facecolor="none", edgecolor="#111", linewidth=1.6, hatch="////")
    # adoção (Boa Praça + chamamentos): ponto interno de cada área
    bpt = bp[bp.geometry.notna()].copy()
    bpt["geometry"] = bpt.geometry.representative_point()
    for sit, cor in COR_ADOC.items():
        s = bpt[bpt.situacao == sit]
        if not len(s):
            continue
        vazio = "vencida" in sit
        ax.scatter(s.geometry.x, s.geometry.y, s=26 if sit != "ofertada" else 46,
                   marker="o" if sit != "ofertada" else "D",
                   facecolor="none" if vazio else cor, edgecolor="white" if not vazio else cor,
                   linewidth=1.3 if vazio else 0.6, zorder=5)
    # top 10 numeradas
    tp = top.copy()
    tp["geometry"] = tp.geometry.representative_point()
    usados = []
    for i, (_, r) in enumerate(tp.iterrows(), 1):
        x, y = r.geometry.x, r.geometry.y
        while any((x - ux) ** 2 + (y - uy) ** 2 < 330 ** 2 for ux, uy in usados):
            x += 280  # desloca para a direita quando dois marcadores colidem
        usados.append((x, y))
        if (x, y) != (r.geometry.x, r.geometry.y):
            ax.plot([r.geometry.x, x], [r.geometry.y, y], color="#111", lw=0.8, zorder=6)
        r = r.copy()
        r["geometry"] = type(r.geometry)(x, y)
        ax.scatter(r.geometry.x, r.geometry.y, s=190, color="#111", edgecolor="white", linewidth=1.2, zorder=7)
        ax.text(r.geometry.x, r.geometry.y, str(i), color="white", fontsize=7.5, fontweight="bold",
                ha="center", va="center", zorder=8)
    # rótulos das regiões (Lei 13.718)
    for _, r in reg.iterrows():
        p = r.geometry.representative_point()
        if grade.total_bounds[0] < p.x < grade.total_bounds[2] and grade.total_bounds[1] + 1500 < p.y < grade.total_bounds[3]:
            ax.text(p.x, p.y, r[col_reg], fontsize=9, fontweight="bold", color="#222", ha="center",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.75), zorder=6)
    x0, y0, x1, y1 = grade.total_bounds
    ax.set_xlim(x0 - 600, x1 + 600)
    ax.set_ylim(y0 - 400, y1 + 600)
    ax.set_aspect("equal")
    ax.set_xticks([]), ax.set_yticks([])
    ax.set_xlabel(""), ax.set_ylabel("")
    for s in ax.spines.values():
        s.set_color("#999")
    # escala 2 km
    sx, sy = x0 + 400, y0 + 250
    ax.add_patch(Rectangle((sx - 250, sy - 250), 2700, 900, fc="white", ec="#bbb", lw=0.6, alpha=0.95, zorder=8))
    for k in range(4):
        ax.add_patch(Rectangle((sx + k * 500, sy), 500, 120, fc="#111" if k % 2 == 0 else "white", ec="#111", lw=0.8, zorder=9))
    for k, lab in [(0, "0"), (1000, "1"), (2000, "2 km")]:
        ax.text(sx + k, sy + 220, lab, ha="center", fontsize=8, zorder=9)
    # norte
    nx, ny = x1 + 100, y1 - 1300
    ax.add_patch(FancyArrow(nx, ny, 0, 800, width=90, head_width=330, head_length=380, color="#111", zorder=9))
    ax.text(nx, ny + 1350, "N", ha="center", fontsize=13, fontweight="bold")
    # legenda
    h = [Patch(fc=COR_PRACA, ec=COR_PRACA, label="Praça / área pública / fundo de vale / UC (SIGLON)"),
         Patch(fc="none", ec="#111", hatch="////", lw=1.4, label='"Deserto árido": aridez ≥ 85 e nenhuma praça a 400 m'),
         Line2D([], [], marker="o", ls="", mfc=COR_ADOC["adotada"], mec="white", ms=7, label="Boa Praça — adotada (termo vigente)"),
         Line2D([], [], marker="o", ls="", mfc="none", mec=COR_ADOC["adotada"], mew=1.4, ms=7, label="Boa Praça — adotada, vigência vencida no cadastro"),
         Line2D([], [], marker="D", ls="", mfc=COR_ADOC["ofertada"], mec="white", ms=7, label="Ofertada (sem adotante / Chamamento 004/2025)"),
         Line2D([], [], marker="o", ls="", mfc=COR_ADOC["manutenção CMTU-LD"], mec="white", ms=7, label="Boa Praça — mantida pela CMTU-LD"),
         Line2D([], [], marker="o", ls="", mfc="#111", mec="white", ms=11, label="Top 10 candidatas a caso (nº = ordem)"),
         Line2D([], [], color="#333", lw=1, label="Regiões — Lei 13.718/2023"),
         Line2D([], [], color="#555", lw=0.8, ls=(0, (4, 2)), label="Perímetro urbano sede")]
    leg = ax.legend(handles=h, loc="lower right", fontsize=7.5, frameon=True, framealpha=0.95, title="Legenda", title_fontsize=8.5)
    leg.get_frame().set_edgecolor("#bbb")
    leg.set_zorder(20)
    cax = ax.inset_axes([0.03, 0.935, 0.32, 0.018])
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal")
    cb.set_label("Índice de aridez urbana (0–100), grade 500 m", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    ax.set_title("Londrina — aridez urbana × espaços públicos × adoção (Boa Praça)", fontsize=13, fontweight="bold", loc="left")
    fig.text(0.125, 0.06, "Fontes: índice de aridez (Landsat 8/9, Sentinel-2, ESA WorldCover; elaboração própria); SIGLON/Prefeitura de Londrina "
             "(CMTU Áreas verdes, CMTU Boa Praça, Unidades de Conservação,\nDivisão Territorial Lei 13.718); CMTU-LD Chamamento 004/2025. "
             "SIRGAS 2000 / UTM 22S (EPSG:31982). Acesso em 26/11/2026. Posição das áreas Boa Praça = centro do retângulo envolvente.",
             fontsize=6.5, color="#444")
    fig.savefig(OUT / "mapa_aridez_pracas.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("PNG ok")

    # ------------------------------------------------------------------ HTML
    g4 = grade.to_crs(4326)
    c = g4.union_all().centroid
    m = folium.Map(location=[c.y, c.x], zoom_start=13, tiles="CartoDB positron", control_scale=True)
    cm = LinearColormap(RAMPA, vmin=0, vmax=100, caption="Índice de aridez urbana (0–100)")
    cols_g = ["cel_id", "aridez", "LST_C", "NDVI", "frac_construida", "frac_arvores", "regiao", "bairro",
              "m2_espaco_publico", "m2_pracas", "dist_praca_m", "dist_espaco_publico_m", "deserto_arido_so_pracas"]
    folium.GeoJson(g4[cols_g + ["geometry"]], name="Grade de aridez (500 m)",
                   style_function=lambda f: dict(fillColor=cm(f["properties"]["aridez"]), color="white", weight=0.3, fillOpacity=0.65),
                   tooltip=folium.GeoJsonTooltip(["aridez", "regiao", "bairro"], aliases=["Aridez", "Região", "Bairro"]),
                   popup=folium.GeoJsonPopup(cols_g)).add_to(m)
    folium.GeoJson(g4[g4.deserto_arido_so_pracas.astype(bool)][cols_g + ["geometry"]], name='"Desertos áridos" (≥85, sem praça a 400 m)',
                   style_function=lambda f: dict(fillOpacity=0, color="#111", weight=3, dashArray="6 4"),
                   popup=folium.GeoJsonPopup(cols_g)).add_to(m)
    folium.GeoJson(reg.to_crs(4326)[[col_reg, "geometry"]], name="Regiões (Lei 13.718/2023)",
                   style_function=lambda f: dict(fillOpacity=0, color="#333", weight=1.5),
                   tooltip=folium.GeoJsonTooltip([col_reg])).add_to(m)
    cols_p = ["pid", "nome", "categoria", "escala", "area_m2", "aridez", "regiao", "bairro_lei13718", "arv_dentro",
              "arv_buffer50m", "cameras_100m", "adocao_situacao", "adocao_adotante", "adocao_termo", "adocao_termo_pdf"]
    p4 = pr.to_crs(4326)
    p4[cols_p] = p4[cols_p].astype(object).where(p4[cols_p].notna(), "")
    folium.GeoJson(p4[cols_p + ["geometry"]], name="Praças / áreas públicas (cor = adoção)",
                   style_function=lambda f: dict(fillColor=COR_ADOC.get(f["properties"]["adocao_situacao"], COR_PRACA),
                                                 color=COR_ADOC.get(f["properties"]["adocao_situacao"], COR_PRACA),
                                                 weight=1.2, fillOpacity=0.6),
                   tooltip=folium.GeoJsonTooltip(["nome", "aridez", "adocao_situacao"], aliases=["", "Aridez", "Adoção"]),
                   popup=folium.GeoJsonPopup(cols_p)).add_to(m)
    b4 = bp.to_crs(4326)
    cols_b = ["nome", "tipo", "endereco", "situacao", "adotante", "termo", "vigencia", "programa", "termo_pdf", "geocod_metodo", "fonte"]
    b4[cols_b] = b4[cols_b].astype(object).where(b4[cols_b].notna(), "")
    fg = folium.FeatureGroup(name="Boa Praça + Chamamento 004/2025 (todas as áreas)")
    for _, r in b4.iterrows():
        p = r.geometry.representative_point()
        html = "<br>".join(f"<b>{k}</b>: {('<a href=' + chr(34) + str(r[k]) + chr(34) + ' target=_blank>PDF</a>') if k == 'termo_pdf' and r[k] else r[k]}" for k in cols_b)
        folium.CircleMarker([p.y, p.x], radius=6 if r.situacao == "ofertada" else 5,
                            color=COR_ADOC.get(r.situacao, "#7a7a7a"), weight=2,
                            fill="vencida" not in str(r.situacao), fill_opacity=0.9,
                            popup=folium.Popup(html, max_width=380), tooltip=f"{r.nome} — {r.situacao}").add_to(fg)
    fg.add_to(m)
    fg = folium.FeatureGroup(name=f"Top {N_TOP} candidatas a caso")
    for i, (_, r) in enumerate(top.to_crs(4326).iterrows(), 1):
        p = r.geometry.representative_point()
        html = (f"<b>#{i} {r.nome}</b><br>escala: {r.escala} ({r.area_m2:,.0f} m²)<br>aridez: {r.aridez}<br>região: {r.regiao}"
                f"<br>pontuação: {r.pontuacao} (aridez {r.aridez_n:.2f} · carência {r.carencia_n:.2f} · viabilidade {r.viabilidade_n:.2f})"
                f"<br>árvores dentro/50 m: {r.arv_dentro}/{r.arv_buffer50m} · câmeras 100 m: {r.cameras_100m}<br>adoção: {r.adocao_situacao or '—'}")
        folium.Marker([p.y, p.x], popup=folium.Popup(html, max_width=380), tooltip=f"#{i} {r.nome}",
                      icon=folium.DivIcon(html=f'<div style="background:#111;color:#fff;border:2px solid #fff;border-radius:50%;'
                                               f'width:24px;height:24px;line-height:20px;text-align:center;font:bold 12px sans-serif">{i}</div>',
                                          icon_size=(24, 24), icon_anchor=(12, 12))).add_to(fg)
    fg.add_to(m)
    fg = folium.FeatureGroup(name="Câmeras de segurança (SMDS)", show=False)
    for _, r in cam.to_crs(4326).iterrows():
        folium.CircleMarker([r.geometry.y, r.geometry.x], radius=4, color="#111", fill=True, fill_opacity=1,
                            tooltip=str(r.get("NAME", ""))).add_to(fg)
    fg.add_to(m)
    # árvores: só no entorno (50 m) das praças candidatas, para manter o HTML leve
    buf = cand.buffer(50).union_all()
    av = arv[arv.within(buf)].to_crs(4326)
    fg = folium.FeatureGroup(name=f"Árvores Proverde 2017 — entorno das candidatas ({len(av)})", show=False)
    mc = MarkerCluster(disableClusteringAtZoom=17).add_to(fg)
    for _, r in av.iterrows():
        folium.CircleMarker([r.geometry.y, r.geometry.x], radius=3, color=COR_PRACA, fill=True, fill_opacity=0.8,
                            tooltip=f"{r.get('COMUM', '')} · porte {r.get('PORTE', '')}").add_to(mc)
    fg.add_to(m)
    cm.add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    m.save(OUT / "mapa_aridez_pracas.html")
    print("HTML ok", (OUT / "mapa_aridez_pracas.html").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
