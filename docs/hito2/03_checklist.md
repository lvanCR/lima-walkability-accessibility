# Hito 2 – Checklist contra la rúbrica

Estado al cierre del trabajo técnico del Hito 2 (2026-11-27). `[x]` = hecho y verificado; `[ ]` = pendiente.

## Contenido que pide el tema 4
- [x] Isócronas de 5, 10 y 15 min desde salud, educación y mercados (y hospitales como subcapa): `04` §3 y §6, mapas `hito2_01`–`03`.
- [x] Mapas de cobertura: `hito2_01`–`05`.
- [x] Porcentaje de nodos y de superficie cubierta (y de población): `04` §4–5, `hito2_cobertura.csv`.
- [x] Detección de zonas desatendidas: `04` §9, `hito2_05`, `hito2_zonas_desatendidas.csv`.
- [x] Comparación entre áreas de distinto nivel socioeconómico y densidad: `05` §2–3, `hito2_06`–`08`.

## Construcción y calidad del dato (15 %)
- [x] Capa de población añadida (WorldPop 2020) con log y SHA-256: `data/raw/worldpop_log.json`.
- [x] Decisión sobre la ampliación del grafo, documentada: `01_nota_ampliar_grafo.md` (sesgo ≤ 4.1 pp, se mantiene).

## Rigor en el análisis de red (30 %)
- [x] Dijkstra multiorigen validado contra el cálculo por longitud (4 capas × 3 umbrales).
- [x] Validación frente al modelo euclidiano: `hito2_09`.
- [x] Sensibilidad (velocidad, escaleras, snap, ancho del área): `hito2_10`, `hito2_sensibilidad*.csv`.
- [x] Control de sesgo de escala: cobertura en %, oferta por 10 000 hab. y por km², quintiles de densidad comunes.
- [x] Conexión con métricas de red: centralidad de los nodos con POI y Spearman cercanía–tiempo (`05` §6).
- [x] Modelo de localización (máxima cobertura): `05` §7, `hito2_11`.

## Visualización y cartografía (15 %)
- [x] 6 mapas nuevos con escala, norte, leyenda y fuente (OSM + WorldPop); 5 gráficos. Pies en `figures/CATALOGO.md`.
- [ ] Legibilidad en escala de grises: **no verificada** (la paleta rojo-amarillo-verde no se distingue bien en grises ni para daltonismo rojo-verde; si el docente lo exige, cambiar `COL_B` en `04` por una paleta secuencial tipo viridis).

## Interpretación y explicabilidad (20 %)
- [x] Hallazgos y discusión preparados: `02_resultados_para_articulo.md` §4.
- [x] Limitaciones: §5 del mismo archivo.
- [x] Artículo en LaTeX: integrado en el informe existente `D:/Informes/TP-TF - Complex Networks/Grupo08_ComplexNetworks_Hito1.tex` (50 páginas). Falta el enlace al video del Hito 2 (Anexo F).

## Reproducibilidad y código (10 %)
- [x] `04` y `05` se ejecutan de principio a fin sin red (salvo la primera descarga de WorldPop, automática).
- [x] Código reutilizable en `src/accesibilidad.py` y `src/poi.py`; parámetros en `src/config.py`.
- [x] `requirements.txt` actualizado (`rasterio==1.5.2`).
- [ ] `git push` y acceso del docente: **a cargo del equipo**.

## Comunicación (10 %)
- [ ] Exposición (10 min) y video (10 min): **a cargo del equipo**. Material: figuras `hito2_*` y `02_resultados_para_articulo.md`.
