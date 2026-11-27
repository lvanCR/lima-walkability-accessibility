# Hito 2 – Resultados y material para el artículo

Reúne todo lo que el artículo necesita del Hito 2: métodos (con sus parámetros), cifras, tablas, figuras y limitaciones. El Hito 1 está en `docs/hito1/13_resumen_de_resultados.md`. Todas las cifras salen de `notebooks/04_isocronas_y_cobertura.ipynb` y `notebooks/05_comparacion_y_validacion.ipynb`, y de las tablas `data/processed/hito2_*.csv`.

Grafo: descarga de OSM del 2026-10-03. Población: WorldPop 2020. Velocidad base: 4.8 km/h (80 m/min), con 5, 10 y 15 min = 400, 800 y 1 200 m.

---

## 1. Pregunta y objetivos (para Introducción)

- **Objetivo general:** medir la accesibilidad peatonal a salud, educación y mercados en Miraflores y San Juan de Miraflores (SJM) mediante áreas de servicio (isócronas) sobre el grafo peatonal de OSM, y comparar dos distritos de distinto nivel socioeconómico y densidad.
- **Objetivos específicos:**
  1. Isócronas de 5, 10 y 15 min desde todo el equipamiento.
  2. Cobertura en porcentaje de nodos, de población y de superficie.
  3. Detección de zonas desatendidas.
  4. Comparación entre distritos y entre niveles de densidad.
  5. Validación (modelo euclidiano, efecto de borde) y sensibilidad a los parámetros.
  6. Propuesta de ubicación de nuevos establecimientos de salud.
- **Marco «ciudad de 15 minutos»** (Moreno et al., 2021): los tres servicios básicos a ≤ 15 min a pie.

## 2. Métodos (sección 3 del artículo)

### 2.1 Datos añadidos en el Hito 2

| Dato | Detalle | Fuente / archivo |
|---|---|---|
| Población | WorldPop 2020, Perú, *constrained* (población repartida solo en celdas con edificaciones), píxel de 3″ (≈ 92 m), BSGM | `data/raw/worldpop_log.json` (URL, fecha 2026-11-27 20:28 UTC, SHA-256 `2af975cd…71d8`, CC BY 4.0) |
| Población por distrito | Miraflores 84 445 hab. (1 106 píxeles, 8 940 hab/km²); SJM 367 242 hab. (2 310 píxeles, 16 644 hab/km²) | `hito2_poblacion_distritos.csv` |
| POI de la zona ampliada | Únicos tras deduplicar: salud 52 (6 hospitales), educación 322, mercados 101. Usados solo para medir el efecto de borde | `04` §10 |

Contraste con el censo 2017 (INEI, **verificar la cifra antes de citarla**): unos 99 000 habitantes en Miraflores y 355 000 en SJM. WorldPop es una estimación modelada y se usa solo como peso relativo.

### 2.2 Procedimiento

