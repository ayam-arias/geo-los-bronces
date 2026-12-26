# -*- coding: utf-8 -*-
"""Descarga capas nacionales publicas (sin RUT ni nombres de titulares)."""
import os, json, gzip, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(B, "04_nacional"); os.makedirs(D, exist_ok=True)
L = open(os.path.join(B, "14.log"), "w", encoding="utf-8")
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
capas(R)
for i in (2, 27, 31): baja("relaves_%d" % i, R + "/%d" % i, "*")
for s in ("Areas_proteccion_oficial2", "Procedimientos_sancionatorios", "Medidas_provisionales", "Registro_sanciones", "Industria_y_actividades", "Otras_bajo_proteccion", "Monitoreo_ambiental"): capas(I + s + "/MapServer")
baja("concesiones", C, "objectid,numero_rol,nombre,hectareas,situacion_concesion,tipo_concesion,comuna,dpa_comuna,ano_inscripcion,origen,fecha_creacion,fecha_actualizacion", paso=1500)
baja("lagos", H + "5", "NOMBRE,TIPO,AREA_KM2,REGION,COMUNA,USO", tol=0.0002)
baja("apr", H + "1", "Cod_APR,Region,Comuna,Servicio,Nombre,Ben_est,Estado"); baja("bocatomas", H + "0", "CODBOC,NOMCAN,FUENHID,TIPFUEN,ESTADO,COD_COM")
baja("cuencas", H + "10", "COD_CUEN,NOM_CUEN,AREAKM2", paso=20, tol=0.002)
baja("comunas", "https://arcgisawa.sernageomin.cl/hosted/rest/services/Hosted/SNGM_Cartografia_Tematica/FeatureServer/1", "cut_com,region,provincia,comuna", paso=20, tol=0.001)
baja("drenaje", H + "2", "NOMBRE,TIPO,COD_CUEN", tol=0.0003)
log("FIN")
