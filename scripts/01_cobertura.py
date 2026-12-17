"""PARALELO SUR #05 · ¿Qué tan lejos queda el ecopunto?
Distancia en línea recta desde cada hexágono poblado (Kontur, H3 de 400 m) al ecopunto más cercano,
dentro del municipio de Santa Fe. Usa: datos/ecopuntos.csv, datos/municipio.geojson, raw/kontur.gpkg,
y los barrios populares del RENABAP (raw/renabap.gpkg)."""
import sys, json
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
RAW = sys.argv[1] if len(sys.argv) > 1 else '../raw'
CRS = 5347
eco = pd.read_csv('datos/ecopuntos.csv')
eco = gpd.GeoDataFrame(eco, geometry=gpd.points_from_xy(eco.lon, eco.lat), crs=4326).to_crs(CRS)
mun = gpd.read_file('datos/municipio.geojson').to_crs(CRS)
hx = gpd.read_file(f'{RAW}/kontur.gpkg', bbox=tuple(mun.to_crs(3857).total_bounds)).to_crs(CRS)
hx = hx[hx.representative_point().within(mun.geometry.iloc[0])].copy()
hx = hx[hx.population > 0]
xy = np.c_[eco.geometry.x, eco.geometry.y]
c = hx.representative_point()
d, i = cKDTree(xy).query(np.c_[c.x, c.y])
hx['dist_m'] = d.round(); hx['ecopunto'] = eco.id.values[i]
bins = [0, 800, 1500, 2500, 1e9]; nom = ['menos de 800 m', '800 m a 1,5 km', '1,5 a 2,5 km', 'más de 2,5 km']
hx['clase'] = pd.cut(hx.dist_m, bins, labels=[1, 2, 3, 4], right=False).astype(int)
pob = hx.population.sum()
res = {'ecopuntos': int(len(eco)), 'poblacion': int(round(pob)),
       'por_clase': {nom[k - 1]: {'personas': int(round(hx.loc[hx.clase == k, 'population'].sum())),
                                  'pct': round(float(hx.loc[hx.clase == k, 'population'].sum() / pob * 100), 1)} for k in (1, 2, 3, 4)},
       'dist_mediana_m': int(np.median(np.repeat(hx.dist_m.values, np.maximum(1, hx.population.round().astype(int).values // 10)))),  # mediana ponderada por población
       'personas_por_ecopunto': {}}
carga = hx.groupby('ecopunto').population.sum().round().astype(int)
for _, e in eco.iterrows(): res['personas_por_ecopunto'][e.nombre] = int(carga.get(e.id, 0))
# barrios populares del RENABAP dentro del municipio
g = gpd.read_file(f'{RAW}/renabap.gpkg').to_crs(CRS)
g = g[g.representative_point().within(mun.geometry.iloc[0])].copy()
pg = g.representative_point(); dg, ig = cKDTree(xy).query(np.c_[pg.x, pg.y])
g['dist_m'] = dg.round()
fam = 'cantidad_familias_aproximada'
res['barrios_populares'] = {'barrios': int(len(g)), 'familias': int(g[fam].sum()),
                            'familias_a_mas_de_1500m': int(g.loc[g.dist_m >= 1500, fam].sum()),
                            'barrios_a_mas_de_1500m': int((g.dist_m >= 1500).sum()),
                            'dist_mediana_familias_m': int(np.median(np.repeat(g.dist_m.values, g[fam].astype(int).values)))}
hx[['h3', 'population', 'dist_m', 'ecopunto', 'clase', 'geometry']].to_crs(4326).to_file('datos/hexagonos_distancia.geojson', driver='GeoJSON')
eco.to_crs(4326).to_file('datos/ecopuntos.geojson', driver='GeoJSON')
g[['nombre_barrio', 'localidad', fam, 'dist_m', 'geometry']].to_crs(4326).to_file('datos/barrios_populares_santa_fe.geojson', driver='GeoJSON')
json.dump(res, open('datos/resumen.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