1. **Tiempo al equipamiento más cercano:** Dijkstra multiorigen sobre el `DiGraph` ponderado por `tiempo_min`. Todos los nodos con un POI de la capa son orígenes a la vez. Como el grafo es simétrico, el tiempo de ida es igual al de vuelta. Se calcula para salud (70 nodos origen), educación (364), mercados (100) y, como subcapa, hospitales (8, etiquetados `amenity=hospital` en OSM). Corte: 120 min.
2. **Validación interna:** con la longitud como peso y cortes de 400, 800 y 1 200 m salen exactamente los mismos nodos en las 4 capas y los 3 umbrales.
3. **Isócronas:** cada nodo pertenece a la isócrona de *T* min si su tiempo es ≤ *T*. La unión de isócronas de todos los establecimientos de una capa es su área de servicio.
4. **Población por nodo:** cada píxel de WorldPop con centro dentro de un distrito se asigna a su nodo más cercano (distancia mediana 28 m, p90 61 m, máximo 321 m) y hereda su tiempo.
5. **Superficie:** el área de servicio se dibuja con los tramos de calle alcanzados, incluidas las calles recorridas a medias (desde un nodo alcanzado en *t* min se avanzan (*T* − *t*) × 80 m), más un buffer de 50 m a cada lado. Se expresa sobre el área del distrito y sobre el «área con red» (buffer de 50 m de todas las calles: 9.02 km² = 95.5 % de Miraflores y 20.13 km² = 91.2 % de SJM).
6. **Zonas desatendidas:** celdas de 250 m con población. Una celda está desatendida si más del 50 % de su población está a más de 15 min. Las celdas contiguas se agrupan en zonas.
7. **Ciudad de 15 minutos:** número de capas (de 3) a ≤ 15 min (y ≤ 10 min) por nodo y por habitante.
8. **Comparación por densidad:** quintiles de densidad de población de las celdas de 250 m, comunes a ambos distritos. Cortes: 688 / 6 646 / 10 171 / 15 509 / 20 837 / 30 279 hab/km².
9. **Validación externa:** cobertura con buffers circulares (distancia euclidiana, kd-tree) frente a la cobertura por la red.
10. **Efecto de borde:** POI de la zona ampliada conectados a los nodos del borde del grafo con un costo euclidiano × rodeo (1.0 y 1.3); criterio de 5 pp (`01_nota_ampliar_grafo.md`).
11. **Sensibilidad:** velocidad (4.0 / 4.8 / 5.5 km/h), escaleras ×2 en tiempo (2 310 aristas dirigidas), snap ≤ 50 m en vez de 100 m, ancho del área de servicio (25 / 50 / 100 m).
12. **Centralidad y ubicación:** percentil de cercanía e intermediación (Hito 1) de los nodos con POI frente al resto (Mann–Whitney unilateral, por distrito) y correlación de Spearman entre cercanía y tiempo al equipamiento.
13. **Localización:** problema de máxima cobertura (Church y ReVelle, 1974), resuelto de forma voraz con garantía de al menos (1 − 1/e) ≈ 63 % del óptimo. Se eligen *k* = 3 nodos por distrito para maximizar la población nueva a ≤ 15 min de salud; los candidatos son todos los nodos del distrito.

Código: `src/accesibilidad.py` (tiempos, áreas de servicio, población, máxima cobertura), `src/poi.py` (deduplicación) y `src/config.py` (parámetros: `AREA_BUFFER_M`, `CELDA_M`, `BORDE_CRITERIO_PP`, `VELOCIDADES_SENS_KMH`, `FACTOR_ESCALERA`, `N_SITIOS_NUEVOS`).

## 3. Resultados (sección 4)

### 3.1 Cobertura de población (tabla principal) – `hito2_cobertura.csv`

| Capa | Distrito | ≤ 5 min | ≤ 10 min | ≤ 15 min | Mediana (min) | p90 (min) |
|---|---|---:|---:|---:|---:|---:|
| Salud | Miraflores | 57.9 % | 98.1 % | 99.2 % | 4.5 | 8.4 |
| | SJM | 26.2 % | 62.4 % | 85.7 % | 8.0 | 18.1 |
| Educación | Miraflores | 73.6 % | 96.0 % | 99.5 % | 3.5 | 7.3 |
| | SJM | 84.1 % | 97.5 % | 99.2 % | 2.4 | 6.1 |
| Mercados | Miraflores | 51.0 % | 90.8 % | 99.4 % | 4.9 | 9.8 |
| | SJM | 48.1 % | 88.9 % | 98.9 % | 5.2 | 10.3 |
| Hospitales | Miraflores | 9.3 % | 25.4 % | 45.7 % | 16.0 | 27.1 |
| | SJM | 2.6 % | 11.7 % | 24.9 % | 23.2 | 45.4 |

Medianas y p90 ponderados por población (`hito2_tiempos_resumen.csv`).

**Cobertura de nodos** (sin ponderar): muy parecida a la de población (diferencias < 9 pp). Salud: 59.2 / 99.0 / 99.9 % en Miraflores y 26.6 / 64.3 / 85.9 % en SJM.

