"""Refresh a reproducible snapshot from the City of Vienna WFS."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://data.wien.gv.at/daten/geo"
LAYERS = {
    "districts": ("BEZIRKSGRENZEOGD", "https://www.data.gv.at/katalog/datasets/2ee6b8bf-6292-413c-bb8b-bd22dbb2ad4b"),
    "playgrounds": ("SPIELPLATZPUNKTOGD", "https://www.data.gv.at/katalog/datasets/bd8b518b-d812-46f9-b367-4c1b660cfc99"),
    "water": ("TRINKBRUNNENOGD", "https://www.data.gv.at/datasets/2ed52078-7e55-40ea-8036-0d89118a06f4"),
    "transit": ("HALTESTELLEWLOGD", "https://tramwm.wienerlinien.at/de/web/guest/open-data"),
}

def fetch(layer):
    query = urlencode({"service":"WFS", "version":"2.0.0", "request":"GetFeature",
                       "typeNames":"ogdwien:"+layer, "outputFormat":"application/json", "srsName":"EPSG:4326"})
    url = BASE+"?"+query
    with urlopen(url, timeout=120) as r:
        raw = r.read()
    obj = json.loads(raw)
    features = obj["features"]
    if not features or int(obj.get("numberMatched", len(features))) != len(features):
        raise ValueError(f"Incomplete layer {layer}")
    return features, url, hashlib.sha256(raw).hexdigest()

def main():
    data, meta = {}, {}
    for key, (layer, source) in LAYERS.items():
        features, url, digest = fetch(layer)
        records = []
        for f in features:
            p, g = f["properties"], f["geometry"]
            if key == "districts":
                if g["type"] not in ("Polygon", "MultiPolygon"):
                    raise ValueError("Unexpected district geometry")
                records.append({"id":str(p["BEZNR"]), "name":p["NAMEK"], "geometry":g})
            else:
                if g["type"] != "Point":
                    continue
                if key == "water" and p.get("BASIS_TYP") not in (4,5,10,14,17,18):
                    continue
                name = p.get("ANL_NAME") or p.get("BEZEICHNUNG") or p.get("BASIS_TYP_TXT") or key
                records.append({"id":str(f["id"]), "name":name, "xy":g["coordinates"][:2],
                                "kind":p.get("TYP_DETAIL") if key=="playgrounds" else None})
        if not records:
            raise ValueError(f"Empty normalized layer {key}")
        data[key] = records
        meta[key] = {"source":source, "request":url, "raw_sha256":digest,
                     "source_count":len(features), "included_count":len(records), "license":"CC BY 4.0"}
    data["metadata"] = {"captured_utc":datetime.now(timezone.utc).isoformat(),
                        "attribution":"Datenquelle: Stadt Wien – data.wien.gv.at", "layers":meta}
    payload = json.dumps(data, ensure_ascii=False, separators=(",",":"))
    target = ROOT/"data"/"vienna.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(payload, encoding="utf-8")
    print("Saved", target, len(payload), "bytes")

if __name__ == "__main__":
    main()
