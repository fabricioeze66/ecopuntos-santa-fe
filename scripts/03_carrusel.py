"""PARALELO SUR #05 · ¿A cuánto queda el ecopunto? · carrusel de Instagram en tres placas de 1080 x 1350.
Placa 1: el mapa. Placa 2: los números. Placa 3: dónde están y qué reciben. SVG con capas para Inkscape."""
import sys, json
import numpy as np, pandas as pd
from pyproj import Transformer
sys.path.insert(0, 'scripts')
from comun import *
from texto_svg import ancho

W, H = 1080, 1350; N = 3
CLASES = [('#F2B705', 'menos de 800 m', 'unos 10 minutos'), ('#CDBB86', '800 m a 1,5 km', 'hasta 20 minutos'),
          ('#7D776C', '1,5 a 2,5 km', 'hasta media hora'), ('#2A2826', 'más de 2,5 km', 'más de media hora')]
E = json.load(open('capas/extension.json'))['hexagonos']
tr = Transformer.from_crs(4326, 5347, always_xy=True)
res = json.load(open('datos/resumen.json'))
eco = pd.read_csv('datos/ecopuntos.csv')
pc = res['por_clase']; pp = list(pc.values())

def cabecera(o, kicker, n):
    o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">')
    o.append(T(kicker, 42, 60, 19, CP, TINTA, track=0.5))
    o.append(f'<image x="{W-40-250}" y="30" width="250" height="48" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/>')
    o.append(T(f'{n}/{N}', W - 42, 1322, 19, CP, TINTA, 'end', track=1))
    o.append('</g>')
def titulo(o, partes, s=96, y0=104):
    """partes: lista de (texto, resaltado). Devuelve la línea de base."""
    yt = y0 + s * 0.80; x = 40
    o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
    for t, res_ in partes:
        w = ancho(t, s, AN)
        if res_: o.append(f'<rect x="{x - 10:.1f}" y="{yt - s*0.80 - 8:.1f}" width="{w + 20:.1f}" height="{s*0.80 + 16:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
        x += w
    o.append('<g filter="url(#desgaste)">' + T(''.join(p for p, _ in partes), 40, yt, s, AN, TINTA) + '</g></g>')
    return yt
def sigue(o, txt, y=1322):
    o.append(T(txt, 40, y, 19, FM, TINTA) + f'<path d="M{40 + ancho(txt, 19, FM) + 14:.1f},{y-6} h34 m-12,-9 l12,9 l-12,9" fill="none" stroke="{TINTA}" stroke-width="3"/>')

# =================================================================== PLACA 1: EL MAPA
o = inicio(W, H, 71)
cabecera(o, 'PARALELO SUR #05  ·  SANTA FE CAPITAL  ·  INFORME SOCIAL', 1)
titulo(o, [('¿A CUÁNTO QUEDA EL ', False), ('ECOPUNTO', True), ('?', False)], s=84)
o.append(T('El color dice a qué distancia queda el ecopunto más cercano.', 40, 222, 24, FM, TINTA))
MX, MY, MW = 40, 244, 1000; MH = MW * E['h'] / E['w']
def P(x, y): return MX + (x - E['xmin']) / (E['xmax'] - E['xmin']) * MW, MY + (E['ymax'] - y) / (E['ymax'] - E['ymin']) * MH
def G(lon, lat): return P(*tr.transform(lon, lat))
o.append('<g inkscape:groupmode="layer" inkscape:label="Mapa (QGIS)">')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/agua.png")}" filter="url(#desgaste_suave)"/>')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/hexagonos.png")}"/>')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/limite.png")}"/>')
o.append(f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH:.1f}" fill="none" stroke="{TINTA}" stroke-width="3"/>')
o.append('</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Rótulos">')
for t, lon, lat, sz, rot in (('LAGUNA SETÚBAL', -60.628, -31.590, 19, -40), ('RÍO SALADO', -60.737, -31.700, 19, -62),
                             ('RIACHO SANTA FE', -60.655, -31.668, 18, -12)):
    x, y = G(lon, lat); o.append(T(t, x, y, sz, CP, TINTA, 'middle', track=2, halo=PAPEL, rot=rot))
for t, lon, lat in (('COLASTINÉ', -60.600, -31.645), ('ALTO VERDE', -60.672, -31.661)):
    x, y = G(lon, lat); o.append(T(t, x, y, 21, CP, TINTA, 'middle', track=1, halo=PAPEL))
o.append('</g>')
DESPL = {13: (-40, 34)}  # Centenario queda pegado a Plazoleta Alemania
o.append('<g inkscape:groupmode="layer" inkscape:label="Ecopuntos">')
for _, e in eco.iterrows():
    x0, y0 = G(e.lon, e.lat); aprox = e.precision.startswith('aproximada')
    dx, dy = DESPL.get(e.id, (0, 0)); x, y = x0 + dx, y0 + dy
    if dx or dy: o.append(f'<path d="M{x0:.1f},{y0:.1f} L{x:.1f},{y:.1f}" stroke="{TINTA}" stroke-width="2.5"/><circle cx="{x0:.1f}" cy="{y0:.1f}" r="5" fill="{TINTA}"/>')
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="{ROJO}" stroke="{PAPEL}" stroke-width="3.5"/>')
    if aprox: o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="none" stroke="{TINTA}" stroke-width="2.6" stroke-dasharray="6 4"/>')
    o.append(T(str(e.id), x, y + 7.5, 21, FM, CARTA, 'middle'))
