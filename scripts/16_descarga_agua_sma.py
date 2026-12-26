# -*- coding: utf-8 -*-
"""Descarga capas nacionales publicas (sin RUT ni nombres de titulares)."""
import os, json, gzip, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(B, "04_nacional"); os.makedirs(D, exist_ok=True)
L = open(os.path.join(B, "16.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
def js(u, **k):
    k.setdefault("f", "json"); d = urllib.parse.urlencode(k).encode()
    for i in range(5):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(u, data=d, headers={"User-Agent": "Mozilla/5.0 GeoIAN"}), timeout=120).read())
            if "error" in r: raise RuntimeError(str(r["error"])[:200])
            return r
        except Exception as e:
            er = e; time.sleep(2 * (i + 1))
    raise er
def baja(n, u, campos, where="1=1", paso=1000, tol=None):
    p = os.path.join(D, n + ".json.gz")
    if os.path.exists(p): log("ya", n); return
    try:
        m = js(u); oid = next(f["name"] for f in m["fields"] if f["type"] == "esriFieldTypeOID")
        ids = sorted(js(u + "/query", where=where, returnIdsOnly="true")["objectIds"]); tr = [ids[i:i + paso] for i in range(0, len(ids), paso)]
        kw = {"geometryPrecision": 5};
        if tol: kw["maxAllowableOffset"] = tol
        def una(t):
            r = js(u + "/query", where="(%s) AND %s>=%d AND %s<=%d" % (where, oid, t[0], oid, t[-1]), outFields=campos, outSR=4326, returnGeometry="true", **kw)
            return [[f["attributes"], f.get("geometry")] for f in r["features"]]
        with ThreadPoolExecutor(5) as x: S = [f for q in x.map(una, tr) for f in q]
        with gzip.open(p, "wt", encoding="utf-8") as z: json.dump({"url": u, "geom": m.get("geometryType"), "bajado": time.strftime("%Y-%m-%d %H:%M"), "n_servicio": len(ids), "f": S}, z, ensure_ascii=False)
        log("OK", n, len(ids), len(S), os.path.getsize(p))
    except Exception as e: log("ERR", n, str(e)[:300])
def capas(u):
    try:
        d = js(u)
        for l in d.get("layers", []) + d.get("tables", []):
            try:
                x = js(u + "/%s" % l["id"]); log("  ", u.split("/")[-2], l["id"], x.get("name"), x.get("geometryType"), js(u + "/%s/query" % l["id"], where="1=1", returnCountOnly="true").get("count") if x.get("fields") else "", [f["name"] for f in (x.get("fields") or [])], "|", (x.get("description") or "")[:120].replace("\n", " "))
            except Exception as e: log("  ", l["id"], l["name"], "ERR", str(e)[:80])
    except Exception as e: log("ERR", u, str(e)[:100])
R = "https://services1.arcgis.com/OyjvVdFTl5hfSdX3/arcgis/rest/services/Catastro_Relaves_Dashboard/FeatureServer"; I = "https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/"; H = I + "Recursos_hidricos_glaciares/MapServer/"
C = "https://arcgisawa.sernageomin.cl/hosted/rest/services/Hosted/SNGM_Cartografia_Tematica/FeatureServer/0"
A = I + "Areas_proteccion_oficial2/MapServer/"
baja("humedales", A + "30", "NOMBRE,COMUNA,REGION,HECTAREAS", tol=0.0003); baja("ramsar_snaspe", A + "41", "NOMBRE_TOT,CATEGORIA,REGION", paso=20, tol=0.002); baja("santuarios", A + "40", "NombreOrig,designacio", tol=0.0005)
baja("sma_procedimientos", I + "Procedimientos_sancionatorios/MapServer/0", "Expediente,Nombre,CategoriaEconomicaNombre,ComunaNombre,RegionNombre,FechaInicio,FechaTermino,Estado,UrlSnifa,Latitud,Longitud")
baja("sma_multas", I + "Registro_sanciones/MapServer/0", "Expediente,UnidadFiscalizable,Categoria,ComunaNombre,FechaInicio,FechaTermino,MultaTotalUTA,TipoSancion,PagoMulta,URLSnifa")
baja("sma_clausuras", I + "Registro_sanciones/MapServer/2", "Expediente,UnidadFiscalizable,Categoria,ComunaNombre,FechaTermino,MultaTotalUTA,TipoSancion,URLSnifa")
baja("sma_provisionales", I + "Medidas_provisionales/MapServer/0", "Expediente,UnidadFiscalizable,Categoria,Comuna,Estado,MedidaProvisionalFechaInicio,URLSnifa,Latitud,Longitud")
baja("faenas", I + "Industria_y_actividades/MapServer/2", "categoria,faena,tipo_faena,pasta,situacion,comuna,region")
log("FIN")
