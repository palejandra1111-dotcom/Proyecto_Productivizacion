# Fuente de datos

Patryk Mauer (2024). *Art auction result of prints*, versión 1.0, RepOD. Publicado el 5 de septiembre de 2024. [DOI 10.18150/AEQF8C](https://doi.org/10.18150/AEQF8C).

## Descarga y formato

Se descargó el archivo 47421 de RepOD en dos formatos. El [CSV original](https://repod.icm.edu.pl/api/access/datafile/47421?format=original) tiene separador coma y su MD5 es `ac73a868315d76c697b1b21bbf646e4f`, igual al de los metadatos de RepOD. La [versión tabular](https://repod.icm.edu.pl/api/access/datafile/47421) usa tabulaciones. Ambos archivos se guardaron tal como se descargaron. Pandas confirmó que las dos tablas contienen los mismos 25.408 registros y siete columnas.

## Variables

| Columna | Significado |
|---|---|
| ARTIST | Código de artista |
| TECHNIQUE | Código de técnica gráfica |
| SIGNATURE | Código del tipo de firma |
| CONDITION | Código del estado de conservación |
| TOTAL DIMENSIONS | Área en cm² |
| YEAR | Año de creación, a veces aproximado a partir del período |
| PRICE | Precio final de subasta en EUR |

RepOD identifica `PRICE` como precio final de subasta. El informe de los autores indica EUR y documenta el área en cm². La planilla de origen enumera por separado `PRICE` y `ESTIMATION`. La tabla codificada carece de información para distinguir comisiones, fechas de venta o lotes individuales. [RepOD](https://doi.org/10.18150/AEQF8C) · [Artículo, sección 2.3 y apéndice A](https://www.mdpi.com/2076-3417/14/23/11006).

## Códigos y alcance

En RepOD no figura una tabla de equivalencias para esta versión. El repositorio del autor incluye listas de orden para técnica, firma y estado, y un JSON con 210 artistas, frente a los 395 códigos de la tabla. El código público contiene más de un método de codificación y el orden de técnicas actual tiene 11 entradas frente a 10 códigos observados. Sin una correspondencia verificable para la versión publicada, el contrato de predicción usa directamente los códigos y evita asignarles nombres. [Código de codificación del autor](https://github.com/PatrykMauer/art-data-prep-pipeline/tree/main/src/data) · [Lista de artistas del autor](https://github.com/PatrykMauer/art-data-prep-pipeline/blob/main/artist_order.json).

El estudio aplica filtros previos por tipo de obra, dimensiones, año, precio y frecuencia del artista. La tabla incluye precios de 1 a 10.000 EUR y años de creación de 1900 a 2023. El archivo con fechas disponible en el depósito corresponde a la extracción de enero a mayo de 2024. La versión codificada carece de las fechas por fila.

## Licencia

La base se publica bajo Open Data Commons Open Database License 1.0 (ODbL). La licencia permite usar, modificar y compartir la base con atribución y conservación de avisos. Si se comparte públicamente el CSV procesado, debe mantenerse bajo ODbL. La publicación de resultados generados a partir de una base derivada requiere atribuir la fuente y atender las condiciones de acceso a esa base recogidas en las secciones 4.3 a 4.6. [Texto de ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