o.append('</g>')
# leyenda debajo del mapa, en dos filas
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda">')
ly = MY + MH + 44
o.append(T('DISTANCIA AL MÁS CERCANO', 40, ly, 19, CP, TINTA, track=0.5))
x = 40
for c, t, _ in CLASES:
    o.append(hexa(x + 16, ly + 38, 16, c) + T(t, x + 42, ly + 46, 22, FM, TINTA)); x += 42 + ancho(t, 22, FM) + 40
y2 = ly + 96
o.append(f'<circle cx="56" cy="{y2-8}" r="15" fill="{ROJO}" stroke="{TINTA}" stroke-width="1.5"/>' + T('Ecopunto', 82, y2, 22, FM, TINTA))
o.append(f'<circle cx="236" cy="{y2-8}" r="15" fill="none" stroke="{TINTA}" stroke-width="2.4" stroke-dasharray="5 3"/>' + T('ubicación aproximada', 262, y2, 22, FM, TINTA))
km = 2000 / (E['xmax'] - E['xmin']) * MW; sx0 = 560
for i in range(4):
    o.append(f'<rect x="{sx0 + i*km/4:.1f}" y="{y2-12}" width="{km/4:.1f}" height="9" fill="{TINTA if i % 2 == 0 else CARTA}" stroke="{TINTA}" stroke-width="1.2"/>')
o.append(T('2 km, en línea recta', sx0 + km + 14, y2, 22, FM, TINTA))
o.append('</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Pie">')
sigue(o, 'Los números, en la siguiente')
o.append('</g></svg>')
open('diseno/paralelosur_05_1_mapa.svg', 'w').write('\n'.join(o))
print('placa 1: mapa hasta', round(MY + MH), '· leyenda hasta', round(y2), '· ancho fila', round(x))

# =================================================================== PLACA 2: LOS NÚMEROS
o = inicio(W, H, 83)
cabecera(o, 'PARALELO SUR #05  ·  ¿A CUÁNTO QUEDA EL ECOPUNTO?', 2)
yt = titulo(o, [('LOS NÚMEROS', False)], s=96)
txt, y = parrafo(f'Santa Fe capital tiene {res["ecopuntos"]} ecopuntos con atención. Así se reparte la población según lo lejos que le queda el más cercano:', 40, yt + 50, 26, FM, TINTA, 1000, 33)
o.append(txt)
o.append('<g inkscape:groupmode="layer" inkscape:label="Barra">')
yb = y + 30; hb = 50; x = 40
for (c, t, _), v in zip(CLASES, pp):
    w = v['pct'] / 100 * 1000
    o.append(f'<rect x="{x:.1f}" y="{yb}" width="{w:.1f}" height="{hb}" fill="{c}" stroke="{TINTA}" stroke-width="2.5"/>')
    o.append(T(f'{round(v["pct"])} %', x + w / 2, yb + 35, 26, CP, TINTA if c in ('#F2B705', '#CDBB86') else CARTA, 'middle'))
    o.append(T(t, x + w / 2, yb + hb + 30, 19, FM, TINTA, 'middle'))
    x += w
