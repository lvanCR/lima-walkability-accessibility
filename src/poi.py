"""Deduplicación de POI (misma regla que `02b_poi_integracion`)."""
import unicodedata

import geopandas as gpd
import pandas as pd


def norm(s):
    if pd.isna(s):
        return None
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
    return " ".join(s.split()) or None


def _igual_o_vacio(a, b):
    return pd.isna(a) or pd.isna(b) or a == b


def deduplicar(g, dedup_m):
    """A: punto dentro de un polígono de la misma capa (mismo nombre o sin nombre);
    B: mismo nombre a menos de `dedup_m` m. Devuelve un punto representativo por POI."""
    g = g.copy()
    g["pt"] = g.geometry.representative_point()
    g["es_poligono"] = g.geom_type.str.contains("Polygon")
    g["nombre_norm"] = g["name"].map(norm)

    pol, pun = g[g["es_poligono"]], g[~g["es_poligono"]]
    dup_a = set()
    if len(pol) and len(pun):
        j = gpd.sjoin(gpd.GeoDataFrame(geometry=pun["pt"], crs=g.crs),
                      gpd.GeoDataFrame(geometry=pol.geometry, crs=g.crs), how="inner", predicate="within")
        for i_punto, i_pol in zip(j.index, j["index_right"]):
            if _igual_o_vacio(g.at[i_punto, "nombre_norm"], g.at[i_pol, "nombre_norm"]):
                dup_a.add(i_punto)
    resto = g.drop(index=list(dup_a)).sort_values("es_poligono", ascending=False)

    dup_b = set()
    for _, grp in resto[resto["nombre_norm"].notna()].groupby("nombre_norm"):
        guardados = []
        for i, fila in grp.iterrows():
            if any(fila["pt"].distance(q) <= dedup_m for q in guardados):
                dup_b.add(i)
            else:
                guardados.append(fila["pt"])
    final = resto.drop(index=list(dup_b))
    return final.set_geometry("pt").drop(columns="geometry").rename_geometry("geometry")
