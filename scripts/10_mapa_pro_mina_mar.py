# -*- coding: utf-8 -*-
"""Mapa y layout A3 en ArcGIS Pro: Los Bronces, de la mina al mar. No modifica el mapa ni el layout anteriores."""
import os, json, traceback, arcpy
B = os.environ.get("LOS_BRONCES", os.getcwd()); P = os.path.join(B, "03_proyecto"); G1 = os.path.join(P, "LosBronces_2026.gdb"); G2 = os.path.join(P, "LosBronces_RioMar_2026.gdb"); NM = "Los Bronces - De la mina al mar 2026"
L = open(os.path.join(B, "10.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
try:
    p = arcpy.mp.ArcGISProject("CURRENT")
    for l in p.listLayouts(NM): p.deleteItem(l)
    for m in p.listMaps(NM): p.deleteItem(m)
    m = p.createMap(NM); m.spatialReference = arcpy.SpatialReference(32719)
    for bl in reversed(p.listMaps("Mapa")[0].listLayers()):
        try: m.addLayer(bl, "BOTTOM") if len(m.listLayers()) == 0 else m.addLayer(bl, "TOP")
        except Exception as e: log("basemap", e)
    SHP = {"diamond": "[[0,-1],[1,0],[0,1],[-1,0],[0,-1]]", "square": "[[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]]", "triangle": "[[-1,-0.8],[1,-0.8],[0,1],[-1,-0.8]]"}
    import math
    circ = [[math.cos(i * math.pi / 18), math.sin(i * math.pi / 18)] for i in range(37)]
    col = lambda c, a=255: {"type": "CIMRGBColor", "values": list(c) + [a / 255 * 100]}
    def simb(c, colr, w=None, size=None, st="circle"):
        if c["g"] == "pt":
            ring = json.loads(SHP[st]) if st in SHP else circ
            oc = [40, 40, 40] if colr == [255, 255, 255] else [255, 255, 255]
            return {"type": "CIMPointSymbol", "symbolLayers": [{"type": "CIMVectorMarker", "enable": True, "size": size, "frame": {"xmin": -1, "ymin": -1, "xmax": 1, "ymax": 1}, "markerGraphics": [{"type": "CIMMarkerGraphic", "geometry": {"rings": [ring]}, "symbol": {"type": "CIMPolygonSymbol", "symbolLayers": [{"type": "CIMSolidStroke", "enable": True, "width": 1, "color": col(oc)}, {"type": "CIMSolidFill", "enable": True, "color": col(colr)}]}}], "respectFrame": True}], "haloSize": 1, "scaleX": 1, "angleAlignment": "Display"}
        if c["g"] == "ln": return {"type": "CIMLineSymbol", "symbolLayers": [{"type": "CIMSolidStroke", "enable": True, "capStyle": "Butt", "joinStyle": "Round", "width": w, "color": col(colr)}]}
        oc = colr if c.get("oc") == "fill" else c.get("oc", colr)
        return {"type": "CIMPolygonSymbol", "symbolLayers": [{"type": "CIMSolidStroke", "enable": True, "width": w, "color": col(oc)}, {"type": "CIMSolidFill", "enable": True, "color": col(colr, c.get("a", 0))}]}

    CAP = [
     (G1, "certeza_por_tramo", None), 
     (G1, "hidrografia", dict(t="Hidrografía", g="ln", s=["solid", [70, 140, 205], 1.0])),
     (G2, "certeza_por_tramo", dict(t="Certeza de los datos, por tramo", g="ln", w=7, uv=["nivel", [["Medido con frecuencia", [27, 127, 92]], ["Pocas mediciones", [232, 163, 23]], ["Sin mediciones en el modelo", [120, 126, 135]]]])),
     (G1, "espejo_tranque", None),
     (G2, "deriva_modelada_mar", dict(t="MODELO: centro de la mancha en el mar", g="pt", s=["circle", [205, 175, 230], 6])),
     (G1, "plantas_agua_potable", dict(t="Plantas de agua potable", g="pt", s=["square", [0, 92, 175], 9])),
     (G1, "eventos_descarga", dict(t="Descargas y derrames", g="pt", s=["diamond", [200, 20, 30], 13])),
     (G2, "muestreos_pendientes", dict(t="Mar: muestras con resultado pendiente", g="pt", s=["diamond", [255, 213, 74], 17])),
     (G2, "manganeso_medido", dict(t="Manganeso máximo medido (mg/L)", g="pt", cb=["mn_max", [[20, "Menos de 20", [190, 120, 205], 11], [100, "20 a 100", [135, 30, 150], 16], [500, "Más de 100", [70, 0, 95], 20]]]))]
    CAP = [c for c in CAP if c[2]]
    tmp = os.path.join(P, "simbologia"); os.makedirs(tmp, exist_ok=True)
    for g_, k, c in CAP:
        ly = m.addDataFromPath(os.path.join(g_, k)); ly.name = c["t"]
        if "s" in c: R = {"type": "CIMSimpleRenderer", "patch": "Default", "symbol": {"type": "CIMSymbolReference", "symbol": simb(c, c["s"][1], c["s"][2], c["s"][2], c["s"][0])}}
        elif "uv" in c: R = {"type": "CIMUniqueValueRenderer", "fields": [c["uv"][0]], "useDefaultSymbol": False, "groups": [{"type": "CIMUniqueValueGroup", "heading": "", "classes": [{"type": "CIMUniqueValueClass", "label": v, "patch": "Default", "visible": True, "values": [{"type": "CIMUniqueValue", "fieldValues": [v]}], "symbol": {"type": "CIMSymbolReference", "symbol": simb(c, cc, c["w"])}} for v, cc in c["uv"][1]]}]}
        else: R = {"type": "CIMClassBreaksRenderer", "classBreakType": "GraduatedColor", "classificationMethod": "Manual", "field": c["cb"][0], "minimumBreak": 0, "showInAscendingOrder": True, "breaks": [{"type": "CIMClassBreak", "label": b[1], "patch": "Default", "upperBound": b[0], "symbol": {"type": "CIMSymbolReference", "symbol": simb(c, b[2], None, b[3], "circle")}} for b in c["cb"][1]]}
        fx = os.path.join(tmp, "mar_" + k + ".lyrx")
        if os.path.exists(fx): os.remove(fx)
        ly.saveACopy(fx); jd = json.load(open(fx, encoding="utf-8")); jd["layerDefinitions"][0]["renderer"] = R; json.dump(jd, open(fx, "w", encoding="utf-8"), ensure_ascii=False)
        m.removeLayer(ly); m.addLayer(arcpy.mp.LayerFile(fx), "TOP"); ly = m.listLayers(c["t"])[0]; ly.visible = True
        if k == "manganeso_medido":
            ly.showLabels = True; lc = ly.listLabelClasses()[0]; lc.expression = "Replace(Text($feature.mn_max, '#,##0.##'), '.', ',') + ' mg/L'"
        log("capa", k, "ok")
    lo = p.createLayout(420, 297, "MILLIMETER", NM)
    def rec(x0, y0, x1, y1): return arcpy.Polygon(arcpy.Array([arcpy.Point(*q) for q in ((x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0))]))
    mf = lo.createMapFrame(rec(10, 108, 410, 268), m, "Mapa"); sr = arcpy.SpatialReference(32719)
    mf.camera.setExtent(arcpy.Extent(245000, 6250000, 385000, 6334000, spatial_reference=sr)); mf.camera.scale = 480000; mf.camera.X = 309000; mf.camera.Y = 6293500
    def tx(s, x, y, w, h, sz, b=False, colr=(30, 30, 30), n=None):
        e = p.createTextElement(lo, rec(x, y, x + w, y + h), "POLYGON", s, sz, "Arial", "Bold" if b else "Regular")
        if n: e.name = n
        try: q = e.getDefinition("V3"); k_ = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3"); k_.values = list(colr) + [100]; q.graphic.symbol.symbol.symbol.symbolLayers[0].color = k_; e.setDefinition(q)
        except Exception as ex: log("color texto", ex)
        return e
    AZ = (22, 50, 79)
    tx("Los Bronces 2026: de la mina al mar, lo medido y lo modelado", 10, 279, 400, 12, 22, True, AZ)
    tx("Manganeso en los ríos San Francisco, Mapocho y Maipo, desde el 25 de noviembre de 2026. Datos al 23-12-2026.", 10, 271, 400, 7, 11)
    a = p.listStyleItems("ArcGIS 2D", "North_Arrow")
    if a: n = lo.createMapSurroundElement(arcpy.Point(400, 250), "North_Arrow", mf, a[0]); n.elementHeight = 14
    b = p.listStyleItems("ArcGIS 2D", "SCALE_BAR")
    if b:
        e = lo.createMapSurroundElement(arcpy.Point(185, 112), "SCALE_BAR", mf, b[0]); e.elementWidth = 80
        try: q = e.getDefinition("V3"); q.units = {"uwkid": 9036}; q.unitLabel = "km"; q.division = 20; q.divisions = 2; q.subdivisions = 2; q.fittingStrategy = "AdjustFrame"; e.setDefinition(q)
        except Exception as ex: log("escala", ex)
    lg = lo.createMapSurroundElement(rec(10, 22, 92, 104), "LEGEND", mf, None, "Leyenda"); OK = {c["t"] for _, _, c in CAP}
    for i in list(lg.items):
        if i.name not in OK or i.name == "Hidrografía": lg.removeItem(i)
    try: lg.fittingStrategy = "AdjustFontSize"
    except Exception as ex: log("leyenda", ex)
    e = p.createPictureElement(lo, arcpy.Point(97, 104), os.path.join(B, "manganeso_medido_vs_modelo.png"), "Gráfico"); e.elementWidth = 134; e.elementHeight = 134 * 1439 / 2510; e.elementPositionX = 97; e.elementPositionY = 104
    tx("Medido", 237, 97, 84, 7, 12, True, (27, 127, 92))
    tx("• Los Almendros, 20-dic: 95,25 mg/L, 476 veces la norma de riego (0,2)\n• San Francisco, 3-dic: 178 mg/L, 890 veces (datos hasta el 17-dic, antes de la descarga del 19)\n• Quinta Normal, 4-dic: 14,45 mg/L, 72 veces\n• Antes de la emergencia, Los Almendros tenía una mediana de 0,64 mg/L", 237, 65, 84, 31, 9)
    tx("Modelado, con mucha incertidumbre", 237, 57, 84, 7, 12, True, (90, 40, 130))
    tx("• Manganeso al mar: 89 a 569 t en el 90 % central de las corridas aceptadas (extremos: 40 y 628 t); su autor informa 329 t\n• El 20-dic el modelo calcula unos 24 mg/L donde se midieron 95,25", 237, 33, 84, 23, 9)
    tx("Sin confirmar al 23-dic", 327, 97, 84, 7, 12, True, (140, 28, 19))
    tx("• Metales en el mar: hay muestras de la Armada, sin resultados publicados\n• Fin de la descarga: la empresa dice 20-dic, 23:51; la SMA constató flujo el 21-dic\n• Tranque Pérez Caldera: podría desbordar desde el 31-dic si sigue recibiendo líquidos; el Gobierno no informa falla inminente", 327, 59, 84, 37, 9)
    e = p.createPictureElement(lo, arcpy.Point(327, 54), os.path.join(B, "logo_geoian.png"), "GeoIAN logo"); e.elementWidth = 34; e.elementHeight = 34 * 776 / 900; e.elementPositionX = 327; e.elementPositionY = 54
    tx("Ian Arias Carrasco", 364, 43, 47, 6, 11, True, n="GeoIAN autor"); tx("Ingeniero en Geomensura y Cartografía", 364, 33, 47, 9, 9, n="GeoIAN titulo"); tx("Elaboración propia, 23-12-2026", 364, 26, 47, 5, 8, n="GeoIAN fecha")
    tx("Fuentes: SMA, MP-016-2026 y D-310-2026; DGA; Gobierno de Santiago; Diario Financiero; Ex-Ante; Emol; OpenStreetMap (ODbL). Modelo de río y mar: J. Álvarez Ossandón (2026), GitHub. WGS 84 / UTM 19S. Trabajo independiente con datos públicos; no es un documento oficial.", 10, 7, 400, 10, 8)
    F = os.path.join(B, "Mapa_Los_Bronces_mina_al_mar_2026.png"); lo.exportToPNG(F, resolution=200); p.save(); lo.openView(); log("LAYOUT OK")
except Exception: log(traceback.format_exc())
log("FIN"); L.close(); print("10 LISTO")
