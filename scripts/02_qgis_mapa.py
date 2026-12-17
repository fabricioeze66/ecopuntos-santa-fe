# -*- coding: utf-8 -*-
"""PARALELO SUR #05 · Ecopuntos de Santa Fe. Simboliza en QGIS los hexágonos de población según la
distancia al ecopunto más cercano, el agua y el límite del municipio, y renderiza capas transparentes
para el diseño en Inkscape. Correr en la consola de Python de QGIS."""
import os, json
from qgis.core import (QgsProject, QgsVectorLayer, QgsFillSymbol, QgsCategorizedSymbolRenderer, QgsRendererCategory,
    QgsSingleSymbolRenderer, QgsMapSettings, QgsMapRendererParallelJob, QgsRectangle, QgsCoordinateReferenceSystem)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor

B = r'C:\Users\pc\geopython\ecopuntos-santa-fe'                 # carpeta del repositorio
D = os.path.join(B, 'datos'); OUT = os.path.join(B, 'capas'); os.makedirs(OUT, exist_ok=True)
CRS = QgsCoordinateReferenceSystem('EPSG:5347')                 # POSGAR 2007 / Argentina faja 5
COLORES = {1: '#F2B705', 2: '#CDBB86', 3: '#7D776C', 4: '#2A2826'}
NOMBRES = {1: 'menos de 800 m', 2: '800 m a 1,5 km', 3: '1,5 a 2,5 km', 4: 'más de 2,5 km'}

# 1) hexágonos de población: color según la distancia al ecopunto más cercano
hx = QgsVectorLayer(os.path.join(D, 'hexagonos_distancia.geojson'), 'Distancia al ecopunto', 'ogr')
cats = []
for k, col in COLORES.items():
    s = QgsFillSymbol.createSimple({'color': col, 'outline_color': '237,230,214,255', 'outline_width': '0.12'})
    cats.append(QgsRendererCategory(k, s, NOMBRES[k]))
hx.setRenderer(QgsCategorizedSymbolRenderer('clase', cats))

# 2) agua (Área I de la Ley 11.730)
agua = QgsVectorLayer(os.path.join(D, 'agua.geojson'), 'Agua', 'ogr')
agua.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color': '169,189,187,255', 'outline_style': 'no'})))

# 3) límite del municipio, línea punteada
mun = QgsVectorLayer(os.path.join(D, 'municipio.geojson'), 'Municipio de Santa Fe', 'ogr')
mun.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'style': 'no', 'outline_color': '20,20,20,255', 'outline_width': '0.45', 'outline_style': 'dash'})))

pr = QgsProject(); pr.setCrs(CRS)        # proyecto aparte, no toca el proyecto abierto
for l in (agua, hx, mun): pr.addMapLayer(l)
pr.write(os.path.join(B, 'ecopuntos_santa_fe.qgz'))

EXT = QgsRectangle(5426000, 6488500, 5450000, 6509500)
W, H = 2000, round(2000 * EXT.height() / EXT.width())
def render(capas, nombre, fondo=QColor(0, 0, 0, 0)):
    ms = QgsMapSettings(); ms.setLayers(capas); ms.setDestinationCrs(CRS); ms.setOutputSize(QSize(W, H))
    ms.setOutputDpi(300); ms.setBackgroundColor(fondo); ms.setExtent(EXT)
    j = QgsMapRendererParallelJob(ms); j.start(); j.waitForFinished(); j.renderedImage().save(os.path.join(OUT, nombre), 'PNG')
    v = ms.visibleExtent(); return {'xmin': v.xMinimum(), 'ymin': v.yMinimum(), 'xmax': v.xMaximum(), 'ymax': v.yMaximum(), 'w': W, 'h': H}
info = {'hexagonos': render([hx], 'hexagonos.png'), 'agua': render([agua], 'agua.png'), 'limite': render([mun], 'limite.png'), 'crs': 'EPSG:5347'}
render([mun, hx, agua], 'mapa_qgis.png', QColor('#EDE6D6'))
json.dump(info, open(os.path.join(OUT, 'extension.json'), 'w'), indent=1)
print('PARALELO SUR #05 · capas listas en', OUT)
