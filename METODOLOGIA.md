# Metodología y fuentes de los mapas

Cómo se hicieron el visor, la ArcGIS Experience, el caso en Chile 3D y el mapa A3 de Los Bronces. Versión visual: https://ayam-arias.github.io/geo-los-bronces/emergencia.html

Situación al 23-12-2026. Autor: Ian Arias Carrasco, Ingeniero en Geomensura y Cartografía (GeoIAN).

## Pasos
1. **Reunir los datos.** Se descargaron capas oficiales de DGA, Sernageomin, SBAP, SISS y BCN, más OpenStreetMap y el relieve Copernicus GLO-30. *Herramientas: Python, servicios REST, Overpass.*
2. **Trazar la ruta del agua.** Se unieron los cauces de OpenStreetMap y se completó la quebrada de la mina con el modelo de relieve, siguiendo el flujo D8. Sobre esa línea se midieron distancias y cotas en UTM 19S. *Herramientas: Python, ArcGIS Pro.*
3. **Medir el agua del tranque.** Radar Sentinel-1: polarización VV, mediana de 5 × 5 y umbral de Otsu (-13,1 dB, con ±1 dB de margen). Óptico Sentinel-2: NDWI mayor que 0,15, con margen de 0,10 a 0,20. *Herramientas: GDAL, Python.*
4. **Ubicar las muestras.** Se leyeron las planillas que la empresa entregó a la SMA y se usaron las coordenadas oficiales de cada punto. Los valores se comparan con la norma de riego NCh 1333 (0,2 mg/L de manganeso). *Herramientas: Python.*
5. **Poner a prueba el modelo.** Se corrió de nuevo el modelo de río de Jorge Álvarez Ossandón con las 50 combinaciones que su calibración acepta, y se comparó con una muestra posterior. *Herramientas: C++, Python.*
6. **Clasificar la certeza.** Cada tramo del río lleva una etiqueta según cuántas mediciones de laboratorio tiene. Lo modelado y lo no confirmado se muestra aparte. *Herramientas: Criterio propio.*
7. **Publicar y revisar.** Las capas se publicaron en ArcGIS Online y en este repositorio. Se comprobaron rótulos, cifras y acceso público. *Herramientas: ArcGIS Online, Leaflet, MapLibre.*

## Parámetros
| Parámetro | Valor |
|---|---|
| Sistema de coordenadas | WGS 84 / UTM 19S (EPSG:32719) para medir; EPSG:4326 para publicar |
| Relieve | Copernicus GLO-30, 30 m |
| Radar | Sentinel-1 RTC, VV, órbitas relativas 83 y 18 |
| Óptico | Sentinel-2 L2A, NDWI = (B3 - B8) / (B3 + B8) |
| Norma de comparación | NCh 1333, riego: 0,2 mg/L de manganeso |
| Modelo de río | 50 de 1.000 corridas aceptadas; se informan percentiles 5, 50 y 95, y los extremos |

## Niveles de certeza
| Nivel | Criterio | Tramo |
|---|---|---|
| Medido con frecuencia | Muestras de laboratorio casi diarias | Mina a Los Almendros |
| Pocas mediciones | Cuatro muestras en la revisión | Los Almendros a Quinta Normal |
| Sin mediciones en el modelo | Ninguna observación en la calibración | Quinta Normal al mar |

## Fuente de cada capa
| Capa | Fuente | Contenido | Tipo |
|---|---|---|---|
| Manganeso medido | SMA, expediente MP-016-2026; Gobierno de Santiago; Diario Financiero para el 18 al 20-dic | Máximo y último valor por punto | Medido |
| Certeza por tramo de río | OpenStreetMap; conteo propio sobre 218 observaciones del modelo | Cinco tramos, de la mina al mar | Clasificación propia |
| Mancha modelada en el mar | J. Álvarez Ossandón (2026) | Centro diario de la mancha y rango | Modelado |
| Muestreos pendientes | Diario Financiero, Portal Agro Chile, Colegio de Biólogos Marinos | Mar y río Maipo, sin resultados | Sin confirmar |
| Ruta del agua por tramos | OpenStreetMap; Copernicus GLO-30 | Ocho tramos con distancia, cota y pendiente | Cálculo propio |
| Descargas y derrames | SMA, Rol D-310-2026; acta de Sernageomin y CIPER, vía prensa | Seis eventos; cuatro ubicaciones son estimadas o aproximadas | Documentado |
| Otras muestras de agua | SMA, BioBioChile, Municipalidad de Lo Barnechea | Siete muestras de distintos laboratorios | Medido |
| Agua del tranque Pérez Caldera | Copernicus Sentinel-1 y Sentinel-2 | Trece contornos, 28-oct a 21-dic | Medición propia |
| Plantas de agua potable | Aguas Andinas y SISS, vía prensa; ubicación de OpenStreetMap | Cuatro plantas y su situación | Documentado |
| Instalaciones de la faena | Sernageomin, Atlas Minero (2025) | Nombre, tipo y estado | Oficial |
| Depósitos de relaves | Sernageomin, Catastro 2026 | Veinte depósitos en el área | Oficial |
| Estaciones DGA | DGA, Red Hidrométrica Nacional | Caudal y calidad del agua | Oficial |
| Glaciares | DGA, Inventario Público de Glaciares 2022 | 125 en el área | Oficial |
| Áreas protegidas | SBAP, Sistema Nacional de Áreas Protegidas | Incluye el Santuario Yerba Loca | Oficial |
| Territorio de agua potable | SISS, Territorios Operacionales 2026 | Aguas Cordillera y Manquehue | Oficial |
| Comunas y población | BCN; INE, Censo 2024 | Quince comunas en la ruta | Oficial |
| Hidrografía y canales | OpenStreetMap | Los canales no son la nómina oficial de bocatomas | Colaborativo |
| Cuencas, franjas e hitos | Copernicus GLO-30 | Cuencas D8, franjas de 100 y 500 m, hitos cada 5 km | Cálculo propio |

