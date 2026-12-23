# -*- coding: utf-8 -*-
"""Publica las capas nuevas y actualiza EN SU LUGAR el mapa web y la Experience (mismos enlaces)."""
import os, json, time, zipfile, base64, tempfile, traceback, math, arcpy
B = os.environ.get("LOS_BRONCES", os.getcwd()); P = os.path.join(B, "03_proyecto"); L = open(os.path.join(B, "09.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
J = lambda f: json.load(open(os.path.join(B, f), encoding="utf-8"))
CAP = {
 "manganeso_medido": ("POINT", "Manganeso medido: máximo por punto (mg/L)", {"mn_max": "Manganeso máximo (mg/L)", "fecha_max": "Fecha del máximo", "veces": "Veces la norma de riego (0,2 mg/L)", "mn_ultimo": "Último valor publicado (mg/L)", "fecha_ult": "Fecha del último valor", "mn_previo": "Mediana previa, oct-nov (mg/L)", "n_muestras": "Muestras desde el 25-nov", "certeza": "Certeza", "fuente": "Fuente"}, "{punto}"),
 "muestreos_pendientes": ("POINT", "Muestras del mar y del Maipo: resultados pendientes", {"situacion": "Situación", "detalle": "Detalle", "agua_potable": "Agua potable", "fuente": "Fuente"}, "{punto}"),
 "deriva_modelada_mar": ("POINT", "MODELO: centro de la mancha en el mar (sin mediciones)", {"fecha": "Fecha", "tipo": "Tipo", "disuelto_t": "Manganeso disuelto modelado (t)", "rango_min_t": "Rango, mínimo (t)", "rango_max_t": "Rango, máximo (t)", "radio_p90_km": "Distancia que abarca el 90 % (km)", "certeza": "Certeza", "fuente": "Fuente"}, "Modelo, {fecha}"),
 "certeza_por_tramo": ("POLYLINE", "Certeza de los datos, por tramo de río", {"nivel": "Nivel de certeza", "n_mediciones": "Mediciones de laboratorio revisadas", "mn_medido_max": "Manganeso máximo medido (mg/L)", "modelo_p5": "Pico modelado, mínimo (mg/L)", "modelo_p95": "Pico modelado, máximo (mg/L)", "nota": "Nota", "fuente": "Fuente"}, "{tramo}")}
try:
    from arcgis.gis import GIS
    g = GIS("pro"); st = J("agol_ids.json"); x = g.content.get(st["exb"]); w = g.content.get(st["wm"]); fo = g.content.folders.get("Los Bronces Mapocho 2026")
    ex = x.get_data(); tmp = tempfile.mkdtemp(); pub_ = x.resources.get("config/config.json", try_json=True)
    pub_ = pub_ if isinstance(pub_, dict) else json.load(open(pub_, encoding="utf-8"))
    igual = json.dumps(ex["widgets"], sort_keys=True) == json.dumps(pub_["widgets"], sort_keys=True); log("borrador = publicado:", igual)
    wm = w.get_data(); R = os.path.join(B, "respaldo_antes_23dic"); os.makedirs(R, exist_ok=True)
    for n, d in (("experience.json", ex), ("mapa_web.json", wm)):
        if not os.path.exists(os.path.join(R, n)): json.dump(d, open(os.path.join(R, n), "w", encoding="utf-8"), ensure_ascii=False)
    if not igual: raise SystemExit("El borrador tiene cambios sin publicar: no se toca.")
    # --- geodatabase y servicio
    arcpy.env.overwriteOutput = True; G = os.path.join(P, "LosBronces_RioMar_2026.gdb"); D = os.path.join(P, "capas2")
    with zipfile.ZipFile(os.path.join(B, "capas2.zip")) as z: z.extractall(D)
    if not arcpy.Exists(G): arcpy.management.CreateFileGDB(P, "LosBronces_RioMar_2026.gdb")
    for k, (gt, t, c, _) in CAP.items():
        fc = os.path.join(G, k); arcpy.conversion.JSONToFeatures(os.path.join(D, k + ".geojson"), fc, gt); arcpy.AlterAliasName(fc, t)
        for f in arcpy.ListFields(fc):
            if f.name in c: arcpy.management.AlterField(fc, f.name, new_field_alias=c[f.name])
        log("FC", k, arcpy.management.GetCount(fc)[0], [(f.name, f.type) for f in arcpy.ListFields(fc)])
    lim = "Trabajo independiente con datos públicos al 23-12-2026. No es un documento oficial. Las capas rotuladas MODELO no son mediciones."
    cred = "Autor: Ian Arias Carrasco, Ingeniero en Geomensura y Cartografía (GeoIAN). Fuentes: SMA, DGA, Sernageomin, SBAP, SISS, BCN, INE, OpenStreetMap (ODbL), Copernicus Sentinel y GLO-30. Modelo de río y mar: Jorge Álvarez Ossandón (2026)."
    if st.get("fl2") and g.content.get(st["fl2"]): fl = g.content.get(st["fl2"])
    else:
        Z = os.path.join(P, "LosBronces_RioMar_2026_gdb.zip")
        with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
            for f in os.listdir(G):
                if not f.endswith(".lock"): z.write(os.path.join(G, f), "LosBronces_RioMar_2026.gdb/" + f)
        it = fo.add(item_properties={"title": "LosBronces_RioMar_2026_datos", "type": "File Geodatabase", "tags": "Los Bronces,Mapocho,Maipo,GeoIAN", "snippet": "Certeza de los datos y manganeso medido, de la mina al mar."}, file=Z).result()
        fl = it.publish(publish_parameters={"name": "LosBronces_RioMar_2026", "maxRecordCount": 2000, "layerInfo": {"capabilities": "Query"}}, file_type="fileGeodatabase"); st["fl2"] = fl.id; json.dump(st, open(os.path.join(B, "agol_ids.json"), "w"))
    fl.update(item_properties={"title": "Los Bronces 2026: del río al mar, medido y modelado", "snippet": "Manganeso medido, certeza por tramo, muestreos pendientes y mancha modelada en el mar.", "accessInformation": cred, "licenseInfo": lim})
    try:
        from arcgis.gis._impl._dataclasses import SharingLevel
    except Exception:
        from arcgis.gis import SharingLevel
    fl.sharing.sharing_level = SharingLevel.EVERYONE
    ids = {l.properties.name: l.properties.id for l in fl.layers}; log("SERVICIO", fl.id, fl.url, ids, g.content.get(fl.id).access)
    por = {}
    for l in fl.layers:
        fn = {f["name"] for f in l.properties.fields}
        for k, v in CAP.items():
            if set(v[2]) <= fn: por[k] = l
    log("mapeo", {k: v.properties.id for k, v in por.items()})
    # --- texto del evento del 19-dic
    try:
        ol = g.content.get(J("servicio.json")["id"]); ly = ol.layers[0]; up = []
        for f in ly.query(where="n=6", out_fields="*").features:
            f.attributes["detalle"] = "340 L/s sin neutralizar. El río tomó color verde. Hubo alerta sanitaria, emergencia agrícola, cierre de 19 bocatomas y paralización por 10 días. La empresa informó que detuvo la descarga el 20-dic a las 23:51; la SMA constató que seguía el 21-dic y presentó una denuncia. La empresa lo niega."; up.append(f)
        log("EVENTO", str(ly.edit_features(updates=up))[:200])
    except Exception as e: log("EVENTO ERR", str(e)[:200])
    # --- mapa web
    C = lambda c, a=255: list(c) + [a]
    def pt(s, col, z, o=(255, 255, 255)): return {"type": "esriSMS", "style": s, "color": C(col), "size": z, "angle": 0, "xoffset": 0, "yoffset": 0, "outline": {"type": "esriSLS", "style": "esriSLSSolid", "color": C(o), "width": 1.4}}
    def ln(col, wd, s="esriSLSSolid"): return {"type": "esriSLS", "style": s, "color": C(col), "width": wd}
    REN = {"manganeso_medido": {"type": "classBreaks", "field": "mn_max", "minValue": 0, "classBreakInfos": [{"classMinValue": a, "classMaxValue": b, "label": t, "symbol": pt("esriSMSCircle", c, z)} for a, b, t, c, z in ((0, 20, "Menos de 20", (190, 120, 205), 13), (20, 100, "20 a 100", (135, 30, 150), 19), (100, 500, "Más de 100", (70, 0, 95), 24))]},
           "muestreos_pendientes": {"type": "simple", "symbol": pt("esriSMSDiamond", (255, 213, 74), 18, (40, 40, 40))},
           "deriva_modelada_mar": {"type": "uniqueValue", "field1": "tipo", "uniqueValueInfos": [{"value": v, "label": v, "symbol": pt("esriSMSCircle", c, 8, (90, 40, 130))} for v, c in (("Simulación hasta el 21-dic", (205, 175, 230)), ("Pronóstico desde el 22-dic", (255, 255, 255)))]},
           "certeza_por_tramo": {"type": "uniqueValue", "field1": "nivel", "uniqueValueInfos": [{"value": v, "label": v, "symbol": ln(c, 9)} for v, c in (("Medido con frecuencia", (27, 127, 92)), ("Pocas mediciones", (232, 163, 23)), ("Sin mediciones en el modelo", (120, 126, 135)))]}}
    LAB = {"manganeso_medido": ("Text($feature.mn_max, '#,##0.0') + ' mg/L'", "esriServerPointLabelPlacementAboveRight", (70, 0, 95)), "muestreos_pendientes": ("'Mar: sin resultados publicados'", "esriServerPointLabelPlacementAboveRight", (40, 40, 40)), "deriva_modelada_mar": ("Right($feature.fecha, 5) + ' (modelo)'", "esriServerPointLabelPlacementCenterLeft", (90, 40, 130))}
    def capa(k):
        l = por[k]; ty = {f["name"]: f["type"] for f in l.properties.fields}; ld = {"drawingInfo": {"renderer": REN[k]}}
        if k in LAB: ld["drawingInfo"]["labelingInfo"] = [{"labelExpressionInfo": {"expression": LAB[k][0]}, "labelPlacement": LAB[k][1], "minScale": 0, "maxScale": 0, "symbol": {"type": "esriTS", "color": C(LAB[k][2]), "haloColor": [255, 255, 255, 240], "haloSize": 1.6, "font": {"family": "Arial", "size": 9, "style": "normal", "weight": "bold", "decoration": "none"}}}]
        fi = [{"fieldName": n, "label": a, "visible": True, **({"format": {"places": 0 if n in ("veces", "n_muestras", "n_mediciones", "radio_p90_km") else 2 if n.startswith("mn_") else 1, "digitSeparator": True}} if ty[n] in ("esriFieldTypeDouble", "esriFieldTypeInteger", "esriFieldTypeSmallInteger", "esriFieldTypeBigInteger") else {})} for n, a in CAP[k][2].items()]
        return {"id": k, "title": CAP[k][1], "url": l.url, "itemId": fl.id, "layerType": "ArcGISFeatureLayer", "visibility": k != "deriva_modelada_mar", "opacity": 1, "showLabels": k in LAB, "layerDefinition": ld, "popupInfo": {"title": CAP[k][3], "fieldInfos": fi, "popupElements": [{"type": "fields"}], "showAttachments": False}}
    ops = [o for o in wm["operationalLayers"] if o["id"] not in CAP]
    for o in ops:
        if o["id"] == "muestras_calidad": o["title"] = "Otras muestras de agua: manganeso (mg/L)"; o["visibility"] = False
    i = next(n for n, o in enumerate(ops) if o["id"] == "ruta_tramos"); ops.insert(i, capa("certeza_por_tramo")); ops += [capa("deriva_modelada_mar"), capa("muestreos_pendientes"), capa("manganeso_medido")]
    wm["operationalLayers"] = ops
    M = lambda lo, la: (lo * 111319.49079, math.log(math.tan((90 + la) * math.pi / 360)) * 6378137)
    def ext(a, b, c_, d): x0, y0 = M(a, b); x1, y1 = M(c_, d); return {"xmin": x0, "ymin": y0, "xmax": x1, "ymax": y1, "spatialReference": {"wkid": 102100, "latestWkid": 3857}}
    E1 = ext(-71.80, -33.92, -70.18, -33.08); nb = [("De la mina al mar", E1), ("Desembocadura del Maipo", ext(-71.95, -33.80, -71.40, -33.45))]
    wm["bookmarks"] = [{"name": n, "extent": e, "viewpoint": {"targetGeometry": e}} for n, e in nb] + [b for b in wm.get("bookmarks", []) if b["name"] not in dict(nb)]
    wm["initialState"] = {"viewpoint": {"targetGeometry": E1}}
    w.update(item_properties={"text": json.dumps(wm), "licenseInfo": lim, "accessInformation": cred}); log("WEBMAP", w.id, len(ops))
    # --- Experience: se cambian solo los textos afectados
    W = ex["widgets"]; por_l = {v.get("label"): k for k, v in W.items()}
    def camb(lb, pares):
        t = W[por_l[lb]]["config"]["text"]
        for a, b in pares:
            if b in t: continue
            if t.count(a) != 1: raise ValueError(f"{lb}: '{a[:60]}' aparece {t.count(a)} veces")
            t = t.replace(a, b)
        W[por_l[lb]]["config"]["text"] = t
    camb("Encabezado", [("Datos al 22-dic-2026", "Datos al 23-dic-2026")])
    camb("Resumen", [("Entre el <strong>25 de noviembre y el 19 de diciembre de 2026</strong>", "Desde el <strong>25 de noviembre de 2026</strong>"),
        ("<li><strong>15,13 mg/L</strong> de manganeso disuelto en Los Almendros el 3-dic: 76 veces la norma de riego de 0,2 mg/L (BioBioChile, 2026a).</li>", "<li><strong>95,25 mg/L</strong> de manganeso total en Los Almendros el 20-dic: 476 veces la norma de riego de 0,2 mg/L (Diario Financiero, 2026). Antes de la emergencia la mediana era 0,64 mg/L, ya sobre esa norma.</li>"),
        ("<li><strong>Círculos morados</strong>: muestras de agua; a mayor tamaño, más manganeso.</li>", "<li><strong>Círculos morados</strong>: manganeso máximo medido en cada punto.</li><li><strong>Borde verde, ámbar o gris del río</strong>: cuánto se ha medido en ese tramo.</li><li><strong>Rombo amarillo</strong>: mar y desembocadura, con resultados pendientes.</li>"),
        ("Situación al 22-dic-2026.", "Situación al 23-dic-2026.")])
    camb("Cronología", [("<li><strong>22-dic</strong>. Vence el plazo de Sernageomin para llevar a cero los aportes al tranque.</li>",
        "<li><strong>20-dic</strong>. Los Almendros: 95,25 mg/L de manganeso y 166 mg/L de cobre. La empresa informa que detuvo la descarga a las 23:51.</li><li><strong>21-dic</strong>. La SMA constata que la descarga seguía y luego denuncia información incorrecta. La empresa lo niega. La desembocadura del Maipo amanece verde.</li><li><strong>22-dic</strong>. Vence a las 23:59 el plazo de Sernageomin para dejar de enviar líquidos al tranque. El Ministerio de Agricultura confirma que se regó con agua contaminada desde el 25-nov.</li><li><strong>23-dic</strong>. Se conoce una minuta del Gobierno: si no se detiene el ingreso de líquidos, el tranque <strong>podría desbordar entre el 31-dic y la primera semana de enero</strong> (Ex-Ante, 2026). La empresa dice que ya lo cortó; Sernageomin lo verifica en terreno. El ministro de Minería señaló que los antecedentes no indican una falla inminente.</li>")])
    camb("Mediciones", [("<li>San Francisco, 26-nov: 10,9 mg/L (55 veces), pH 3,81.</li>", "<li><strong>Los Almendros, 20-dic: 95,25 mg/L (476 veces), manganeso total.</strong></li><li>Los Almendros, 19-dic: 94,10 mg/L (471 veces), total.</li><li>San Francisco (SF-VTO), 3-dic: 178 mg/L (890 veces), total.</li><li>Los Almendros, 3-dic: 46,98 mg/L (235 veces), total; máximo antes del 19-dic.</li><li>El Arrayán, 4-dic: 18,77 mg/L (94 veces).</li><li>Quinta Normal, 4-dic: 14,45 mg/L (72 veces).</li><li>San Francisco, 26-nov: 10,9 mg/L (55 veces), pH 3,81.</li>"),
        ("<li>Los Almendros, 3-dic: 15,13 mg/L (76 veces).</li>", "<li>Los Almendros, 3-dic, otra muestra del día: 15,13 mg/L disuelto (76 veces).</li>")])
    camb("Fuentes", [("<li>BioBioChile. (2026a, 8 de diciembre).", "<li>Álvarez Ossandón, J. (2026). <em>Derrame de Los Bronces: del río al mar</em> [Código y datos]. GitHub. <a href=\"https://github.com/jaossandon/geociencias-sig/tree/main/derrame-mapocho-oceano\" target=\"_blank\" rel=\"noopener noreferrer\">Enlace</a></li><li>BioBioChile. (2026a, 8 de diciembre)."),
        ("<li>El Desconcierto. (2026). <em>Antes del último derrame", "<li>Diario Financiero. (2026). <em>Los Bronces: cronología de las fallas, riesgos y posibles sanciones</em>. <a href=\"https://www.df.cl/empresas/mineria/los-bronces-cronologia-de-las-fallas-riesgos-y-posibles-sanciones\" target=\"_blank\" rel=\"noopener noreferrer\">Enlace</a></li><li>Emol. (2026, 23 de diciembre). <em>Eventual desborde del tranque Pérez Caldera</em>. <a href=\"https://www.emol.com/noticias/Nacional/2026/12/23/1220792/derrames-tranque-perez-caldera-mapocho.html\" target=\"_blank\" rel=\"noopener noreferrer\">Enlace</a></li><li>Ex-Ante. (2026). <em>Los Bronces: minuta del Gobierno alerta \"riesgo crítico\" de desborde</em>. <a href=\"https://www.ex-ante.cl/nacional/los-bronces-minuta-riesgo-critico-desborde/\" target=\"_blank\" rel=\"noopener noreferrer\">Enlace</a></li><li>RedOcean. (2026). <em>Derrame Mapocho-Maipo: dos fuentes de información, diferente resultado</em> [Video]. Instagram.</li><li>Snowdata. (2026). <em>Monitoreo Los Bronces</em>. <a href=\"https://www.snowdata.cl/losbronces\" target=\"_blank\" rel=\"noopener noreferrer\">Enlace</a></li><li>Territorio SIG. (2026). <em>¿Qué está en juego aguas abajo?</em> [Publicación]. LinkedIn.</li><li>El Desconcierto. (2026). <em>Antes del último derrame"),
        ("<li>Las muestras son de laboratorios y puntos distintos: no son directamente comparables.</li>", "<li>Las muestras son de laboratorios y puntos distintos, y unas informan metal total y otras disuelto: no son directamente comparables.</li><li>Los valores del 18 al 20-dic se tomaron de Diario Financiero, que cita el expediente de la SMA.</li><li>Los datos de laboratorio de la SMA los entrega la propia empresa, con un laboratorio acreditado.</li>")])
    img = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(B, "grafico_mn.jpg"), "rb").read()).decode(); tx = J("textos2.json")["nuevo"].replace("@@IMG@@", img)
    nm = "Río abajo y mar"
    if nm not in por_l:
        b0 = json.loads(json.dumps(W[por_l["Mediciones"]])); b0["id"] = "widget_40"; b0["label"] = nm; W["widget_40"] = b0; por_l[nm] = "widget_40"
        vm = next(k for k, v in ex["views"].items() if v["label"] == "Mediciones"); lm = ex["views"][vm]["layout"]["LARGE"]
        ly = json.loads(json.dumps(ex["layouts"][lm]).replace(f'"{por_l["Mediciones"]}"', '"widget_40"')); ly["label"] = "layout_v40"; ex["layouts"]["layout_v40"] = ly
        ex["views"]["view_40"] = {"id": "view_40", "label": nm, "layout": {"LARGE": "layout_v40"}}
        for lst in (W["widget_2"]["config"]["data"]["views"], ex["sections"]["section_1"]["views"]): lst.insert(lst.index(vm) + 1, "view_40")
    W[por_l[nm]]["config"]["text"] = tx
    now = str(int(time.time() * 1000)); ex["timestamp"] = now; ex["publishTimestamp"] = int(now)
    json.dump(ex, open(os.path.join(tmp, "config.json"), "w", encoding="utf-8"), ensure_ascii=False)
    x.update(item_properties={"text": json.dumps(ex), "licenseInfo": lim, "accessInformation": cred}); x.resources.update(file=os.path.join(tmp, "config.json"), folder_name="config", file_name="config.json")
    x = g.content.get(x.id); log("EXB", x.id, x.access, g.content.get(w.id).access, g.content.get(fl.id).access, len(ex["views"]))
except BaseException: log(traceback.format_exc())
log("FIN"); L.close()
