"""Passo 2 — Baixa camadas do SIGLON em GeoJSON (EPSG:4326), paginando.

Uso: python scripts/02_baixar_camadas.py <url_da_camada> <nome_saida> [<url> <nome> ...]
  ex.: python scripts/02_baixar_camadas.py \
       https://geo.londrina.pr.gov.br/server/rest/services/CMTUGeral/CmtuBoaPraca/MapServer/0 boa_praca
Saída: dados/brutos/<nome>.geojson
"""
import json
import sys
import time
from pathlib import Path

import requests

OUT = Path(__file__).resolve().parents[1] / "dados" / "brutos"
PAUSA = 1.0
S = requests.Session()
S.headers["User-Agent"] = "pesquisa-academica-aridez/0.1"


def get(url, **params):
    for tent in range(4):
        try:
            r = S.get(url, params=params, timeout=180)
            time.sleep(PAUSA)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            print("   tentativa", tent + 1, "falhou:", str(e)[:100])
            time.sleep(5 * (tent + 1))
    raise RuntimeError(f"falha em {url}")


def baixar(url, nome):
    meta = get(url, f="pjson")
    maxrec = min(int(meta.get("maxRecordCount") or 1000), 2000)
    n = get(f"{url}/query", where="1=1", returnCountOnly="true", f="json")["count"]
    print(f"{nome}: {n} feições, srid serviço={meta.get('extent', {}).get('spatialReference', {}).get('latestWkid')}, página={maxrec}")
    oid = meta.get("objectIdField") or next(
        (f["name"] for f in meta.get("fields", []) if f["type"] == "esriFieldTypeOID"), "OBJECTID")
    feats, off = [], 0
    while off < n:
        d = get(f"{url}/query", where="1=1", outFields="*", outSR=4326, f="geojson",
                resultOffset=off, resultRecordCount=maxrec, orderByFields=oid)
        if "error" in d:
            raise RuntimeError(f"erro na query: {d['error']}")
        lote = d.get("features", [])
        if not lote:
            break
        feats += lote
        off += len(lote)
        print(f"   {off}/{n}")
    if feats and all(f.get("geometry") is None for f in feats):
        # Alguns serviços (ex.: CMTUGeral/CmtuBoaPraca) não servem a geometria na query,
        # só atributos. Recupera o retângulo envolvente de cada feição (returnExtentOnly).
        print("   geometria não servida: recuperando bbox por feição (EPSG:4326)")
        for i, f in enumerate(feats):
            fid = f.get("id", f["properties"].get(oid))
            e = get(f"{url}/query", where=f"{oid}={fid}", returnExtentOnly="true", outSR=4326, f="json")["extent"]
            if e.get("xmin") is not None:
                x0, y0, x1, y1 = e["xmin"], e["ymin"], e["xmax"], e["ymax"]
                f["geometry"] = {"type": "Polygon", "coordinates": [[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]}
            f["properties"]["geom_tipo"] = "bbox"
            if i % 25 == 0:
                print(f"   bbox {i}/{len(feats)}")
    if len(feats) != n:
        print(f"   ATENÇÃO: baixadas {len(feats)} de {n}")
    fc = {"type": "FeatureCollection", "features": feats,
          "properties": {"fonte": url, "acesso": time.strftime("%Y-%m-%d")}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{nome}.geojson").write_text(json.dumps(fc, ensure_ascii=False))
    print(f"   -> {OUT / (nome + '.geojson')} ({len(feats)})")


if __name__ == "__main__":
    a = sys.argv[1:]
    for url, nome in zip(a[::2], a[1::2]):
        baixar(url.rstrip("/"), nome)
