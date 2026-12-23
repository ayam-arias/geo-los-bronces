# -*- coding: utf-8 -*-
"""Rotulos por escala y una sola linea de rio visible al abrir."""
import os, json, time, tempfile, traceback
B = os.environ.get("LOS_BRONCES", os.getcwd()); L = open(os.path.join(B, "11.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
try:
    from arcgis.gis import GIS
    g = GIS("pro"); st = json.load(open(os.path.join(B, "agol_ids.json"))); w = g.content.get(st["wm"]); x = g.content.get(st["exb"]); wm = w.get_data()
    for o in wm["operationalLayers"]:
        if o["id"] == "ruta_tramos": o["visibility"] = False
        if o["id"] == "certeza_por_tramo":
            for u in o["layerDefinition"]["drawingInfo"]["renderer"]["uniqueValueInfos"]: u["symbol"]["width"] = 6
        if o["id"] == "manganeso_medido":
            b = o["layerDefinition"]["drawingInfo"]["labelingInfo"][0]; b["labelExpressionInfo"]["expression"] = "Text($feature.mn_max, '#,##0.##') + ' mg/L'"
            c = json.loads(json.dumps(b)); b["where"] = "mn_max = 95.25"; b["labelPlacement"] = "esriServerPointLabelPlacementBelowRight"; b["symbol"]["font"]["size"] = 11; b["minScale"] = 0
            b["labelExpressionInfo"]["expression"] = "Text($feature.mn_max, '#,##0.##') + ' mg/L (20-dic)'"; c["where"] = "mn_max <> 95.25"; c["minScale"] = 500000; c["labelPlacement"] = "esriServerPointLabelPlacementCenterRight"
            o["layerDefinition"]["drawingInfo"]["labelingInfo"] = [b, c]
    w.update(item_properties={"text": json.dumps(wm)}); ex = x.get_data()
    W = next(v for v in ex["widgets"].values() if v.get("label") == "Resumen"); t = W["config"]["text"]
    for a, b in (("<li><strong>Línea roja a amarilla</strong>: ruta del agua desde la mina hasta Santiago, por tramos.</li>", ""), ("<li><strong>Borde verde, ámbar o gris del río</strong>: cuánto se ha medido en ese tramo.</li>", "<li><strong>Línea verde, ámbar o gris</strong>: el río desde la mina al mar. El color indica cuánto se ha medido en ese tramo.</li>")):
        if a in t: t = t.replace(a, b)
        else: log("NO ESTA", a[:50])
    W["config"]["text"] = t; now = str(int(time.time() * 1000)); ex["timestamp"] = now; ex["publishTimestamp"] = int(now)
    f = os.path.join(tempfile.mkdtemp(), "config.json"); json.dump(ex, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    x.update(item_properties={"text": json.dumps(ex)}); x.resources.update(file=f, folder_name="config", file_name="config.json"); log("OK", x.access, w.access)
except BaseException: log(traceback.format_exc())
log("FIN"); L.close()
