"""Isócronas, cobertura y población para el análisis de accesibilidad peatonal (Hito 2)."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import shapely
from shapely.ops import substring


# ---------------------------------------------------------------- tiempos

def tiempo_al_mas_cercano(D, origenes, cutoff, weight="tiempo_min"):
    """Tiempo (o distancia) de cada nodo al origen más cercano (Dijkstra multiorigen).

    Como el grafo peatonal es simétrico, el tiempo desde el equipamiento hasta el nodo es igual
    al tiempo desde el nodo hasta el equipamiento. Los nodos no alcanzados dentro de `cutoff`
    quedan con `inf`.
    """
    t = nx.multi_source_dijkstra_path_length(D, set(origenes), cutoff=cutoff, weight=weight)
    return pd.Series(t, dtype=float).reindex(list(D.nodes), fill_value=np.inf)


def tiempo_con_origenes_virtuales(D, costos_iniciales, cutoff, weight="tiempo_min"):
    """Dijkstra desde una fuente virtual conectada a varios nodos con un costo inicial.

    `costos_iniciales` es un dict {nodo: costo}. Sirve para sumar un tramo que está fuera del
    grafo (p. ej., del borde del grafo a un POI de la zona ampliada).
    """
    H = D.copy()
    fuente = "__fuente__"
    H.add_node(fuente)
    for n, c in costos_iniciales.items():
        H.add_edge(fuente, n, **{weight: float(c)})
    t = nx.single_source_dijkstra_path_length(H, fuente, cutoff=cutoff, weight=weight)
    t.pop(fuente, None)
    return pd.Series(t, dtype=float).reindex(list(D.nodes), fill_value=np.inf)


# ---------------------------------------------------------------- áreas de servicio

def aristas_no_dirigidas(G):
    """GeoDataFrame con una fila por calle (u, v) no dirigida, con la geometría orientada de u a v."""
    import osmnx as ox
    e = ox.graph_to_gdfs(G, nodes=False).reset_index()
    clave = np.where(e["u"] < e["v"], e["u"].astype(str) + "-" + e["v"].astype(str),
                     e["v"].astype(str) + "-" + e["u"].astype(str))
    e = e.assign(clave=clave).drop_duplicates("clave")
    return e[["u", "v", "length", "geometry"] + [c for c in ("tiene_escalera", "highway_main") if c in e]]


def tramos_alcanzados(aristas, tiempos, minutos, m_por_min):
    """Partes de cada calle alcanzables en `minutos`, incluidas las calles recorridas a medias.

    Para una arista (u, v) de longitud L, desde u se avanzan (T - t(u)) * m_por_min metros y desde
    v lo análogo. Si la suma cubre L, entra la calle entera; si no, solo los tramos desde cada extremo.
    """
    tu = tiempos.reindex(aristas["u"]).to_numpy()
    tv = tiempos.reindex(aristas["v"]).to_numpy()
    ru = np.clip((minutos - tu) * m_por_min, 0, None)
    rv = np.clip((minutos - tv) * m_por_min, 0, None)
    L = aristas["length"].to_numpy()
    geoms = aristas.geometry.to_numpy()
    piezas = []
    for g, l, a, b in zip(geoms, L, ru, rv):
        if a + b >= l:
            piezas.append(g)
            continue
        if a > 0:
            piezas.append(substring(g, 0, a / l, normalized=True))
        if b > 0:
            piezas.append(substring(g, 1 - b / l, 1, normalized=True))
    return piezas


def area_de_servicio(aristas, tiempos, minutos, m_por_min, ancho_m):
    """Polígono del área de servicio: tramos alcanzados con un buffer de `ancho_m` a cada lado."""
    piezas = [p for p in tramos_alcanzados(aristas, tiempos, minutos, m_por_min) if not p.is_empty]
    if not piezas:
        return shapely.Polygon()
    # Buffer por tramo y unión de polígonos: ~50 veces más rápido que bufferizar la MultiLineString
    return shapely.union_all(shapely.buffer(np.array(piezas, dtype=object), ancho_m, quad_segs=4))


# ---------------------------------------------------------------- población

def descargar_con_log(url, destino, log_path, descripcion, licencia):
    """Descarga `url` a `destino` si no existe y guarda un log con fecha, URL y SHA-256."""
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, destino)
    sha = hashlib.sha256(destino.read_bytes()).hexdigest()
    if log_path.exists():
        log = json.loads(log_path.read_text(encoding="utf-8"))
        if log.get("sha256") != sha:
            raise ValueError(f"El SHA-256 de {destino.name} no coincide con el del log")
    else:
        log = {"descripcion": descripcion, "url": url, "archivo": destino.name, "licencia": licencia,
               "fecha_descarga_utc": datetime.fromtimestamp(destino.stat().st_mtime, timezone.utc).isoformat(timespec="minutes"),
               "bytes": destino.stat().st_size, "sha256": sha}
        log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return log


def pixeles_de_poblacion(ruta_raster, limites, crs_metrico, col_distrito="distrito"):
    """Píxeles con población > 0 cuyo centro cae en cada distrito, como puntos en el CRS métrico."""
    import rasterio
    from rasterio.mask import mask
    filas = []
    with rasterio.open(ruta_raster) as r:
        lim = limites.to_crs(r.crs)
        for _, f in lim.iterrows():
            arr, tr = mask(r, [f.geometry], crop=True, all_touched=False, filled=True, nodata=0)
            arr = arr[0]
            arr[arr < 0] = 0
            fil, col = np.nonzero(arr > 0)
            xs, ys = rasterio.transform.xy(tr, fil, col)
            filas.append(pd.DataFrame({col_distrito: f[col_distrito], "poblacion": arr[fil, col].astype(float),
                                       "lon": xs, "lat": ys}))
        area_px = abs(r.res[0] * r.res[1])
    df = pd.concat(filas, ignore_index=True)
    gdf = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df["lon"], df["lat"]), crs=r.crs).to_crs(crs_metrico)
    return gdf


# ---------------------------------------------------------------- cobertura

def cobertura(df, col_tiempo, umbrales, peso=None, por="distrito"):
    """% de filas (o del `peso`) con tiempo <= umbral, por grupo."""
    filas = []
    for g, d in df.groupby(por):
        w = np.ones(len(d)) if peso is None else d[peso].to_numpy()
        for T in umbrales:
            filas.append({por: g, "minutos": T, "pct": 100 * w[(d[col_tiempo] <= T).to_numpy()].sum() / w.sum()})
    return pd.DataFrame(filas)


def percentil_ponderado(x, w, q):
    """Percentil `q` (0-100) de `x` ponderado por `w` (los inf se conservan)."""
    x, w = np.asarray(x, float), np.asarray(w, float)
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = np.cumsum(w) / w.sum()
    return x[np.searchsorted(c, q / 100)]


# ---------------------------------------------------------------- localización

def maxima_cobertura_voraz(alcance, demanda, k):
    """Problema de máxima cobertura resuelto de forma voraz.

    `alcance`: dict {candidato: set(ids de demanda cubiertos)}; `demanda`: Series id -> peso.
    Devuelve una lista de (candidato, peso cubierto nuevo) de largo k.
    """
    cubiertos, elegidos = set(), []
    for _ in range(k):
        mejor, ganancia = None, 0.0
        for c, s in alcance.items():
            g = demanda.reindex(list(s - cubiertos)).sum()
            if g > ganancia:
                mejor, ganancia = c, g
        if mejor is None:
            break
        elegidos.append((mejor, ganancia))
        cubiertos |= alcance[mejor]
    return elegidos