o.append('</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Cifras">')
def bloque(y, rotulo, cifra, texto, color, resalte, sc=112):
    g = [f'<rect x="40" y="{y}" width="1000" height="5" fill="{TINTA}"/>']
    if color: g.append(hexa(54, y + 30, 13, color))
    g.append(T(rotulo, 80 if color else 40, y + 39, 24, ST, TINTA, track=1))
    yc = y + 54 + sc * 0.80
    if resalte:
        wc = ancho(cifra, sc, AN)
        g.append(f'<rect x="34" y="{yc - sc*0.80 - 8:.1f}" width="{wc + 16:.1f}" height="{sc*0.80 + 16:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
    g.append('<g filter="url(#desgaste_suave)">' + T(cifra, 40, yc, sc, AN, TINTA) + '</g>')
    xt = 40 + ancho(cifra, sc, AN) + 36
    txt, yf = parrafo(texto, xt, yc - sc * 0.80 + 26, 27, FM, TINTA, 1040 - xt, 35)
    g.append(txt)
    return ''.join(g), max(yc, yf)
cerca = pp[0]['pct']; lejos = pp[3]['personas']; bp = res['barrios_populares']
pct_bp = round(bp['familias_a_mas_de_1500m'] / bp['familias'] * 100); pct_gen = round(pp[2]['pct'] + pp[3]['pct'])
y = yb + hb + 70
lf = res['personas_por_ecopunto']['Las Flores']; pct_lf = lf / res['poblacion'] * 100
g, y = bloque(y, 'A MENOS DE 10 MINUTOS', f'{round(cerca)} %', 'de la población tiene un ecopunto a menos de 800 metros, sobre todo en el centro y el norte de la ciudad.', CLASES[0][0], True); o.append(g)
g, y = bloque(y + 38, 'A MÁS DE MEDIA HORA', '1 DE CADA 6', 'vecinos vive a más de 2,5 km. Pasa en los bordes: el oeste, el norte y la costa.', CLASES[3][0], False); o.append(g)
g, y = bloque(y + 38, 'BARRIOS POPULARES', f'{pct_bp} %', f'de las familias de los {bp["barrios"]} barrios populares vive a más de 1,5 km. En toda la ciudad es el {pct_gen} %.', None, False); o.append(g)
g, y = bloque(y + 38, 'EL MÁS CARGADO', f'{round(pct_lf)} %', 'de la población tiene como más cercano el de Las Flores. Es el que está más al norte de la ciudad.', None, False); o.append(g)
o.append('</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Pie">')
txt, yy = parrafo('Distancias en línea recta, desde el centro de cada hexágono de 400 m. Por calle, el camino es más largo.', 40, 1262, 19, FR, GRIS, 1000, 25)
o.append(txt); sigue(o, 'Dónde están y qué reciben')
o.append('</g></svg>')
open('diseno/paralelosur_05_2_numeros.svg', 'w').write('\n'.join(o))
print('placa 2: cifras hasta', round(y), '(pie en 1262)')

# =================================================================== PLACA 3: DÓNDE ESTÁN Y QUÉ RECIBEN
o = inicio(W, H, 97)
cabecera(o, 'PARALELO SUR #05  ·  ¿A CUÁNTO QUEDA EL ECOPUNTO?', 3)
yt = titulo(o, [('LOS 13 ', False), ('ECOPUNTOS', True)], s=96)
o.append(T('Lunes a domingo, de 9 a 19 h. Con personal que recibe y separa.', 40, yt + 50, 26, FM, TINTA))
o.append('<g inkscape:groupmode="layer" inkscape:label="Lista">')
y0 = yt + 104; lh = 62
for k, (_, e) in enumerate(eco.iterrows()):
    col = 0 if k < 7 else 1; fila = k if k < 7 else k - 7
    x = 40 + col * 520; y = y0 + fila * lh
    o.append(f'<circle cx="{x+20}" cy="{y+14}" r="19" fill="{ROJO}"/>' + T(str(e.id), x + 20, y + 22, 21, FM, CARTA, 'middle'))
    o.append(T(e.nombre + (' *' if e.precision.startswith('aproximada') else ''), x + 52, y + 13, 23, FM, TINTA))
    o.append(T(e.ubicacion, x + 52, y + 39, 19, FR, GRIS))
o.append('</g>')
y = y0 + 7 * lh + 18
o.append(T('* ubicación aproximada en el mapa', 560, y - lh + 22, 19, FR, GRIS))
o.append('<g inkscape:groupmode="layer" inkscape:label="Qué reciben">')
o.append(f'<rect x="40" y="{y}" width="1000" height="5" fill="{TINTA}"/>' + T('QUÉ PODÉS LLEVAR', 40, y + 42, 26, ST, TINTA, track=1))
items = [('Secos', 'papel, cartón, plástico, metal, vidrio y telgopor, limpios y secos'),
         ('Electrónicos', 'aparatos eléctricos y electrónicos que ya no usás'),
         ('Pilas', 'algunos días, según el ecopunto'),
         ('Aceite de cocina usado', 'desde diciembre de 2025')]
yy = y + 90
for t, d in items:
    o.append(hexa(56, yy - 8, 13, AMA) + T(t, 82, yy, 24, FM, TINTA))
    txt, yy = parrafo(d, 82, yy + 30, 21, FR, TINTA, 950, 27); o.append(txt); yy += 46
o.append(T('A cambio te dan plantines, semillas o chips de leña.', 40, yy + 4, 24, FM, TINTA))
o.append('</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Fuentes">')
txt, ye = parrafo('Fuentes: Municipalidad de Santa Fe, mapa de ECO Puntos y comunicados; El Litoral (2023 a 2025) · Población: Kontur Population (diciembre 2026), hexágonos de 400 m · Barrios populares: RENABAP 2023 · Agua: Áreas de riesgo hídrico, Ley 11.730 · Mapa: QGIS. Diseño: Inkscape. No incluye las campanas verdes sin personal.', 40, 1240, 18, FR, GRIS, 1000, 23)
o.append(txt + '</g></svg>')
open('diseno/paralelosur_05_3_ecopuntos.svg', 'w').write('\n'.join(o))
print('placa 3: lista hasta', round(y), '· qué reciben hasta', round(yy + 4), '· fuentes', 1240, '-', round(ye))
