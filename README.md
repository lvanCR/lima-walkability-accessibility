# lima-walkability-accessibility

**Accesibilidad peatonal a equipamiento urbano en Lima (Miraflores y San Juan de Miraflores) mediante áreas de servicio (isócronas).**

Proyecto parcial-final del curso *Complex Networks* (Ciencias de la Computación, 2026-2). Tema 4: accesibilidad a equipamiento urbano (salud, educación y mercados) sobre el grafo peatonal de OpenStreetMap.

## Estado

| Hito | Contenido | Estado |
|---|---|---|
| Hito 1 (parcial) | Datos, limpieza, exploración espacial, métricas, mapas y pipeline | Análisis y figuras completos. Pendiente por el equipo: informe, exposición y video |
| Hito 2 (final) | Isócronas de 5, 10 y 15 min, cobertura, zonas desatendidas, comparación entre distritos, validación y sensibilidad | Análisis, figuras y material para el artículo completos (`04`, `05`, `docs/hito2`). Pendiente: artículo en LaTeX, exposición y video |

## Estructura

```
notebooks/   análisis, en orden de ejecución
  01_descarga_y_limpieza      descarga del grafo (Colab), carga, inventario, limpieza y efecto de simplify
  01b_efecto_simplify_colab   descarga sin simplificar para medir el efecto de simplify (Colab)
  02a_poi_descarga_colab      descarga de POI y capas de contexto (Colab)
  02b_poi_integracion         deduplicación de POI y asignación al nodo más cercano
  02c_construccion_red        definición del grafo, ponderación por tiempo e isócrona de prueba
  03_metricas_y_eda           análisis exploratorio espacial y métricas globales y locales
  03b_mapas_hito1             figuras finales del Hito 1
  04_isocronas_y_cobertura    población (WorldPop), isócronas 5/10/15 min, cobertura, zonas desatendidas, efecto de borde
  05_comparacion_y_validacion comparación entre distritos y por densidad, red vs. círculos, sensibilidad, centralidad, máxima cobertura
  06_datos_explorador         exporta los datos del explorador web (web/explorador)
src/         config.py (parámetros), red.py (grafo ponderado), mapas.py (escala, norte, guardado),
             accesibilidad.py (isócronas, áreas de servicio, población, máxima cobertura), poi.py (deduplicación)
data/        raw/ (descargas), interim/ (grafo limpio), processed/ (tablas)
figures/     maps/, plots/ y CATALOGO.md (pie de cada figura)
docs/        hito1/ (plan por pasos y pipeline), hito2/ (efecto de borde, resultados para el artículo, checklist)
reports/     informe del Hito 1 y artículo del Hito 2 (a cargo del equipo)
web/         explorador/: mapa interactivo (index.html + datos.json + calles.json) para la exposición
video/       videos de exposición (no se versionan)
```

## Cómo reproducir

1. Crear el entorno: `python -m venv .venv`, activarlo y `pip install -r requirements.txt` (Python 3.12).
2. **Con acceso a Overpass (se hizo en Google Colab):** celdas de descarga de `01`, y notebooks `01b` y `02a`. Dejan los archivos en `data/raw/`.
3. **Sin red, en local y en este orden:** carga y limpieza de `01` → `02b` → `02c` → `03` → `03b` → `04` → `05` → `06`. La primera vez, `04` descarga la grilla de población de WorldPop (23 MB, servidor de WorldPop; no usa Overpass) y verifica su SHA-256 contra `data/raw/worldpop_log.json`.
4. Los parámetros (semilla 42, buffers, velocidad de caminata, umbrales) están en `src/config.py`.

Descripción completa del flujo en [`docs/hito1/10_pipeline_metodologico.md`](docs/hito1/10_pipeline_metodologico.md).

## Explorador interactivo

`web/explorador/index.html` muestra las isócronas, las zonas desatendidas, los establecimientos y los sitios propuestos, con un control de minutos y el detalle de cada celda de 250 m. Para abrirlo en local hace falta un servidor (la página carga los JSON con `fetch`): `python -m http.server -d web/explorador 8000` y abrir <http://localhost:8000>. Los datos se regeneran con `notebooks/06_datos_explorador`.

## Datos y reproducibilidad

- Los datos de `data/raw`, `data/interim` y los GeoPackage **no se versionan** (pesan decenas de MB y OSM cambia con el tiempo). Se versionan los registros de cada descarga, con fecha, consulta, versiones de librerías y SHA-256 de los archivos:
  - `data/raw/descarga_log.json` (grafo, descargado el 2026-10-03 21:50 UTC)
  - `data/raw/poi_descarga_log.json` (POI, 22:02 UTC)
  - `data/raw/simplify_comparacion.json` (comparación de `simplify`, 23:21 UTC)
  - `data/raw/worldpop_log.json` (población WorldPop 2020, descargada el 2026-11-27 20:28 UTC)
- Los archivos descargados se pueden compartir por separado para verificar los hashes.
- Las tablas pequeñas de resultados están en `data/processed/*.csv`.

## Resultados del Hito 1 (resumen)

- Grafo peatonal limpio: 17 265 nodos y 51 216 aristas en EPSG:32718, con un componente por distrito (Miraflores y San Juan de Miraflores no son contiguos).
- 583 POI válidos integrados al grafo: 74 de salud, 407 de educación y 102 de mercados.
- Redes espaciales sin hubs y sin efecto de mundo pequeño; densidad de red casi igual en ambos distritos (≈ 407 y 414 nodos/km²) pero con composición distinta (SJM: más escaleras y vías locales).
- `simplify=True` reduce los nodos un 58 % conservando intersecciones y longitud total.
- Efecto de borde evaluado en el Hito 2: sesgo ≤ 4.1 pp, se mantiene el grafo (`docs/hito2/01_nota_ampliar_grafo.md`).

## Resultados del Hito 2 (resumen)

Detalle, tablas y discusión en [`docs/hito2/02_resultados_para_articulo.md`](docs/hito2/02_resultados_para_articulo.md).

- **Salud es la brecha:** población a ≤ 10 min, 98 % en Miraflores frente a 62 % en SJM; a ≤ 15 min, 99 % frente a 86 % (52 000 personas de SJM a más de 15 min). SJM tiene 5.5 veces menos establecimientos de salud por habitante.
- **Educación y mercados:** cobertura casi completa en ambos distritos (≥ 89 % a 10 min y ≥ 98.9 % a 15 min).
- **Ciudad de 15 minutos** (los tres servicios): 99 % de la población en Miraflores y 86 % en SJM.
- A igual densidad de población, la brecha de salud es de ~50 pp: no se explica por la densidad.
- Los buffers circulares sobreestiman la cobertura hasta 23 pp; la razón red/línea recta (≈ 1.3) coincide con la circuity.
- Tres establecimientos nuevos (máxima cobertura) llevarían la salud a 15 min en SJM del 86 % al 98 %.

## Atribución

Datos © OpenStreetMap contributors, disponibles bajo la licencia ODbL (<https://www.openstreetmap.org/copyright>).
Población: WorldPop (www.worldpop.org), 2020, licencia CC BY 4.0.