### 3.2 Cobertura de superficie – `hito2_cobertura.csv` (`pct_superficie`, `pct_area_con_red`)

| Capa (15 min) | Miraflores: % distrito / % área con red | SJM: % distrito / % área con red |
|---|---|---|
| Salud | 95.2 / 99.7 | 75.6 / 82.9 |
| Educación | 95.4 / 99.9 | 90.5 / 99.2 |
| Mercados | 95.4 / 99.9 | 89.0 / 97.6 |
| Hospitales | 46.4 / 48.6 | 20.8 / 22.8 |

A 10 min, salud: 94.2 / 98.6 % en Miraflores y 57.0 / 62.5 % en SJM. El techo del «% del distrito» es el área con red (95.5 % y 91.2 %).

### 3.3 Ciudad de 15 minutos – `hito2_ciudad_15_min.csv`

| % de población con… | 0 servicios | 1 | 2 | 3 (los tres) |
|---|---:|---:|---:|---:|
| Miraflores, ≤ 15 min | 0.4 | 0.2 | 0.5 | **98.9** |
| SJM, ≤ 15 min | 0.8 | 0.3 | 13.2 | **85.7** |
| Miraflores, ≤ 10 min | 1.3 | 0.5 | 10.3 | **88.0** |
| SJM, ≤ 10 min | 2.3 | 4.5 | 35.4 | **57.9** |

En SJM el servicio que falta es casi siempre salud.

### 3.4 Zonas desatendidas – `hito2_zonas_desatendidas.csv`

Población a más de 15 min: salud **52 352 en SJM** y 673 en Miraflores; educación 3 068 y 449; mercados 4 048 y 528.

Zonas de salud (celdas de 250 m con > 50 % de la población a > 15 min): 67 celdas en 10 zonas.

| Zona | Distrito | Ubicación (aprox.) | Celdas | km² | Población | A > 15 min | Tiempo mediano |
|---|---|---|---:|---:|---:|---:|---:|
| 1 | SJM | extremo sur | 44 | 2.75 | 39 982 | 38 179 | 24.0 min |
| 2 | SJM | laderas del norte | 8 | 0.50 | 4 896 | 4 224 | 16.7 min |
| 3 | SJM | centro-este (ladera) | 4 | 0.25 | 3 517 | 2 225 | 15.6 min |
| 4–10 | SJM (5), Miraflores (2) | celdas sueltas en laderas o en el borde | 1–3 | ≤ 0.19 | < 1 300 c/u | | |

La zona 1 concentra el 73 % de la población sin salud a 15 min de SJM. Verificar en el mapa los nombres de los barrios antes de citarlos. Educación y mercados solo tienen celdas sueltas (≤ 2 celdas por zona, < 2 400 hab.).

### 3.5 Comparación entre distritos – `hito2_comparacion_distritos.csv`

| | Miraflores | SJM | Razón |
|---|---:|---:|---:|
| Población (WorldPop) | 84 445 | 367 242 | 4.3× |
| Densidad (hab/km²) | 8 940 | 16 644 | 1.9× |
| Salud: POI en el distrito / por 10 000 hab. | 30 / 3.55 | 24 / 0.65 | **5.5×** |
| Educación: POI / por 10 000 hab. | 63 / 7.46 | 284 / 7.73 | ≈ 1 |
| Mercados: POI / por 10 000 hab. | 30 / 3.55 | 51 / 1.39 | 2.6× |
| Hospitales (OSM) / por 10 000 hab. | 4 / 0.47 | 3 / 0.08 | 5.8× |

Lectura: la oferta educativa por habitante es igual; la de mercados es 2.6 veces menor en SJM, pero no se traduce en peor acceso (89 % frente a 91 % a 10 min), porque en un tejido más denso cada mercado sirve a más gente a la misma distancia. La de salud es 5.5 veces menor y sí se traduce en peor acceso.

### 3.6 Accesibilidad según densidad – `hito2_cobertura_por_densidad.csv`

Salud a ≤ 10 min, por quintil de densidad de la celda:

