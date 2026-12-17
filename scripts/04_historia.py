"""PARALELO SUR #05 · historia de Instagram (1080 x 1920) para anunciar la publicación, SVG con capas para Inkscape.
La capa "GUÍA sticker" está oculta: marca dónde va la encuesta de Instagram."""
import sys, json
import pandas as pd
from pyproj import Transformer
sys.path.insert(0, 'scripts')
from comun import *
from texto_svg import ancho

W, H = 1080, 1920
E = json.load(open('capas/extension.json'))['hexagonos']; MW = 1000; MH = MW * E['h'] / E['w']
tr = Transformer.from_crs(4326, 5347, always_xy=True)
res = json.load(open('datos/resumen.json')); eco = pd.read_csv('datos/ecopuntos.csv')
cerca = round(res['por_clase']['menos de 800 m']['pct'])
def G(lon, lat):
    x, y = tr.transform(lon, lat)
    return (x - E['xmin']) / (E['xmax'] - E['xmin']) * MW, (E['ymax'] - y) / (E['ymax'] - E['ymin']) * MH

o = inicio(W, H, 113)
o[0] = o[0].replace('</defs>', '<filter id="sombra" x="-10%" y="-10%" width="130%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dx="5" dy="10"/>'
                    '<feFlood flood-color="#000" flood-opacity="0.30"/><feComposite operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">')
o.append(f'<rect x="60" y="232" width="{W-120}" height="3" fill="{TINTA}"/>')
o.append(T('PARALELO SUR', 60, 214, 22, CP, ROJO, track=1) + T('NUEVO MAPA · #05', W - 60, 214, 22, CP, TINTA, 'end', track=1))
o.append('</g>')

o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
s = 132; y1 = 276 + s * 0.80; y2 = y1 + s * 0.80 + 24
o.append('<g filter="url(#desgaste)">' + T('¿TENÉS UN', 60, y1, s, AN, TINTA) + '</g>')
w = ancho('ECOPUNTO', s, AN)
o.append(f'<rect x="48" y="{y2 - s*0.80 - 12:.1f}" width="{w + 24:.1f}" height="{s*0.80 + 24:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('ECOPUNTO', 60, y2, s, AN, TINTA) + T('CERCA?', 60 + w + 40, y2, s, AN, TINTA) + '</g>')
o.append(T('Medimos a cuánto queda el más cercano en toda la ciudad.', 60, y2 + 58, 30, FM, TINTA))
o.append('</g>')

# tarjeta con el mapa recortado sobre la ciudad
cx0, cy0, cw, ch = 110, y2 + 104, 860, 560
vx, vy, vw, vh = 10, 90, 700, 700 * ch / cw
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Mapa"><g transform="rotate(-1.5 {cx0+cw/2} {cy0+ch/2})"><g filter="url(#sombra)"><rect x="{cx0-14}" y="{cy0-14}" width="{cw+28}" height="{ch+28}" fill="{CARTA}" stroke="{TINTA}" stroke-width="3"/></g>')
# recorte con clipPath y transform (Inkscape no recorta un <svg> anidado)
k = cw / vw
o.append(f'<clipPath id="recorte"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}"/></clipPath><g clip-path="url(#recorte)">'
         f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="{PAPEL}"/><g transform="translate({cx0 - vx*k:.2f} {cy0 - vy*k:.2f}) scale({k:.5f})">')
for c in ('agua', 'hexagonos', 'limite'):
    o.append(f'<image x="0" y="0" width="{MW}" height="{MH:.1f}" xlink:href="{b64("capas/" + c + ".png")}"/>')
for _, e in eco.iterrows():
    x, y = G(e.lon, e.lat)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{ROJO}" stroke="{PAPEL}" stroke-width="2.5"/>')
o.append('</g></g>')
o.append(f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="none" stroke="{TINTA}" stroke-width="3"/>')
# mini leyenda dentro de la tarjeta
lx, ly = cx0 + cw - 300, cy0 + ch - 150
o.append(f'<rect x="{lx}" y="{ly}" width="284" height="134" fill="{CARTA}" stroke="{TINTA}" stroke-width="2.5"/>')
for i, (c, t) in enumerate((('#F2B705', 'a menos de 10 min'), ('#2A2826', 'a más de media hora'))):
    o.append(hexa(lx + 30, ly + 34 + i * 40, 14, c) + T(t, lx + 54, ly + 42 + i * 40, 23, FM, TINTA))
o.append(f'<circle cx="{lx+30}" cy="{ly+114}" r="12" fill="{ROJO}" stroke="{TINTA}" stroke-width="1.5"/>' + T('ecopunto', lx + 54, ly + 122, 23, FM, TINTA))
o.append('</g></g>')
ty = cy0 + ch + 86
o.append('<g inkscape:groupmode="layer" inkscape:label="Dato">')
o.append(T(f'Solo el {cerca} % lo tiene a menos de 10 minutos.', W / 2, ty, 34, FM, TINTA, 'middle'))
o.append('</g>')
# encuesta
qy = ty + 40; sh = 180
o.append(f'<g inkscape:groupmode="layer" inkscape:label="GUÍA sticker (ocultar)" style="display:none" id="guia">'
         f'<rect x="190" y="{qy}" width="700" height="{sh}" rx="28" fill="#2F7DE1" fill-opacity="0.12" stroke="#2F7DE1" stroke-width="4" stroke-dasharray="16 10"/>'
         + T('ENCUESTA: SÍ, CERCA / NO, LEJOS', W / 2, qy + sh / 2 + 12, 30, CP, '#2F7DE1', 'middle') + '</g>')
o.append(T('VOTÁ', 110, qy + sh / 2 + 10, 24, CP, ROJO, 'middle', track=1) + T('VOTÁ', W - 110, qy + sh / 2 + 10, 24, CP, ROJO, 'middle', track=1))
o.append(T('El mapa completo, en el feed.', W / 2, qy + sh + 56, 32, FM, TINTA, 'middle'))
print('título hasta', round(y2 + 58), '· mapa', round(cy0), '-', round(cy0 + ch), '· encuesta', round(qy), '-', round(qy + sh), '· cierre', round(qy + sh + 56))
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Firma"><image x="{W/2-150:.0f}" y="1640" width="300" height="58" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/></g>')
svg = '\n'.join(o) + '</svg>'
open('diseno/historia_05_ecopuntos.svg', 'w').write(svg)
open('diseno/historia_05_ecopuntos_GUIA.svg', 'w').write(svg.replace('style="display:none" id="guia"', 'id="guia"'))
