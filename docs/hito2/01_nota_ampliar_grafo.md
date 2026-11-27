# Nota para el Hito 2 – ¿Ampliar el grafo más allá del buffer de 300 m?

**Estado:** cerrada (2026-11-27). **Decisión: mantener el grafo con buffer de 300 m.** El sesgo por efecto de borde es como máximo de **4.1 puntos porcentuales**, por debajo del criterio de 5 pp. Análisis en `notebooks/04_isocronas_y_cobertura.ipynb`, sección 10; tabla `data/processed/hito2_efecto_borde.csv`.

## Contexto

- El grafo peatonal se descargó con los distritos (Miraflores + San Juan de Miraflores) más un buffer de **300 m**.
- Los POI se descargaron con un buffer de **1 200 m** (distancia que se camina en 15 min a 4.8 km/h), para poder evaluar este punto.
- Más de la mitad del equipamiento quedó en la zona ampliada (300–1 200 m), **fuera del grafo**:

| Capa | Total (brutos) | Dentro de los distritos + buffer 300 m | Zona ampliada (300–1 200 m), únicos tras deduplicar |
|---|---:|---:|---:|
| Salud | 126 | 74 | 52 (6 hospitales) |
| Educación | 748 | 417 | 322 |
| Mercados | 205 | 102 | 101 |

## Por qué importa

La accesibilidad de un residente cercano al límite depende también del equipamiento que está al otro lado. Con el grafo de 300 m ese equipamiento no cuenta en las isócronas y la cobertura de los nodos próximos al límite se **subestima**.

## Cómo se decidió

**La prueba propuesta originalmente no servía.** La idea era comparar la cobertura de los nodos a más de 1 200 m del borde del grafo con la del total. Pero el 99.8 % de los nodos de Miraflores (y el 80 % de los de SJM) están a menos de 1 200 m del borde: casi no hay nodos «interiores», y los pocos que hay son una zona céntrica distinta, por lo que la diferencia mezclaría el efecto de borde con la geografía.

**Prueba directa** (sección 10 de `04`), usando los POI de la zona ampliada que ya estaban descargados:

1. Deduplicación de los POI externos con la misma regla de `02b` (`src/poi.py`).
2. Para cada nodo del borde del grafo (865 nodos a ≤ 60 m del límite distritos + 300 m) se estima el tiempo hasta el POI externo más cercano como distancia en línea recta × rodeo / 80 m/min.
3. Dijkstra desde una fuente virtual conectada a los POI internos (costo 0) y a los nodos del borde (costo estimado).
4. Sesgo = cobertura de población con POI externos − cobertura base.

Se usan dos rodeos: 1.0 (línea recta, cota superior del sesgo) y 1.3 (circuity de trayectos cortos del Hito 1).

## Resultado

| Capa | Umbral | Distrito | Base | Con POI externos (rodeo 1.0) | Sesgo (1.0) | Sesgo (1.3) |
|---|---|---|---:|---:|---:|---:|
| Hospitales | 15 min | SJM | 24.9 % | 29.0 % | **+4.1 pp** | +2.8 pp |
| Salud | 15 min | SJM | 85.7 % | 89.1 % | +3.3 pp | +2.5 pp |
| Salud | 10 min | SJM | 62.4 % | 64.3 % | +1.9 pp | +0.8 pp |
| Hospitales | 15 min | Miraflores | 45.7 % | 47.5 % | +1.9 pp | +0.7 pp |
| Mercados | 10 min | ambos | 88.9 / 90.8 % | | ≤ 0.5 pp | ≤ 0.5 pp |
| Educación | todos | ambos | | | ≤ 0.2 pp | ≤ 0.1 pp |

Ningún caso supera 5 pp, así que el grafo se mantiene. El sesgo se concentra en **salud en SJM**, de modo que la brecha de salud entre distritos podría estar **sobreestimada en unos 2–4 pp** a 15 min. Aun así, la brecha (99 % frente a 86 %) se mantiene muy por encima de ese margen.

## Para el informe (sección 5, Discusión)

Declarar el efecto de borde como limitación, describir esta prueba y su resultado (sesgo ≤ 4.1 pp, concentrado en salud en SJM) y explicar que se usó una aproximación euclidiana × rodeo para el tramo fuera del grafo.
