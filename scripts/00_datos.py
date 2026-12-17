"""PARALELO SUR #05 · descarga los datos que usa el análisis y los deja en raw/ (fuera del repositorio).
- Límite del municipio de Santa Fe: OpenStreetMap, vía Nominatim.
- Población: Kontur Population para Argentina (HDX), hexágonos H3 de unos 400 m.
- Barrios populares: RENABAP (datos.gob.ar), lo mismo que en el #04.
- Agua: Área I de la Ley 11.730 (cauces y agua), del raster que se bajó en el #04 desde la IDESF.
Los 13 ecopuntos están escritos a mano en datos/ecopuntos.csv: 8 salen del mapa municipal de ECO Puntos
(Google My Maps) y 5 de notas de El Litoral, ubicados con OpenStreetMap (ver la columna precision)."""
import os, sys, gzip, json, shutil, urllib.request
import numpy as np, geopandas as gpd, rasterio
from rasterio import features
from shapely.geometry import shape, box
RAW = sys.argv[1] if len(sys.argv) > 1 else '../raw'
RIESGO = sys.argv[2] if len(sys.argv) > 2 else '../barrios-zonas-inundables/datos/riesgo_hidrico_ley11730_20m.tif'
os.makedirs(RAW, exist_ok=True); UA = {'User-Agent': 'paralelosur-mapa/1.0'}
def bajar(url, dest):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, open(dest, 'wb') as f: shutil.copyfileobj(r, f)

# 1) municipio
u = 'https://nominatim.openstreetmap.org/search?format=json&polygon_geojson=1&limit=5&countrycodes=ar&q=Santa%20Fe%20Capital%2C%20Departamento%20La%20Capital'
r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
m = [x for x in r if x['geojson']['type'] in ('Polygon', 'MultiPolygon')][0]
json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'nombre': m['display_name']}, 'geometry': m['geojson']}]},
          open('datos/municipio.geojson', 'w'))
# 2) Kontur: el recurso más nuevo del paquete de HDX
j = json.load(urllib.request.urlopen('https://data.humdata.org/api/3/action/package_show?id=kontur-population-argentina', timeout=60))
url = sorted(x['url'] for x in j['result']['resources'] if x['url'].endswith('.gpkg.gz'))[-1]
print('Kontur:', url); bajar(url, f'{RAW}/kontur.gpkg.gz')
with gzip.open(f'{RAW}/kontur.gpkg.gz') as a, open(f'{RAW}/kontur.gpkg', 'wb') as b: shutil.copyfileobj(a, b)
# 3) RENABAP
bajar('https://archivo.infraestructura.gob.ar/dataset/ssisu/20231205_info_publica.gpkg', f'{RAW}/renabap.gpkg')
# 4) agua: Área I de la Ley 11.730 vectorizada y simplificada
with rasterio.open(RIESGO) as rs:
    c = rs.read(1); msk = c == 1
    gs = [shape(g) for g, v in features.shapes(msk.astype('uint8'), mask=msk, transform=rs.transform)]
a = gpd.GeoDataFrame(geometry=gs, crs=5347).union_all().simplify(15).intersection(box(5424000, 6486000, 5452000, 6512000))
a = gpd.GeoDataFrame({'tipo': ['agua']}, geometry=[a], crs=5347).explode(index_parts=False)
a = a[(a.geom_type == 'Polygon') & (a.area > 20000)].dissolve(by='tipo').reset_index()
a.to_crs(4326).to_file('datos/agua.geojson', driver='GeoJSON')
print('listo')
