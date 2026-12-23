# -*- coding: utf-8 -*-
"""Precisa el rango del modelo y la fecha de corte del San Francisco en la Experience."""
import os, json, time, tempfile, traceback
B = os.environ.get("LOS_BRONCES", os.getcwd()); L = open(os.path.join(B, "12.log"), "w", encoding="utf-8")
def log(*a): L.write(" ".join(str(x) for x in a) + "\n"); L.flush()
try:
    from arcgis.gis import GIS
    g = GIS("pro"); st = json.load(open(os.path.join(B, "agol_ids.json"))); x = g.content.get(st["exb"]); ex = x.get_data()
    W = {v.get("label"): v for v in ex["widgets"].values()}
    for lb, a, b in (("Río abajo y mar", "Las 50 corridas que su calibración acepta dan <strong>entre 89 y 569 t</strong>.", "Las 50 corridas que su calibración acepta van de <strong>40 a 628 t</strong>; el 90 % central, de 89 a 569 t."),
                     ("Mediciones", "<li>San Francisco (SF-VTO), 3-dic: 178 mg/L (890 veces), total.</li>", "<li>San Francisco (SF-VTO), 3-dic: 178 mg/L (890 veces), total. Los datos de ese río llegan al 17-dic: no incluyen la descarga del 19-dic.</li>")):
        t = W[lb]["config"]["text"]
        if b in t: continue
        if t.count(a) != 1: raise ValueError(lb + ": " + str(t.count(a)))
        W[lb]["config"]["text"] = t.replace(a, b)
    now = str(int(time.time() * 1000)); ex["timestamp"] = now; ex["publishTimestamp"] = int(now)
    f = os.path.join(tempfile.mkdtemp(), "config.json"); json.dump(ex, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    x.update(item_properties={"text": json.dumps(ex)}); x.resources.update(file=f, folder_name="config", file_name="config.json"); log("OK", x.access)
except BaseException: log(traceback.format_exc())
log("FIN"); L.close()
