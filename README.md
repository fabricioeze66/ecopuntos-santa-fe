# ¿A cuánto queda el ecopunto? · Paralelo Sur #05

Mapa de la distancia en línea recta desde cada zona poblada de Santa Fe capital al ecopunto con atención más cercano. Carrusel de Instagram de [Paralelo Sur](https://www.instagram.com/paralelosur26/).

![Mapa](salidas/paralelosur_05_1_mapa.jpg)

## Resultados

| Distancia al ecopunto más cercano | Población |
|---|---|
| menos de 800 m, unos 10 minutos | 31 % |
| 800 m a 1,5 km | 34 % |
| 1,5 a 2,5 km | 18 % |
| más de 2,5 km | 16 % |

- En los 70 barrios populares del municipio, el 55 % de las familias vive a más de 1,5 km. En toda la ciudad es el 35 %.
- El ecopunto de Las Flores es el más cercano para el 30 % de la población.

## Datos

- **Ecopuntos**: `datos/ecopuntos.csv`. 8 salen del mapa municipal de ECO Puntos y 5 de notas de El Litoral (2023 a 2025), ubicados con OpenStreetMap. La columna `precision` dice cuáles son aproximados: El Pozo y Centenario están en el centro del barrio. No incluye las campanas verdes sin personal.
- **Población**: Kontur Population para Argentina (diciembre 2026), hexágonos H3 de unos 400 m, vía HDX.
- **Barrios populares**: RENABAP 2023.
- **Agua**: Área I de las áreas de riesgo hídrico de la Ley 11.730, vía IDESF.
- **Límite**: municipio de Santa Fe, OpenStreetMap.

## Cómo se hizo

1. `scripts/00_datos.py` baja el límite, la población, el RENABAP y arma la capa de agua.
2. `scripts/01_cobertura.py` mide la distancia desde el centro de cada hexágono y de cada barrio popular al ecopunto más cercano y escribe `datos/resumen.json`.
3. `scripts/02_qgis_mapa.py` se corre en la consola de Python de QGIS: simboliza los hexágonos y exporta las capas a `capas/`.
4. `scripts/03_carrusel.py` y `scripts/04_historia.py` arman los SVG en `diseno/`, con capas para editar en Inkscape. Los textos están convertidos a trazos.
5. Inkscape exporta los JPG a `salidas/`.

**Límites**: la distancia es en línea recta, por calle el camino es más largo. La población de Kontur es una estimación por hexágono, por eso se usan porcentajes.

## Licencia

Código MIT. Diseño y mapas CC BY 4.0, citando a Paralelo Sur.
