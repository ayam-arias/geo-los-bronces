# -*- coding: utf-8 -*-
"""Publica las capas nacionales, crea el mapa web de Chile y suma la historia y Chile a la Experience (mismo enlace)."""
import os, json, time, zipfile, tempfile, traceback, arcpy
B = os.environ.get("LOS_BRONCES") or os.path.dirname(os.path.abspath(__file__)); P = os.path.join(B, "03_proyecto"); D = os.path.join(B, "04_nacional", "capas"); L = open(os.path.join(B, "18.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
J = lambda f: json.load(open(os.path.join(B, f), encoding="utf-8"))
CAP = {
 "comunas_concesiones": ("POLYGON", "Superficie de la comuna con concesión minera (%)", {"region": "Región", "pct": "Superficie con concesión (%)", "n": "Concesiones que la tocan", "expl": "Explotación, constituidas", "explor": "Exploración, constituidas", "tram": "En trámite", "rel": "Depósitos de relaves"}, "{comuna}"),
 "relaves_chile": ("POINT", "Depósitos de relaves (Sernageomin, 2026)", {"faena": "Faena", "estado": "Estado", "tipo": "Tipo", "recurso": "Recurso", "comuna": "Comuna", "rio": "Río o estero más cercano", "d_rio": "Distancia al cauce (m)", "lago": "Lago o embalse a menos de 5 km", "d_lago": "Distancia al lago (m)", "apr": "Agua potable rural a menos de 5 km", "d_apr": "Distancia al agua potable rural (m)"}, "{nombre}"),
 "casos_chile": ("POINT", "Casos documentados, 1928-2026", {"que": "Qué pasó", "agua": "Agua afectada", "fuente": "Fuente", "url": "Enlace"}, "{anio} · {nombre}"),
 "bocatomas_mapocho": ("POINT", "Tomas de riego del Mapocho (CNR)", {"estado": "Situación", "comunas": "Comunas que riega", "km_red": "Red de canales (km)", "fuente": "Fuente"}, "{nombre}"),
 "muestras_oficiales": ("POINT", "Muestras de DGA, Achipia y SISS", {"fecha": "Fecha", "hora": "Hora", "mn_total": "Manganeso total (mg/L)", "veces_riego": "Veces la norma de riego", "cu_total": "Cobre total (mg/L)", "so4": "Sulfato (mg/L)", "fuente": "Fuente", "url": "Informe", "ubicacion": "Ubicación"}, "{punto}")}
try:
    from arcgis.gis import GIS
    try: from arcgis.gis._impl._dataclasses import SharingLevel
    except Exception: from arcgis.gis import SharingLevel
    g = GIS("pro"); st = J("agol_ids.json"); x = g.content.get(st["exb"]); w = g.content.get(st["wm"]); fo = g.content.folders.get("Los Bronces Mapocho 2026"); tmp = tempfile.mkdtemp()
    lim = "Trabajo independiente con datos públicos al 26-12-2026. No es un documento oficial. Una concesión no es una mina ni una fuente de contaminación; la cercanía indica exposición, no daño."
    cred = "Autor: Ian Arias Carrasco, Ingeniero en Geomensura y Cartografía (GeoIAN). Fuentes: Sernageomin, DGA, DOH, CNR, Achipia, SISS y prensa citada en cada caso."
    arcpy.env.overwriteOutput = True; GN = "LosBronces_Nacional_2026"; G = os.path.join(P, GN + ".gdb")
    if not arcpy.Exists(G): arcpy.management.CreateFileGDB(P, GN + ".gdb")
    for k, (gt, t, c, _) in CAP.items():
        fc = os.path.join(G, k); arcpy.conversion.JSONToFeatures(os.path.join(D, k + ".geojson"), fc, gt); arcpy.AlterAliasName(fc, t)
        for f in arcpy.ListFields(fc):
            if f.name in c: arcpy.management.AlterField(fc, f.name, new_field_alias=c[f.name])
        log("FC", k, arcpy.management.GetCount(fc)[0], [(f.name, f.type) for f in arcpy.ListFields(fc)])
    if st.get("fl3") and g.content.get(st["fl3"]): fl = g.content.get(st["fl3"])
    else:
        Z = os.path.join(P, GN + "_gdb.zip")
        with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
            for f in os.listdir(G):
                if not f.endswith(".lock"): z.write(os.path.join(G, f), GN + ".gdb/" + f)
        it = fo.add(item_properties={"title": GN + "_datos", "type": "File Geodatabase", "tags": "relaves,concesiones,Chile,GeoIAN", "snippet": "Capas nacionales de relaves, concesiones y casos."}, file=Z).result()
        fl = it.publish(publish_parameters={"name": GN, "maxRecordCount": 2000, "layerInfo": {"capabilities": "Query"}}, file_type="fileGeodatabase"); st["fl3"] = fl.id; json.dump(st, open(os.path.join(B, "agol_ids.json"), "w"))
    fl.update(item_properties={"title": "Chile 2026: relaves, concesiones por comuna y casos documentados", "snippet": "828 relaves con su distancia al agua, superficie comunal con concesión minera, casos documentados y muestras oficiales del Mapocho.", "accessInformation": cred, "licenseInfo": lim}); fl.sharing.sharing_level = SharingLevel.EVERYONE
    por = {}
    for l in fl.layers:
        fn = {f["name"] for f in l.properties.fields}
        for k, v in CAP.items():
            if set(v[2]) <= fn: por[k] = l
    log("SERVICIO", fl.id, fl.url, {k: v.properties.id for k, v in por.items()})
    C = lambda c, a=255: list(c) + [a]
    lin = lambda c, wd, a=255: {"type": "esriSLS", "style": "esriSLSSolid", "color": C(c, a), "width": wd}
    def pt(s, c, z, o=(255, 255, 255), ow=1): return {"type": "esriSMS", "style": s, "color": C(c), "size": z, "angle": 0, "xoffset": 0, "yoffset": 0, "outline": lin(o, ow)}
    pol = lambda c, a, o, ow, oa=255: {"type": "esriSFS", "style": "esriSFSSolid", "color": C(c, a), "outline": lin(o, ow, oa)}
    AZ, OS = (0, 150, 220), (50, 50, 50); EST = (("Activo", (255, 60, 80)), ("Inactivo", (255, 213, 74)), ("Abandonado", (232, 119, 42)), ("En construcción", (170, 120, 220)), ("En revisión", (150, 160, 180)))
    REN = {"comunas_concesiones": {"type": "classBreaks", "field": "pct", "minValue": -1, "classBreakInfos": [{"classMinValue": a, "classMaxValue": b, "label": t, "symbol": pol(c, al, (255, 255, 255), .4, 160)} for a, b, t, c, al in ((-1, 0.049, "Sin concesiones", (240, 240, 240), 60), (.049, 10, "Menos de 10 %", (253, 224, 190), 190), (10, 25, "10 a 25 %", (247, 178, 120), 200), (25, 50, "25 a 50 %", (226, 118, 70), 205), (50, 75, "50 a 75 %", (176, 62, 48), 210), (75, 100, "75 % o más", (110, 25, 35), 215))]},
     "relaves_chile": {"type": "uniqueValue", "field1": "estado", "field2": "agua2km", "fieldDelimiter": ",", "uniqueValueInfos": [{"value": f"{e},{q}", "label": e + (" · a menos de 2 km de agua" if q else ""), "symbol": pt("esriSMSCircle", c, 9 if q else 7, AZ if q else OS, 1.8 if q else .7)} for e, c in EST for q in (1, 0)]},
     "casos_chile": {"type": "simple", "label": "Caso documentado", "symbol": pt("esriSMSDiamond", (140, 40, 165), 15, (255, 255, 255), 1.6)},
     "bocatomas_mapocho": {"type": "simple", "label": "Toma de riego", "symbol": pt("esriSMSSquare", (80, 190, 235), 8, (20, 60, 90), 1)},
     "muestras_oficiales": {"type": "classBreaks", "field": "veces_riego", "minValue": 0, "classBreakInfos": [{"classMinValue": a, "classMaxValue": b, "label": t, "symbol": pt("esriSMSCircle", c, 11)} for a, b, t, c in ((0, 1, "Bajo la norma de riego", (53, 192, 142)), (1, 10, "1 a 10 veces la norma", (255, 200, 60)), (10, 2000, "Más de 10 veces", (230, 50, 70)))]}}
    def capa(k, vis=True, mn=0, mx=0):
        l = por[k]; ty = {f["name"]: f["type"] for f in l.properties.fields}
        fi = [{"fieldName": n, "label": a, "visible": True, **({"format": {"places": 1 if n in ("pct", "km_red", "veces_riego") else 3 if n in ("mn_total", "cu_total") else 0, "digitSeparator": True}} if ty[n] not in ("esriFieldTypeString",) else {})} for n, a in CAP[k][2].items()]
        ld = {"drawingInfo": {"renderer": REN[k]}}
        if mn: ld["minScale"] = mn
        if mx: ld["maxScale"] = mx
        return {"id": k, "title": CAP[k][1], "url": l.url, "itemId": fl.id, "layerType": "ArcGISFeatureLayer", "visibility": vis, "opacity": 1, "layerDefinition": ld, "popupInfo": {"title": CAP[k][3], "fieldInfos": fi, "popupElements": [{"type": "fields", "fieldInfos": fi}], "showAttachments": False}}
    # concesiones: servicio oficial en vivo, sin titulares en la ficha
    CS = "https://arcgisawa.sernageomin.cl/hosted/rest/services/Hosted/SNGM_Cartografia_Tematica/FeatureServer/0"
    fi = [{"fieldName": n, "label": a, "visible": True, **({"format": {"places": 0, "digitSeparator": True}} if n == "hectareas" else {})} for n, a in (("tipo_concesion", "Tipo"), ("situacion_concesion", "Situación"), ("hectareas", "Superficie (ha)"), ("numero_rol", "Rol"), ("comuna", "Comuna"))]
    uv = [("EXPLOTACION,CONSTITUIDA", "Explotación, constituida", (232, 100, 50)), ("EXPLORACION,CONSTITUIDA", "Exploración, constituida", (140, 90, 200)), ("EXPLOTACION,EN TRAMITE", "Explotación, en trámite", (60, 150, 80)), ("EXPLORACION,EN TRAMITE", "Exploración, en trámite", (140, 200, 120))]
    con = {"id": "concesiones", "title": "Concesiones mineras (Sernageomin, servicio oficial; acérquese para verlas)", "url": CS, "layerType": "ArcGISFeatureLayer", "visibility": True, "opacity": 1, "layerDefinition": {"minScale": 1200000, "definitionExpression": "situacion_concesion <> 'ELIMINADA'", "drawingInfo": {"renderer": {"type": "uniqueValue", "field1": "tipo_concesion", "field2": "situacion_concesion", "fieldDelimiter": ",", "uniqueValueInfos": [{"value": v, "label": t, "symbol": pol(c, 55, c, .8)} for v, t, c in uv]}}}, "popupInfo": {"title": "{nombre}", "fieldInfos": fi, "popupElements": [{"type": "fields", "fieldInfos": fi}, {"type": "text", "text": "Una concesión es un derecho sobre el subsuelo. No es una mina ni indica contaminación."}], "showAttachments": False}}
    base = w.get_data(); ext = {"xmin": -8570000, "ymin": -4650000, "xmax": -7350000, "ymax": -1960000, "spatialReference": {"wkid": 102100}}
    m2 = {"operationalLayers": [capa("comunas_concesiones", mx=1200000), con, capa("relaves_chile"), capa("casos_chile")], "baseMap": base["baseMap"], "spatialReference": {"wkid": 102100, "latestWkid": 3857}, "version": base["version"], "authoringApp": base.get("authoringApp", "ArcGISMapViewer"), "authoringAppVersion": base.get("authoringAppVersion", "2026.1"), "initialState": {"viewpoint": {"targetGeometry": ext}}}
    pr = {"title": "Chile 2026: concesiones, relaves y agua", "snippet": "Concesiones mineras, depósitos de relaves cerca del agua y casos documentados en Chile.", "tags": "relaves,concesiones mineras,agua,Chile,GeoIAN", "accessInformation": cred, "licenseInfo": lim, "text": json.dumps(m2, ensure_ascii=False)}
    if st.get("wm2") and g.content.get(st["wm2"]): w2 = g.content.get(st["wm2"]); w2.update(item_properties=pr)
    else:
        w2 = fo.add(item_properties={**pr, "type": "Web Map"}).result(); st["wm2"] = w2.id; json.dump(st, open(os.path.join(B, "agol_ids.json"), "w"))
    w2.sharing.sharing_level = SharingLevel.EVERYONE; log("MAPA2", w2.id, g.content.get(w2.id).access)
    # mapa del caso: suma tomas de riego y muestras
    op = [l for l in base["operationalLayers"] if l["id"] not in ("bocatomas_mapocho", "muestras_oficiales")]; i = next(n for n, l in enumerate(op) if l["title"].startswith("Descargas y derrames"))
    op[i:i] = [capa("bocatomas_mapocho"), capa("muestras_oficiales", False)]; base["operationalLayers"] = op; w.update(item_properties={"text": json.dumps(base, ensure_ascii=False), "licenseInfo": lim}); log("MAPA1", len(op), g.content.get(w.id).access)
    # Experience
    pub = x.resources.get("config/config.json", try_json=True); pub = pub if isinstance(pub, dict) else json.load(open(pub, encoding="utf-8")); old = J(os.path.join("respaldo_26dic", "exp_publicado.json"))
    if pub.get("publishTimestamp") != old.get("publishTimestamp") and "page_h" not in pub["pages"]: raise SystemExit("La Experience cambió desde el respaldo: no se toca.")
    ex = json.loads(open(os.path.join(B, "exp_nuevo.json"), encoding="utf-8").read().replace("@@WM2@@", w2.id)); now = int(time.time() * 1000); ex["timestamp"] = str(now); ex["publishTimestamp"] = now
    json.dump(ex, open(os.path.join(tmp, "config.json"), "w", encoding="utf-8"), ensure_ascii=False)
    x.update(item_properties={"text": json.dumps(ex, ensure_ascii=False), "accessInformation": cred + " Modelo de río y mar: Jorge Álvarez Ossandón (2026).", "licenseInfo": lim}); x.resources.update(file=os.path.join(tmp, "config.json"), folder_name="config", file_name="config.json")
    log("EXB", x.id, g.content.get(x.id).access, len(ex["pages"]))
except BaseException: log(traceback.format_exc())
log("FIN"); L.close()
