# -*- coding: utf-8 -*-
"""Carta A2 en ArcGIS Pro: Los Bronces y la cuenca del Maipo, con inserto nacional. No toca los mapas ni layouts anteriores."""
import os, json, math, traceback, arcpy
B = os.environ["LOS_BRONCES"]; P = os.path.join(B, "03_proyecto"); G1 = os.path.join(P, "LosBronces_2026.gdb"); G2 = os.path.join(P, "LosBronces_RioMar_2026.gdb"); G3 = os.path.join(P, "LosBronces_Nacional_2026.gdb")
NM = "Carta Los Bronces - Mapocho - Maipo 2026"; NC = "Carta - Chile concesiones y relaves"
L = open(os.path.join(B, "19.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
try:
    p = arcpy.mp.ArcGISProject("CURRENT"); arcpy.env.overwriteOutput = True; arcpy.env.addOutputsToMap = False
    try: SR = arcpy.SpatialReference(5361); assert SR.name
    except Exception: SR = arcpy.SpatialReference(32719)
    log("SR", SR.name, SR.factoryCode)
    for l in p.listLayouts(NM): p.deleteItem(l)
    for q in (NM, NC):
        for m in p.listMaps(q): p.deleteItem(m)
    # concesiones del area, desde la descarga del servicio oficial
    fcC = os.path.join(G3, "concesiones_cuenca")
    if not arcpy.Exists(fcC):
        import gzip
        d = json.load(gzip.open(os.path.join(B, "04_nacional", "concesiones.json.gz"), "rt", encoding="utf-8"))["f"]
        arcpy.management.CreateFeatureclass(G3, "concesiones_cuenca", "POLYGON", spatial_reference=arcpy.SpatialReference(4326))
        for n, t, z in (("nombre", "TEXT", 120), ("rol", "TEXT", 20), ("clase", "TEXT", 40), ("ha", "DOUBLE", None)): arcpy.management.AddField(fcC, n, t, field_length=z)
        k = 0
        with arcpy.da.InsertCursor(fcC, ["SHAPE@", "nombre", "rol", "clase", "ha"]) as c:
            for a, g in d:
                if not g or a["situacion_concesion"] == "ELIMINADA": continue
                q = g["rings"][0][0]
                if not (-72.1 < q[0] < -69.7 and -34.2 < q[1] < -32.7): continue
                cl = "En trámite" if a["situacion_concesion"] == "EN TRAMITE" else ("Explotación" if a["tipo_concesion"] == "EXPLOTACION" else "Exploración")
                c.insertRow([arcpy.AsShape({"rings": g["rings"], "spatialReference": {"wkid": 4326}}, True), a["nombre"], a["numero_rol"], cl, a["hectareas"]]); k += 1
        log("concesiones_cuenca", k)
    circ = [[math.cos(i * math.pi / 18), math.sin(i * math.pi / 18)] for i in range(37)]
    SHP = {"circle": circ, "diamond": [[0, -1], [1, 0], [0, 1], [-1, 0], [0, -1]], "square": [[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]}
    col = lambda c, a=100: {"type": "CIMRGBColor", "values": list(c) + [a]}
    def S(g, c, w=1, st="circle", oc=None, ow=1, a=100):
        if g == "pt": return {"type": "CIMPointSymbol", "symbolLayers": [{"type": "CIMVectorMarker", "enable": True, "size": w, "frame": {"xmin": -1, "ymin": -1, "xmax": 1, "ymax": 1}, "markerGraphics": [{"type": "CIMMarkerGraphic", "geometry": {"rings": [SHP[st]]}, "symbol": {"type": "CIMPolygonSymbol", "symbolLayers": [{"type": "CIMSolidStroke", "enable": True, "width": ow, "color": col(oc or (255, 255, 255))}, {"type": "CIMSolidFill", "enable": True, "color": col(c)}]}}], "respectFrame": True}], "haloSize": 1, "scaleX": 1, "angleAlignment": "Display"}
        if g == "ln": return {"type": "CIMLineSymbol", "symbolLayers": [{"type": "CIMSolidStroke", "enable": True, "capStyle": "Round", "joinStyle": "Round", "width": w, "color": col(c)}] + ([{"type": "CIMSolidStroke", "enable": True, "capStyle": "Round", "joinStyle": "Round", "width": w + 2, "color": col(oc)}] if oc else [])}
        return {"type": "CIMPolygonSymbol", "symbolLayers": [{"type": "CIMSolidStroke", "enable": True, "width": ow, "color": col(oc or c)}, {"type": "CIMSolidFill", "enable": True, "color": col(c, a)}]}
    ref = lambda s: {"type": "CIMSymbolReference", "symbol": s}
    sim = lambda s: {"type": "CIMSimpleRenderer", "patch": "Default", "symbol": ref(s)}
    def uv(f, L_): return {"type": "CIMUniqueValueRenderer", "fields": [f], "useDefaultSymbol": False, "groups": [{"type": "CIMUniqueValueGroup", "heading": "", "classes": [{"type": "CIMUniqueValueClass", "label": t, "patch": "Default", "visible": True, "values": [{"type": "CIMUniqueValue", "fieldValues": [v]}], "symbol": ref(s)} for v, t, s in L_]}]}
    def cb(f, L_, mn=0): return {"type": "CIMClassBreaksRenderer", "classBreakType": "GraduatedColor", "classificationMethod": "Manual", "field": f, "minimumBreak": mn, "showInAscendingOrder": True, "breaks": [{"type": "CIMClassBreak", "label": t, "patch": "Default", "upperBound": u, "symbol": ref(s)} for u, t, s in L_]}
    tmp = os.path.join(P, "simbologia"); os.makedirs(tmp, exist_ok=True); K = [0]
    def capa(m, fc, t, R, lab=None, q=None):
        ly = m.addDataFromPath(fc); ly.name = t
        if q: ly.definitionQuery = q
        K[0] += 1; fx = os.path.join(tmp, "carta_%d.lyrx" % K[0])
        if os.path.exists(fx): os.remove(fx)
        ly.saveACopy(fx); jd = json.load(open(fx, encoding="utf-8")); jd["layerDefinitions"][0]["renderer"] = R; json.dump(jd, open(fx, "w", encoding="utf-8"), ensure_ascii=False)
        m.removeLayer(ly); m.addLayer(arcpy.mp.LayerFile(fx), "TOP"); ly = m.listLayers(t)[0]; ly.visible = True
        if lab:
            ly.showLabels = True; lc = ly.listLabelClasses()[0]; lc.expression = lab[0]
            try:
                d = ly.getDefinition("V3"); ts = d.labelClasses[0].textSymbol.symbol; ts.height = lab[1]; ts.fontStyleName = "Bold"; ts.haloSize = 1.2
                h = arcpy.cim.CreateCIMObjectFromClassName("CIMPolygonSymbol", "V3"); f = arcpy.cim.CreateCIMObjectFromClassName("CIMSolidFill", "V3"); cc = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3"); cc.values = [255, 255, 255, 100]; f.color = cc; f.enable = True; h.symbolLayers = [f]; ts.haloSymbol = h; ly.setDefinition(d)
            except Exception as e: log("halo", t, str(e)[:120])
        log("capa", t); return ly
    ORO, AZ = (232, 119, 42), (27, 42, 74)
    REL = [("Activo", "Relave activo", S("pt", (225, 40, 60), 8, "square", (40, 40, 40), .7)), ("Inactivo", "Relave inactivo", S("pt", (255, 213, 74), 8, "square", (40, 40, 40), .7)), ("Abandonado", "Relave abandonado", S("pt", ORO, 8, "square", (40, 40, 40), .7))]
    m = p.createMap(NM); m.spatialReference = SR
    try: m.addBasemap("Topographic") if False else None
    except Exception: pass
    for bl in reversed(p.listMaps("Mapa")[0].listLayers()):
        if bl.isBasemapLayer if hasattr(bl, "isBasemapLayer") else True:
            try: m.addLayer(bl, "BOTTOM") if not m.listLayers() else m.addLayer(bl, "TOP")
            except Exception as e: log("base", str(e)[:100])
    capa(m, fcC, "Concesiones mineras", uv("clase", [("Explotación", "Explotación, constituida", S("pg", (232, 100, 50), oc=(200, 80, 40), ow=.35, a=16)), ("Exploración", "Exploración, constituida", S("pg", (140, 90, 200), oc=(120, 70, 180), ow=.35, a=16)), ("En trámite", "En trámite", S("pg", (90, 170, 90), oc=(60, 140, 70), ow=.35, a=16))]))
    capa(m, os.path.join(G1, "hidrografia"), "Hidrografía", sim(S("ln", (70, 140, 205), .9)))
    capa(m, os.path.join(G2, "certeza_por_tramo"), "Río desde la mina, según cuánto se midió", uv("nivel", [("Medido con frecuencia", "Medido con frecuencia", S("ln", (27, 127, 92), 4.5, oc=(255, 255, 255))), ("Pocas mediciones", "Pocas mediciones", S("ln", (232, 163, 23), 4.5, oc=(255, 255, 255))), ("Sin mediciones en el modelo", "Sin mediciones en el modelo", S("ln", (110, 116, 126), 4.5, oc=(255, 255, 255)))]))
    capa(m, os.path.join(G3, "relaves_chile"), "Depósitos de relaves", uv("estado", REL), q="estado IN ('Activo','Inactivo','Abandonado')")
    capa(m, os.path.join(G3, "bocatomas_mapocho"), "Toma de riego del Mapocho (CNR)", sim(S("pt", (80, 190, 235), 6.5, "circle", (20, 60, 90), 1)))
    capa(m, os.path.join(G1, "plantas_agua_potable"), "Planta de agua potable", sim(S("pt", (0, 92, 175), 9, "square")))
    capa(m, os.path.join(G1, "eventos_descarga"), "Descarga o derrame", sim(S("pt", (200, 20, 30), 12, "diamond")))
    capa(m, os.path.join(G2, "muestreos_pendientes"), "Mar: muestras sin resultado publicado", sim(S("pt", (255, 213, 74), 15, "diamond", (40, 40, 40))))
    capa(m, os.path.join(G2, "manganeso_medido"), "Manganeso máximo medido", cb("mn_max", [(20, "Menos de 20 mg/L", S("pt", (190, 120, 205), 11)), (100, "20 a 100 mg/L", S("pt", (135, 30, 150), 15)), (500, "Más de 100 mg/L", S("pt", (70, 0, 95), 19))]), ("Replace(Text($feature.mn_max, '#,##0.##'), '.', ',') + ' mg/L'", 14))
    mc = p.createMap(NC); mc.spatialReference = SR
    for l in list(mc.listLayers()): mc.removeLayer(l)
    CL = [(.049, "Sin concesiones", (235, 235, 235)), (10, "Menos de 10 %", (253, 224, 190)), (25, "10 a 25 %", (247, 178, 120)), (50, "25 a 50 %", (226, 118, 70)), (75, "50 a 75 %", (176, 62, 48)), (100, "75 % o más", (110, 25, 35))]
    capa(mc, os.path.join(G3, "comunas_concesiones"), "Superficie comunal con concesión", cb("pct", [(u, t, S("pg", c, oc=(255, 255, 255), ow=.15)) for u, t, c in CL], -1))
    capa(mc, os.path.join(G3, "relaves_chile"), "Relave a menos de 2 km del agua", sim(S("pt", (0, 150, 220), 3.6, "circle", (255, 255, 255), .3)), q="agua2km = 1")
    for t in mc.listTables() + m.listTables(): pass
    # ---- layout A2
    lo = p.createLayout(594, 420, "MILLIMETER", NM)
    def rec(x, y, w, h): return arcpy.Polygon(arcpy.Array([arcpy.Point(*q) for q in ((x, y), (x, y + h), (x + w, y + h), (x + w, y), (x, y))]))
    def color(e, c):
        try: q = e.getDefinition("V3"); k = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3"); k.values = list(c) + [100]; q.graphic.symbol.symbol.symbol.symbolLayers[0].color = k; e.setDefinition(q)
        except Exception as ex: log("color", str(ex)[:100])
    def tx(s, x, y, w, h, z, b=False, c=(35, 35, 35), n=None):
        e = p.createTextElement(lo, rec(x, y, w, h), "POLYGON", s, z, "Arial", "Bold" if b else "Regular"); color(e, c)
        if n: e.name = n
        return e
    mf = lo.createMapFrame(rec(18, 104, 410, 278), m, "Mapa principal"); mi = lo.createMapFrame(rec(438, 104, 70, 278), mc, "Chile")
    esc = 400000; mf.camera.scale = esc; mf.camera.X = 312500; mf.camera.Y = 6291500
    e = arcpy.Describe(os.path.join(G3, "comunas_concesiones")); g = arcpy.PointGeometry(arcpy.Point(-71.4, -36.6), arcpy.SpatialReference(4326)).projectAs(SR); mi.camera.X = g.centroid.X; mi.camera.Y = g.centroid.Y; mi.camera.scale = 16500000
    tx("Los Bronces 2026: del río San Francisco al mar", 18, 397, 560, 16, 34, True, AZ, "Título")
    tx("Calidad del agua, tomas de riego, relaves y concesiones mineras en la cuenca del Maipo. Regiones Metropolitana y de Valparaíso, Chile. Situación al 26 de diciembre de 2026.", 18, 385.5, 560, 8, 14, n="Subtítulo")
    tx("Chile: superficie comunal con concesión", 438, 383, 145, 7, 13, True, AZ)
    for nm, x, y, h in (("ArcGIS 2D", 414, 366, 18),):
        a = p.listStyleItems(nm, "North_Arrow")
        if a: n = lo.createMapSurroundElement(arcpy.Point(x, y), "North_Arrow", mf, a[0]); n.elementHeight = h
    fo = p.createGraphicElement(lo, rec(21, 107, 124, 17), name="Fondo escala")
    try:
        q = fo.getDefinition("V3")
        for z in q.graphic.symbol.symbol.symbolLayers: kc = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3"); kc.values = [255, 255, 255, 88]; z.color = kc
        fo.setDefinition(q)
    except Exception as exx: log("fondo", str(exx)[:100])
    b = p.listStyleItems("ArcGIS 2D", "SCALE_BAR")
    if b:
        s = lo.createMapSurroundElement(arcpy.Point(26, 109), "SCALE_BAR", mf, b[0]); s.elementWidth = 110
        try: q = s.getDefinition("V3"); q.units = {"uwkid": 9036}; q.unitLabel = "km"; q.division = 10; q.divisions = 4; q.subdivisions = 2; q.fittingStrategy = "AdjustFrame"; s.setDefinition(q)
        except Exception as ex: log("escala", str(ex)[:100])
    # cuadrícula UTM cada 20 km
    try:
        d = lo.getDefinition("V3"); mfd = next(q for q in d.elements if q.name == "Mapa principal")
        gs = p.listStyleItems("ArcGIS 2D", "GRID"); log("grids", [q.name for q in gs][:20])
    except Exception as ex: log("grid", str(ex)[:150])
    ex = mf.camera.getExtent(); log("extension", ex.XMin, ex.YMin, ex.XMax, ex.YMax)
    GL = []
    k = esc / 1000.0  # metros por mm
    for v in range(int(math.ceil(ex.XMin / 20000)) * 20000, int(ex.XMax), 20000):
        X = 18 + (v - ex.XMin) / k; tx(f"{v:,}".replace(",", ".") + " E", X - 8.5, 97.5, 30, 5, 10, c=(70, 70, 70)); ln = p.createGraphicElement(lo, arcpy.Polyline(arcpy.Array([arcpy.Point(X, 104), arcpy.Point(X, 382)])), name="Cuadrícula"); GL.append(ln)
    for v in range(int(math.ceil(ex.YMin / 20000)) * 20000, int(ex.YMax), 20000):
        Y = 104 + (v - ex.YMin) / k; t = tx(f"{v:,}".replace(",", ".") + " N", 6, Y - 2, 30, 5, 10, c=(70, 70, 70)); ln = p.createGraphicElement(lo, arcpy.Polyline(arcpy.Array([arcpy.Point(18, Y), arcpy.Point(428, Y)])), name="Cuadrícula"); GL.append(ln)
        try: t.elementRotation = 90; t.elementPositionX = 12; t.elementPositionY = Y - 8.5
        except Exception: pass
    for ln in GL:
        try:
            q = ln.getDefinition("V3"); sl = q.graphic.symbol.symbol.symbolLayers[0]; sl.width = .25; kc = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3"); kc.values = [60, 60, 60, 45]; sl.color = kc; ln.setDefinition(q)
        except Exception as exx: log("linea", str(exx)[:100]); break
    lg = lo.createMapSurroundElement(rec(18, 3, 178, 91), "LEGEND", mf, None, "Leyenda")
    for i in list(lg.items):
        if not (i.name in ("Hidrografía", "Concesiones mineras", "Río desde la mina, según cuánto se midió", "Depósitos de relaves", "Toma de riego del Mapocho (CNR)", "Planta de agua potable", "Descarga o derrame", "Mar: muestras sin resultado publicado", "Manganeso máximo medido")): lg.removeItem(i)
    def letra(l, z):
        try:
            q = l.getDefinition("V3"); q.fittingStrategy = "AdjustColumns"; q.minFontSize = z
            log("huecos", {a: getattr(q, a) for a in dir(q) if "ertical" in a})
            for a in ("verticalItemGap", "verticalPatchGap", "layerNameGap", "headingGap", "classGap"):
                if hasattr(q, a) and isinstance(getattr(q, a), (int, float)): setattr(q, a, getattr(q, a) * .6)
            for it in q.items:
                for at, zz, es in (("labelSymbol", z, "Regular"), ("headingSymbol", z, "Regular"), ("layerNameSymbol", z + 1, "Bold"), ("descriptionSymbol", z, "Regular")):
                    y = getattr(it, at, None)
                    if y is not None: y.symbol.height = zz; y.symbol.fontFamilyName = "Arial"; y.symbol.fontStyleName = es
                it.patchWidth = 18; it.patchHeight = 7
                if it.name == "Depósitos de relaves": it.newColumn = True
            l.setDefinition(q); log("letra", len(q.items), q.fittingStrategy)
        except Exception: log("letra", traceback.format_exc()[-300:])
    try:
        nn = {i.name: i for i in lg.items}; lg.moveItem(nn["Depósitos de relaves"], nn["Hidrografía"], "BEFORE")
    except Exception as exx: log("mover", exx)
    letra(lg, 9.5)
    lc = lo.createMapSurroundElement(rec(514, 312, 70, 68), "LEGEND", mi, None, "Leyenda Chile")
    letra(lc, 10)
    tx("Chile en cifras", 514, 300, 68, 7, 14, True, AZ)
    tx("26,6 % del territorio tiene al menos una concesión minera.\n\n828 depósitos de relaves vigentes en el catastro. 333 están a menos de 2 km de un río, un estero o un lago con nombre.\n\n118 están a menos de 2 km de un sistema de agua potable rural.\n\nUna concesión no es una mina ni una fuente de contaminación. La cercanía indica exposición, no daño.", 514, 200, 68, 98, 12)
    tx("Parámetros", 514, 186, 68, 7, 14, True, AZ)
    tx(f"Escala 1:{esc:,}".replace(",", ".") + f" en A2\nProyección UTM, huso 19 Sur\nDatum {'SIRGAS-Chile' if '5361' in str(SR.factoryCode) else 'WGS 84'}\nCuadrícula cada 20 km\nChile: 1:16.500.000", 514, 152, 68, 32, 12)
    tx("Medido", 204, 87, 104, 7, 14, True, (27, 127, 92))
    tx("• Los Almendros, 20-dic: 95,25 mg/L de manganeso, 476 veces la norma de riego (0,2)\n• San Francisco, 3-dic: 178 mg/L\n• San Enrique, 25-dic: 0,60 mg/L (fuente secundaria)\n• Canales, 21-dic: 3 de 4 sobre la norma", 204, 40, 106, 45, 12)
    tx("Situación", 316, 87, 112, 7, 14, True, ORO)
    tx("• 19 bocatomas cerradas el 19-dic y reabiertas el 25-dic; sigue la restricción a las lechugas\n• Faena clausurada por Sernageomin desde el 23-dic\n• De 17 obras exigidas, 8 listas el 25-dic", 316, 40, 114, 45, 12)
    tx("Sin confirmar", 438, 87, 140, 7, 14, True, (140, 28, 19))
    tx("• Metales en el mar: sin resultados publicados\n• Maipo: la PUCV y la UPLA midieron de 2 a 5,4 veces la norma de riego; el Gobierno dice que cumple y el origen no está determinado", 438, 40, 144, 45, 12)
    e = p.createPictureElement(lo, arcpy.Point(438, 56), os.path.join(B, "logo_geoian.png"), "GeoIAN logo"); e.elementWidth = 26; e.elementHeight = 26 * 776 / 900; e.elementPositionX = 514; e.elementPositionY = 149
    tx("Ian Arias Carrasco", 514, 113, 70, 7, 14, True, AZ, "Autor"); tx("Ingeniero en Geomensura\ny Cartografía\nElaboración propia, 26-12-2026", 514, 96, 70, 16, 12, n="Autor cargo")
    tx("Fuentes: SMA, MP-016-2026 y D-310-2026; DGA; Achipia, minuta 12; SISS; CNR; Gobierno de Santiago; Diario Financiero; Sernageomin, relaves 2026 y concesiones al 21-04-2026; OpenStreetMap (ODbL); mapa base de Esri. La ubicación de las descargas y de algunas muestras es aproximada. Trabajo independiente con datos públicos; no es cartografía oficial del Estado.", 204, 10, 376, 24, 10, n="Fuentes")
    try:
        for el in lo.listElements("MAPFRAME_ELEMENT"):
            pass
    except Exception: pass
    p.save(); lo.openView(); lo.exportToJPEG(os.path.join(B, "19_prueba.jpg"), resolution=130); lo.exportToPNG(os.path.join(B, "Carta_Los_Bronces_Mapocho_Maipo_2026.png"), resolution=220); log("LAYOUT OK")
except Exception: log(traceback.format_exc())
log("FIN"); L.close(); print("19 LISTO")