## Límites
- El satélite no mide pH ni metales disueltos. Eso solo lo hace un laboratorio.
- Con píxeles de 10 m no se detectó un cambio de color del río atribuible al derrame.
- La superficie de agua del tranque no es volumen, y su aumento también puede deberse al deshielo.
- Los análisis de la SMA los entrega la propia empresa, con un laboratorio acreditado.
- Las muestras son de laboratorios y puntos distintos; unas informan metal total y otras disuelto.
- El origen de la descarga está estimado donde la quebrada cruza la cota 2.800 m: no hay coordenada oficial publicada.
- No se volvió a correr la parte oceánica del modelo. En el mar no hay mediciones publicadas para comprobarla.
- Los datos no se actualizan solos: son una revisión al 23-12-2026.

## Referencias
- Álvarez Ossandón, J. (2026). *Derrame de Los Bronces: del río al mar* [Código y datos]. GitHub. https://github.com/jaossandon/geociencias-sig/tree/main/derrame-mapocho-oceano
- BioBioChile. (2026, 22 de diciembre). *Anglo American desmiente a la SMA*. https://www.biobiochile.cl/noticias/nacional/region-metropolitana/2026/12/22/anglo-american-desmiente-a-la-sma-e-insiste-con-que-los-derrames-al-mapocho-terminaron-el-domingo.shtml
- Copernicus. (2021). *Copernicus DEM GLO-30*. Agencia Espacial Europea. https://registry.opendata.aws/copernicus-dem/
- Copernicus. (2026). *Sentinel-1 RTC*, consultado en Microsoft Planetary Computer. https://planetarycomputer.microsoft.com
- Copernicus. (2026). *Sentinel-2 L2A*, consultado en Earth Search. https://earth-search.aws.element84.com/v1
- Diario Estrategia. (2026, 23 de diciembre). *Contingencia Los Bronces: conoce las medidas adoptadas y el estado de la situación*. https://www.diarioestrategia.cl/texto-diario/mostrar/6144076/contingencia-bronces-conoce-medidas-adoptadas-estado-situacion
- Diario Financiero. (2026). *Los Bronces: cronología de las fallas, riesgos y posibles sanciones*. https://www.df.cl/empresas/mineria/los-bronces-cronologia-de-las-fallas-riesgos-y-posibles-sanciones
- Dirección General de Aguas. (2022). *Inventario Público de Glaciares* y *Red Hidrométrica Nacional*. https://dga.mop.gob.cl/mapoteca-digital/
- Emol. (2026, 23 de diciembre). *Eventual desborde del tranque Pérez Caldera*. https://www.emol.com/noticias/Nacional/2026/12/23/1220792/derrames-tranque-perez-caldera-mapocho.html
- Ex-Ante. (2026). *Los Bronces: minuta del Gobierno alerta "riesgo crítico" de desborde*. https://www.ex-ante.cl/nacional/los-bronces-minuta-riesgo-critico-desborde/
- OpenStreetMap contributors. (2026). *OpenStreetMap* (ODbL). https://www.openstreetmap.org/copyright
- Portal Agro Chile. (2026, 22 de diciembre). *Mundaca y la PUCV toman muestras del río Maipo*. https://www.portalagrochile.cl/2026/12/22/mundaca-pucv-muestras-rio-maipo/
- Puranoticia. (2026, 23 de diciembre). *Gobierno actualiza medidas y anuncia acciones legales*. https://puranoticia.pnt.cl/nacional/gobierno-actualiza-medidas-y-anuncia-acciones-legales-contra-anglo-american
- Superintendencia del Medio Ambiente. (2026). *Expediente MP-016-2026*. https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536
- Superintendencia del Medio Ambiente. (2026, 17 de diciembre). *Formulación de cargos, Rol D-310-2026*. https://snifa.sma.gob.cl/General/Descargar/2060100101657
