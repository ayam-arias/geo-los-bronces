"""Vuelve a correr el modelo de río de J. Álvarez Ossandón y comprueba sus balances.

Uso:
  git clone https://github.com/jaossandon/geociencias-sig
  g++ -O3 -o geociencias-sig/derrame-mapocho-oceano/cpp/adv_disp_1d geociencias-sig/derrame-mapocho-oceano/cpp/adv_disp_1d.cpp
  python scripts/verifica_modelo.py geociencias-sig/derrame-mapocho-oceano
Requiere numpy y pandas. No modifica los datos originales, salvo la carpeta temporal datos/modelo_entrada.
"""
import sys, types
from pathlib import Path
import numpy as np, pandas as pd

raiz = Path(sys.argv[1]).resolve()
comun = types.ModuleType("comun"); comun.RAIZ = raiz; comun.DATOS = raiz / "datos"; sys.modules["comun"] = comun
sys.path.insert(0, str(raiz / "python"))
import modelo_rio as m

km, _, _ = m.malla(); anclas = m.anclas_horarias(); horas = m.horas()
iLA = int(np.argmin(abs(km - 26.5)))
m.escribir_entrada_cpp([iLA, len(km) - 1])

def corre(p):
    """Devuelve (t que entran al río, t que llegan al mar, Mn en RM-LA el 20-dic a las 10:00)."""
    p = {**m.PARAMETROS, **p}; C = m.simular_cpp(p); d = m.descargas_horarias(p)
    Q = m.caudal_celdas(km, anclas, p["fraccion_sf"], p["fraccion_cabecera"])[:, -1] + d.q_desc.values
    t = lambda x: float(x.sum() * 3600 / 1e6)
    return t(d.q_desc * d.c_desc), t(C[:, 1] * Q), float(C[horas.get_loc(pd.Timestamp("2026-12-20 10:00")), 0]) + 0.639

mejor = pd.read_csv(comun.DATOS / "parametros_calibrados.csv", index_col=0)["mejor"].to_dict()
print("Corrida calibrada:           entran %.0f t, llegan al mar %.0f t" % corre(mejor)[:2])
print("Solo balance de descargas:   entran %.0f t, llegan al mar %.0f t" % corre({**mejor, "factor_carga": 1, "q_fuga": 0})[:2])
mc = pd.read_csv(comun.DATOS / "montecarlo_corridas.csv"); ac = mc[mc.aceptada]; par = [c for c in mc if c not in ("error_log", "aceptada")]
R = np.array([corre(f[par].astype(float).to_dict()) for _, f in ac.iterrows()])
print("Corridas aceptadas (%d):     al mar, percentiles 5-50-95: %s t" % (len(ac), np.percentile(R[:, 1], [5, 50, 95]).round()))
print("Los Almendros 20-dic 10:00:  modelo, percentiles 5-50-95: %s mg/L; laboratorio: 95,25 mg/L" % np.percentile(R[:, 2], [5, 50, 95]).round(1))
o = pd.read_csv(comun.DATOS / "calibracion_observaciones.csv")
print("Observaciones: %d; aguas abajo de Los Almendros (km > 31,4): %d; máximo km: %.1f" % (len(o), (o.km > 31.4).sum(), o.km.max()))
