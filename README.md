# Los Bronces 2026: de la mina al mar

![GeoIAN](https://img.shields.io/badge/GeoIAN-An%C3%A1lisis%20Geoespacial-21A9D8) ![Datos](https://img.shields.io/badge/datos%20al-29--12--2026-E8772A)

Mapa del manganeso en los ríos San Francisco, Mapocho y Maipo tras las descargas de la mina Los Bronces. Separa tres cosas que suelen mezclarse: **lo medido, lo modelado y lo que falta confirmar**.

**Visor:** https://ayam-arias.github.io/geo-los-bronces/ · **ArcGIS Experience:** https://experience.arcgis.com/experience/5776ccd09f9143e8924338ddcd4cdea9

**La historia en mapas, paso a paso:** https://ayam-arias.github.io/geo-los-bronces/historia.html

**Chile: 104.396 concesiones y 828 relaves junto al agua:** https://ayam-arias.github.io/geo-los-bronces/chile.html

**Relaves, glaciares, nieve y El Niño:** https://ayam-arias.github.io/geo-los-bronces/entorno.html

**Cómo se aborda la emergencia:** https://ayam-arias.github.io/geo-los-bronces/emergencia.html · **Método y fuente de cada capa:** [METODOLOGIA.md](METODOLOGIA.md)

[![Carta A2 de Los Bronces al mar](docs/carta_los_bronces_vista.jpg)](docs/carta_los_bronces_A2.jpg)

Carta A2 a escala 1:400.000, UTM 19 Sur, SIRGAS-Chile, hecha en ArcGIS Pro. [Abrir en tamaño completo](docs/carta_los_bronces_A2.jpg). Es un trabajo independiente; no es cartografía oficial del Estado.

![Mapa de la mina al mar](docs/mapa_mina_al_mar.jpg)

## Resultados
| Pregunta | Respuesta | Tipo |
|---|---|---|
| ¿Cuál es el valor más alto publicado en el Mapocho? | 95,25 mg/L de manganeso total en Los Almendros, 20-dic: 476 veces la norma de riego (0,2 mg/L) | Medido |
| ¿Y en el San Francisco? | 214 mg/L en la confluencia La Disputada, 19-dic: 1.070 veces la norma (DGA, informe 429/26) | Medido |
| ¿Cómo estaba el río antes? | Mediana de 0,64 mg/L en Los Almendros (octubre y noviembre) | Medido |
| ¿Cuánto manganeso llegaría al mar? | 89 a 569 t (percentiles 5 a 95); extremos: 40 y 628 t | Modelado |
| ¿Hay metales de la faena en el mar? | 0,049 mg/L de manganeso disuelto en agua de mar, informado el 24-dic (Armada y Seremi de Salud) | Medido |
| ¿Cuánta nieve se derritió en la cuenca del San Francisco? | De 62,6 a 39,4 km² con nieve entre el 8 y el 28-nov | Medición propia |
| ¿Qué tan fuerte es El Niño? | +2,73 °C en septiembre-noviembre, el trimestre más alto de la serie de NOAA desde 1950 | Oficial |
| ¿Cuántos relaves tiene la región? | 27: 7 activos, 11 inactivos y 9 abandonados | Oficial |
| ¿Cuántos glaciares hay a menos de 2 km de Los Bronces y Andina? | 73 (13,2 km²), 71 de ellos rocosos | Cálculo propio |

## Escala nacional
| Pregunta | Respuesta |
|---|---|
| ¿Cuánto territorio tiene al menos una concesión minera? | 26,6 % (constituidas y en trámite, sin contar dos veces las superpuestas) |
| ¿Cuántas concesiones? | 104.396: 64.576 de explotación y 18.647 de exploración constituidas, y 21.173 en trámite |
| ¿Cuántos relaves están a menos de 2 km de un río, estero o lago con nombre? | 333 de 828 |
| ¿Y de un sistema de agua potable rural? | 118 |
| ¿Cuántos lagos y lagunas tocan una concesión? | 465 de 2.067 |

Una concesión es un derecho sobre el subsuelo: no es una mina ni una fuente de contaminación. La cercanía indica exposición, no daño ni pronóstico.

## Revisión del modelo de río y mar
Se corrió de nuevo el modelo de río de [Jorge Álvarez Ossandón](https://github.com/jaossandon/geociencias-sig/tree/main/derrame-mapocho-oceano), un trabajo reproducible con datos y código abiertos.

| Punto revisado | Resultado |
|---|---|
| Masa que entra al río | El balance de entrada suma 380 t; la corrida calibrada ingresa 668 t |
| Masa que llega al mar | 327 t con la corrida calibrada (el autor informa 329 t); 186 t solo con el balance |
| Rango de las 50 corridas aceptadas | 40 a 628 t; percentiles 5 a 95: 89 a 569 t; mediana 418 t |
| Observaciones aguas abajo de Los Almendros | 4 de 218, ninguna pasa de Quinta Normal |
| Contraste con un dato posterior | 20-dic, 10:00: el modelo da 23,5 mg/L (17 a 31); el laboratorio midió 95,25 |
| "Aporte no informado" de 60 L/s | Es un parámetro de ajuste. El autor aclara que puede ser metal del lecho |

No se volvió a correr la parte oceánica: necesita descargar corrientes y viento. La capa de deriva resume la salida que publicó el autor.

Para repetir la revisión: `python scripts/verifica_modelo.py <carpeta del modelo>` (instrucciones en el archivo).

## Datos
| Archivo | Contenido |
|---|---|
| `data/manganeso_sma.csv` | 140 registros de manganeso total en cuatro puntos desde el 24-nov: Los Almendros hasta el 20-dic y los tres del San Francisco hasta el 17-dic |
| `data/manganeso_medido.geojson` | Máximo y último valor por punto |
| `data/certeza_por_tramo.geojson` | Río en cinco tramos, según cuánto se ha medido |
| `data/modelo_los_almendros.json` | Serie modelada, percentiles 5, 50 y 95 |
| `data/deriva_modelada_mar.geojson` | Centro diario de la mancha según el modelo |
| `data/muestreos_pendientes.geojson` | Muestras del mar y del Maipo sin resultado publicado |
| `data/eventos_descarga.geojson`, `plantas_agua_potable.geojson`, `espejo_tranque.geojson` | Contexto del caso |
| `data/relaves_rm.geojson` | Los 27 relaves de la Región Metropolitana y dos de Codelco Andina (Sernageomin, 2026) |
| `data/glaciares.geojson` | 436 glaciares con su distancia a la minería (DGA, 2022) |
| `data/nieve.json`, `data/nieve_noviembre.png` | Nieve del 8 y del 28-nov, Sentinel-2 |
| `data/muestras_oficiales.csv` | 85 muestras de DGA, Achipia, SISS y Gobierno de Santiago, con enlace a cada informe |
| `data/bocatomas_mapocho.geojson` | 23 tomas de riego del Mapocho (CNR). La orden de cierre habló de 19 |
| `data/concesiones.pmtiles` | Concesiones vigentes y en trámite, sin nombres ni RUT de titulares (Sernageomin, 21-04-2026) |
| `data/comunas_concesiones.geojson`, `resumen_regional.csv` | Superficie con concesión y relaves, por comuna y región |
| `data/relaves_chile.geojson` | 828 relaves con distancia al río, lago y agua potable rural más cercanos |
| `data/sma_mineria.geojson` | 185 expedientes de la SMA en minería y áridos, iniciados hasta abril de 2025 |
| `data/lagos_con_concesion.geojson`, `humedales_urbanos.geojson`, `casos_chile.geojson` | Cuerpos de agua y once casos documentados |
| `data/clima.json` | Lluvia y nieve diarias (Open-Meteo) e índice de El Niño (NOAA) |

## Limitaciones
- La serie de la SMA del San Francisco llega al 17-dic; para el 19-dic se usan los informes de la DGA.
- El 19-dic en Los Almendros la DGA midió 32,4 mg/L (14:50) y la SMA, vía prensa, 94,1: son muestras distintas y no se promedian.
- Los análisis de la SMA los entrega la empresa, con un laboratorio acreditado.
- Los valores del 18 al 20-dic se tomaron de Diario Financiero, que cita el expediente de la SMA. La hora solo se conoce para el 20-dic.
- El Arrayán y Quinta Normal tienen ubicación aproximada.
- La cercanía de un glaciar o relave indica exposición, no daño comprobado.
- La lluvia y la nieve diarias son de modelos, no de pluviómetros.
- Solo el pronóstico y la imagen de NASA se actualizan solos. El resto es una revisión al 29-12-2026.

- El servicio abierto de concesiones llega al 21-04-2026. No incluye los pedimentos posteriores.
- Las distancias son en línea recta y no siguen la pendiente. La red de ríos de la DGA es de 2012.

## Stack
Leaflet, MapLibre, PMTiles, Chart.js, Python, ArcGIS Pro (arcpy) y ArcGIS Online. `scripts/14` y `16` descargan las capas nacionales, `18` las publica y `19` arma la carta A2. `scripts/09` a `12` publican las capas y arman el mapa; usan la variable de entorno `LOS_BRONCES` como carpeta de trabajo y archivos de la etapa anterior que no están en este repositorio.

## Fuentes
- Achipia. (2026). *Minuta técnica de evaluación de riesgo N° 12*. https://www.achipia.gob.cl/wp-content/uploads/2026/12/Minuta-Tecnica-de-Evaluacion-de-Riesgo-N%C2%B012-1.pdf
- Dirección General de Aguas. (2026). *Informe de ensayo 405/26*. https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/informes/Informe%20de%20ensayo%20405-26.pdf
- Lam, E. J., Montofré, I. L., Álvarez, F. A., Gaete, N. F., Poblete, D. A., y Rojas, R. J. (2020). Methodology to prioritize Chilean tailings selection, according to their potential risks. *International Journal of Environmental Research and Public Health, 17*(11), 3948. https://doi.org/10.3390/ijerph17113948
- Servicio Nacional de Geología y Minería. (2026). *Catastro de depósitos de relaves*. https://www.sernageomin.cl/catastro-relaves.html
- Servicio Nacional de Geología y Minería. (2026). *Concesiones mineras* [Servicio de mapas]. Geoportal de Chile. https://geoportal.cl/geoportal/catalog/44158/concesiones-mineras
- Superintendencia del Medio Ambiente. (2026). *IDE SMA* [Servicios de mapas: DGA, DOH, CNR y MMA]. https://ideserver.sma.gob.cl/arcgis/rest/services/IDE
- Tobar, F. (2026). *Mapocho Emergencia*. https://mapocho-emergencia.cl/ (recopilación de muestras oficiales; se contrastaron el informe 405/26 y la minuta 12)
- Álvarez Ossandón, J. (2026). *Derrame de Los Bronces: del río al mar* [Código y datos]. GitHub. https://github.com/jaossandon/geociencias-sig
- Diario Financiero. (2026). *Los Bronces: cronología de las fallas, riesgos y posibles sanciones*. https://www.df.cl/empresas/mineria/los-bronces-cronologia-de-las-fallas-riesgos-y-posibles-sanciones
- Emol. (2026, 23 de diciembre). *Eventual desborde del tranque Pérez Caldera*. https://www.emol.com/noticias/Nacional/2026/12/23/1220792/derrames-tranque-perez-caldera-mapocho.html
- Ex-Ante. (2026). *Los Bronces: minuta del Gobierno alerta "riesgo crítico" de desborde*. https://www.ex-ante.cl/nacional/los-bronces-minuta-riesgo-critico-desborde/
- OpenStreetMap contributors. (2026). *OpenStreetMap*. https://www.openstreetmap.org/copyright
- Superintendencia del Medio Ambiente. (2026). *Expediente MP-016-2026*. https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536

## Licencia y autoría
Código: MIT. Los datos conservan las condiciones de su fuente; el trazado de los ríos deriva de OpenStreetMap (ODbL).

GeoIAN · **Ian Arias Carrasco**, Ingeniero en Geomensura y Cartografía · [GitHub](https://github.com/ayam-arias) · [LinkedIn](https://www.linkedin.com/in/ian-arias/) · [Portafolio](https://ayam-arias.github.io)

Otros visores: [Chile 3D](https://ayam-arias.github.io/chile-3d/) · [SQM 3D](https://ayam-arias.github.io/geo-sqm/) · [Geo Cencosud](https://ayam-arias.github.io/geo-cencosud/)

Trabajo independiente con datos públicos; no es un documento oficial.

## Uso de IA

Parte del código y de los textos se desarrolló con asistencia de Claude (Anthropic). El autor es responsable del contenido.

## Cómo citar

Arias-Carrasco, I. (2026). *Los Bronces 2026: de la mina al mar* [Software]. GitHub. https://github.com/ayam-arias/geo-los-bronces

GitHub también entrega la cita en APA y BibTeX con el botón "Cite this repository".
