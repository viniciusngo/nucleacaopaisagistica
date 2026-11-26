"""Passo 1 — Inventário do servidor ArcGIS REST do SIGLON (Prefeitura de Londrina).

Percorre todas as pastas e serviços, lista camadas/tabelas com tipo de geometria,
CRS e nº de feições. Saída: dados/brutos/siglon_catalogo.csv
"""
import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import requests

BASE = "https://geo.londrina.pr.gov.br/server/rest/services"
OUT = Path(__file__).resolve().parents[1] / "dados" / "brutos" / "siglon_catalogo.csv"
PAUSA = 0.3
# Pastas públicas que não aparecem no catálogo raiz, descobertas por webmaps do portal
PASTAS_OCULTAS = ["CMTUGeral"]
N_THREADS = 6
S = requests.Session()
S.headers["User-Agent"] = "pesquisa-academica-aridez/0.1"


def get(url, **params):
    params.setdefault("f", "pjson")
    for tent in range(3):
        try:
            r = S.get(url, params=params, timeout=150)
            time.sleep(PAUSA)
            try:
                return r.json()
            except ValueError:
                return {"error": {"code": r.status_code, "message": r.text[:120]}}
        except requests.RequestException as e:
            err = str(e)
            time.sleep(2 * (tent + 1))
    return {"error": {"code": "net", "message": err[:120]}}


def svc_url(name, typ):
    return f"{BASE}/{quote(name)}/{typ}"


def main():
    root = get(BASE)
    folders = [""] + root.get("folders", []) + PASTAS_OCULTAS
    rows = []
    for fo in folders:
        info = root if fo == "" else get(f"{BASE}/{quote(fo)}")
        if "error" in info:
            rows.append(dict(pasta=fo, servico="", tipo_servico="", camada_id="", nome="",
                             tipo="", geometria="", srid="", n_feicoes="",
                             obs=f"ERRO pasta: {info['error'].get('code')} {info['error'].get('message')}"))
            print("X", fo, info["error"].get("code"), flush=True)
            continue
        for s in info.get("services", []):
            if s["type"] not in ("MapServer", "FeatureServer"):
                continue
            # quando há MapServer e FeatureServer, inventaria só o MapServer (mesmas camadas)
            if s["type"] == "FeatureServer" and any(
                x["name"] == s["name"] and x["type"] == "MapServer" for x in info["services"]):
                continue
            url = svc_url(s["name"], s["type"])
            sv = get(url)
            if "error" in sv:
                rows.append(dict(pasta=fo, servico=s["name"], tipo_servico=s["type"], camada_id="",
                                 nome="", tipo="", geometria="", srid="", n_feicoes="",
                                 obs=f"ERRO serviço: {sv['error'].get('code')} {sv['error'].get('message')}"))
                print("  X", s["name"], sv["error"].get("code"), flush=True)
                continue
            srid = (sv.get("spatialReference") or {}).get("latestWkid") or (sv.get("spatialReference") or {}).get("wkid")
            maxrec = sv.get("maxRecordCount", "")
            for lyr in sv.get("layers", []) + sv.get("tables", []):
                if lyr.get("subLayerIds"):
                    tipo, geom, n = "Group Layer", "", ""
                else:
                    tipo = lyr.get("type", "Table" if lyr in sv.get("tables", []) else "")
                    geom = lyr.get("geometryType", "")
                    n = f"{url}/{lyr['id']}/query"  # contado depois, em paralelo
                rows.append(dict(pasta=fo, servico=s["name"], tipo_servico=s["type"], camada_id=lyr["id"],
                                 nome=lyr["name"], tipo=tipo, geometria=geom, srid=srid, n_feicoes=n,
                                 obs=f"maxRecordCount={maxrec}"))
            print(" ", fo, s["name"], len(sv.get("layers", [])), flush=True)
    def contar(u):
        c = get(u, where="1=1", returnCountOnly="true", f="json")
        return c.get("count", f"erro:{c.get('error', {}).get('code')}")
    alvos = [r for r in rows if str(r["n_feicoes"]).startswith("http")]
    print("contando", len(alvos), "camadas...", flush=True)
    with ThreadPoolExecutor(N_THREADS) as ex:
        for r, n in zip(alvos, ex.map(contar, [r["n_feicoes"] for r in alvos])):
            r["n_feicoes"] = n
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "linhas ->", OUT)


if __name__ == "__main__":
    main()