| Quintil | Miraflores | SJM |
|---|---:|---:|
| Q1 (baja) | 94.8 % | 40.9 % |
| Q2 | 98.2 % | 47.2 % |
| Q3 | 99.7 % | 46.2 % |
| Q4 | 100 % (3 celdas) | 62.5 % |
| Q5 (alta) | – (sin celdas) | 71.0 % |

- **A igual densidad (Q1–Q3), SJM tiene ~50 pp menos de cobertura de salud:** la brecha no se explica por la densidad, sino por la distribución del equipamiento.
- **Dentro de SJM, las zonas más densas están mejor servidas** (41 % en Q1 frente a 71 % en Q5): el equipamiento sigue a la demanda, y la periferia de baja densidad (laderas, extremo sur) es la desatendida.
- Miraflores no tiene celdas del quintil 5 y solo tres del Q4: la densidad de SJM es casi el doble.

### 3.7 Validación: red frente a buffers circulares – `hito2_validacion_euclidiana.csv`

| Capa | Distrito | Red ≤ 10 min | Círculo de 800 m | Sobreestimación |
|---|---|---:|---:|---:|
| Salud | Miraflores | 98.1 % | 100 % | +1.9 pp |
| Salud | SJM | 62.4 % | 78.0 % | **+15.6 pp** |
| Mercados | Miraflores | 90.8 % | 98.3 % | +7.5 pp |
| Mercados | SJM | 88.9 % | 99.7 % | +10.8 pp |
| Salud (5 min) | SJM | 26.2 % | 40.1 % | +13.9 pp |
| Mercados (5 min) | Miraflores / SJM | 51.0 / 48.1 % | 73.2 / 71.2 % | +22 / +23 pp |

Razón mediana entre distancia por la red y en línea recta al mercado más cercano: **1.30 (Miraflores) y 1.34 (SJM)**, coherente con la circuity de trayectos cortos medida en el Hito 1 (1.26 y 1.37). El modelo euclidiano sobreestima más donde hay rodeos (laderas, escaleras, vías rápidas) y en los umbrales cortos.

### 3.8 Efecto de borde – `hito2_efecto_borde.csv` y `01_nota_ampliar_grafo.md`

Sesgo máximo +4.1 pp (hospitales, 15 min, SJM, rodeo 1.0); salud 15 min SJM +3.3 pp (rodeo 1.0) / +2.5 pp (rodeo 1.3); el resto ≤ 1.9 pp. **< 5 pp → se mantiene el grafo de 300 m.**

### 3.9 Sensibilidad – `hito2_sensibilidad.csv`, `hito2_sensibilidad_ancho_area.csv`

Población a ≤ 10 min:

| Escenario | Salud Mir. | Salud SJM | Mercados Mir. | Mercados SJM | Educación Mir. | Educación SJM |
|---|---:|---:|---:|---:|---:|---:|
| 4.0 km/h | 89.6 | 52.0 | 83.9 | 79.7 | 93.4 | 94.8 |
| **4.8 km/h (base)** | **98.1** | **62.4** | **90.8** | **88.9** | **96.0** | **97.5** |
| 5.5 km/h | 98.9 | 71.2 | 93.9 | 94.1 | 98.4 | 98.2 |
| Escaleras ×2 | 97.8 | 61.6 | 90.5 | 87.9 | 96.0 | 97.1 |
| Snap ≤ 50 m | 97.8 | 62.4 | 90.8 | 84.4 | 95.4 | 97.4 |

- La **velocidad** es el parámetro más influyente: a 4.0 km/h (adultos mayores, personas con carga) la cobertura de salud en SJM baja 10 pp, hasta el 52 %. La brecha de salud entre distritos se mantiene en todos los escenarios (28–38 pp).
- Las **escaleras ×2** apenas cambian la cobertura (≤ 1 pp): están en las laderas, que ya quedan fuera de los 10 min.
- El **umbral de snap** solo importa en mercados de SJM (−4.5 pp).
- El **ancho del área de servicio** (25 / 50 / 100 m) mueve mucho el «% del distrito» (salud SJM a 10 min: 49 / 57 / 64 %) y poco el «% del área con red» (61 / 63 / 66 %). Conviene reportar este último.

### 3.10 Ubicación del equipamiento y centralidad – `hito2_centralidad_poi.csv`, `hito2_spearman_cercania_tiempo.csv`

Percentil mediano de los nodos con POI (el resto ≈ 50) y valor *p* de Mann–Whitney unilateral:

| | Cercanía Mir. | Intermed. Mir. | Cercanía SJM | Intermed. SJM |
|---|---|---|---|---|
| Salud | 39 (p = 0.86) | 40 (0.80) | **69 (0.002)** | **82 (0.001)** |
| Educación | 43 (0.74) | 63 (0.058) | **66 (< 0.001)** | **62 (< 0.001)** |
| Mercados | **70 (0.005)** | **72 (0.005)** | 43 (0.76) | 53 (0.76) |

- En SJM la salud y la educación se ubican en nodos centrales (sobre todo en ejes de alta intermediación). Por eso el centro del distrito está bien servido y la periferia no.
- En Miraflores la salud no está en nodos especialmente centrales: está repartida por todo el distrito.
- Spearman entre cercanía y tiempo al equipamiento: en SJM, −0.52 (salud), −0.47 (educación) y −0.79 (hospitales); en Miraflores, débil (−0.30 a +0.08). En SJM, estar en el «centro topológico» de la red significa estar cerca de los servicios; en Miraflores la accesibilidad es homogénea y no depende de la posición en la red.

### 3.11 Sitios propuestos para salud (máxima cobertura) – `hito2_sitios_propuestos_salud.csv`

| Distrito | Sitio | Población nueva a ≤ 15 min | Acumulada | Cobertura de salud a 15 min |
|---|---|---:|---:|---|
| SJM | 1 (extremo sur) | 31 587 | 31 587 | 85.7 → 94.3 % |
| SJM | 2 (sur) | 6 813 | 38 399 | → 96.2 % |
| SJM | 3 (norte) | 5 641 | 44 041 | → **97.7 %** |
| Miraflores | 1–3 | 307 + 302 + 63 | 673 | 99.2 → 100 % |

Con un solo establecimiento nuevo en el sur de SJM se cubre al 60 % de la población que hoy está a más de 15 min. Coordenadas (EPSG:32718) en el CSV. Es un ejercicio de priorización sobre la red, no un estudio de factibilidad (suelo, costos, demanda real de atención).

## 4. Discusión (sección 5): ideas clave

1. **La brecha es de salud, no general.** En educación y mercados ambos distritos están cerca de la «ciudad de 15 minutos» (≥ 98.9 % a 15 min). En salud, SJM deja a 52 000 personas (14 %) a más de 15 min y a 38 % a más de 10 min, frente a menos del 2 % en Miraflores.
2. **Oferta por habitante frente a acceso.** SJM tiene 5.5 veces menos establecimientos de salud por habitante. La densidad compensa en mercados (2.6 veces menos, mismo acceso), pero no en salud.
3. **No es un efecto de la densidad:** a igual quintil de densidad la brecha de salud es de ~50 pp. Dentro de SJM la periferia de baja densidad está peor servida que el centro.
4. **Teoría de redes:**
   - Red espacial planar sin hubs (Hito 1): la accesibilidad la determina la distancia física y el rodeo, no atajos topológicos.
   - La circuity (≈ 1.3) reduce el radio efectivo de una isócrona de 15 min de 1 200 m a ≈ 900 m en línea recta, y el modelo euclidiano sobreestima la cobertura hasta 23 pp.
   - En SJM la centralidad de cercanía predice el acceso a servicios (ρ = −0.5 a −0.8) porque el equipamiento se concentra en ejes de alta intermediación. En Miraflores la oferta está distribuida y la posición en la red no importa.
5. **Barreras físicas y morfología:** las zonas desatendidas coinciden con las laderas del norte y el este de SJM (escaleras, calles sin salida, más rodeo) y con el extremo sur. Las vías rápidas de OSM (Panamericana Sur en SJM; Vía Expresa y Circuito de Playas en Miraflores) son barreras que obligan a rodeos.
6. **Hospitales:** ni en Miraflores (46 %) ni en SJM (25 %) la mayoría vive a 15 min a pie de un hospital. Es esperable, porque el hospital es un servicio de escala metropolitana. Se reporta como referencia, no como meta peatonal.
7. **Planificación:** tres sitios elegidos con máxima cobertura llevarían la salud a 15 min en SJM del 86 % al 98 %. El primero, en el extremo sur, aporta el 72 % de esa mejora.

## 5. Limitaciones (sección 5)

1. **Completitud de OSM:** el inventario de salud depende de lo mapeado. En SJM puede faltar equipamiento (postas, consultorios) y eso exageraría la brecha. Las etiquetas también varían: un Centro de Atención Primaria de EsSalud y un policlínico aparecen como `amenity=hospital`, y dos establecimientos llamados «Hospital» están como `clinic`.
2. **Accesibilidad no ponderada por capacidad:** una clínica privada pequeña y el Hospital María Auxiliadora cuentan igual. No se considera tamaño, horario, costo ni si el establecimiento es público o privado; esto último es relevante en la comparación socioeconómica.
3. **Población modelada:** WorldPop 2020 reparte la población con un modelo, no con el censo por manzana. Además, cada píxel de ≈ 92 m se asigna a un solo nodo.
4. **Velocidad constante,** sin pendiente. Las escaleras ×2 apenas cambian el resultado, pero no se modeló la pendiente de las laderas. La sensibilidad a 4.0 km/h muestra que la población mayor tiene bastante menos acceso.
5. **Efecto de borde:** sesgo ≤ 4.1 pp, concentrado en salud de SJM. Se estimó con una aproximación euclidiana × rodeo para el tramo fuera del grafo.
6. **Nivel socioeconómico como contexto:** no se midió a nivel intradistrital (sin datos de NSE por manzana). La comparación es entre distritos y por densidad.
7. **Superficie:** depende del ancho del buffer (25–100 m). Se reportan dos denominadores.
8. **Máxima cobertura voraz:** aproximada (≥ 63 % del óptimo), sin restricciones de suelo ni capacidad.
9. **Dos redes independientes** (distritos no contiguos) y descarga de OSM de una fecha (2026-10-03).

## 6. Conclusiones (sección 6): borrador de puntos

- Miraflores cumple la ciudad de 15 minutos para el 99 % de su población; SJM, para el 86 %. A 10 min: 88 % frente a 58 %.
- La diferencia se debe a la salud: 5.5 veces menos establecimientos por habitante y concentrados en el centro del distrito. El extremo sur y las laderas del norte son las zonas desatendidas.
- Medir sobre la red es necesario: los buffers circulares sobreestiman la cobertura hasta en 23 pp, y más en el distrito con más rodeo.
- Recomendaciones: priorizar salud en el sur de SJM (un establecimiento cubre a ~32 000 personas); completar el mapeo de salud en OSM; trabajos futuros con población censal, pendiente, capacidad de los establecimientos y transporte público.

## 7. Figuras del Hito 2

Pies completos en `figures/CATALOGO.md`.

| Figura | Archivo | Sección |
|---|---|---|
| Isócronas de salud | `figures/maps/hito2_01_isocronas_salud.png` | 4 (mapa obligatorio) |
| Isócronas de educación | `figures/maps/hito2_02_isocronas_educacion.png` | 4 |
| Isócronas de mercados | `figures/maps/hito2_03_isocronas_mercados.png` | 4 |
| Ciudad de 15 minutos | `figures/maps/hito2_04_ciudad_15_min.png` | 4 |
| Zonas desatendidas en salud | `figures/maps/hito2_05_desatendidas_salud.png` | 4 |
| Curvas de acceso | `figures/plots/hito2_06_curvas_acceso.png` | 4 |
| Cobertura de población (barras) | `figures/plots/hito2_07_cobertura_poblacion.png` | 4 |
| Cobertura por densidad | `figures/plots/hito2_08_cobertura_por_densidad.png` | 4/5 |
| Red frente a círculos | `figures/plots/hito2_09_red_vs_euclidiana.png` | 4/5 (validación) |
| Sensibilidad | `figures/plots/hito2_10_sensibilidad.png` | 5 |
| Sitios propuestos (SJM) | `figures/maps/hito2_11_sitios_propuestos_salud.png` | 5/6 |

## 8. Tablas (CSV) del Hito 2

| Archivo | Contenido |
|---|---|
| `hito2_cobertura.csv` | % nodos, % población, % superficie y % del área con red, por distrito × capa × umbral |
| `hito2_tiempos_resumen.csv` | Mediana, p90 y media (ponderadas por población) del tiempo al más cercano |
| `hito2_tiempos_nodos.csv` | Tiempo a cada capa y población asignada, por nodo de los distritos |
| `hito2_poblacion_distritos.csv` | Población WorldPop, densidad, área y área con red |
| `hito2_ciudad_15_min.csv` | % de población según el nº de servicios a ≤ 10 y ≤ 15 min |
| `hito2_zonas_desatendidas.csv` | Zonas desatendidas por capa (celdas, km², población, tiempo mediano, centroide) |
| `hito2_efecto_borde.csv` | Sesgo por efecto de borde por capa, umbral, distrito y rodeo |
| `hito2_comparacion_distritos.csv` | Oferta por habitante y acceso, por distrito |
| `hito2_cobertura_por_densidad.csv` | Cobertura a 10 min por quintil de densidad |
| `hito2_validacion_euclidiana.csv` | Cobertura por la red frente a buffers circulares |
| `hito2_sensibilidad.csv`, `hito2_sensibilidad_ancho_area.csv` | Escenarios de sensibilidad |
| `hito2_centralidad_poi.csv`, `hito2_spearman_cercania_tiempo.csv` | Centralidad de los nodos con POI; correlación cercanía–tiempo |
| `hito2_sitios_propuestos_salud.csv` | Sitios del modelo de máxima cobertura |
| `hito2_accesibilidad.gpkg` (no versionado) | Píxeles de población con tiempos, celdas de 250 m y polígonos de áreas de servicio |

## 9. Referencias nuevas sugeridas

**Verificar** volumen, páginas y DOI de cada una antes de citarlas (no se consultaron en línea). Se suman a las del Hito 1 (`docs/hito1/13_resumen_de_resultados.md` §10).

- Church, R., & ReVelle, C. (1974). The maximal covering location problem. *Papers of the Regional Science Association, 32*(1), 101–118.
- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*, 269–271.
- Geurs, K. T., & van Wee, B. (2004). Accessibility evaluation of land-use and transport strategies: Review and research directions. *Journal of Transport Geography, 12*(2), 127–140.
- Hansen, W. G. (1959). How accessibility shapes land use. *Journal of the American Institute of Planners, 25*(2), 73–76.
- Moreno, C., Allam, Z., Chabaud, D., Gall, C., & Pratlong, F. (2021). Introducing the "15-minute city": Sustainability, resilience and place identity in future post-pandemic cities. *Smart Cities, 4*(1), 93–111.
- Tatem, A. J. (2017). WorldPop, open data for spatial demography. *Scientific Data, 4*, 170004.
- WorldPop / Bondarenko, M., Kerr, D., Sorichetta, A., & Tatem, A. J. (2020). *Census/projection-disaggregated gridded population datasets for 189 countries in 2020 using Built-Settlement Growth Model (BSGM) outputs* [Conjunto de datos]. University of Southampton. https://doi.org/10.5258/SOTON/WP00684 (licencia CC BY 4.0; **verificar el DOI**).
- INEI (2018). *Censos Nacionales 2017: XII de Población, VII de Vivienda y III de Comunidades Indígenas* (para la población oficial por distrito).
