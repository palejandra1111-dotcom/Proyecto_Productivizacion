# Resumen del modelo

ArtValue estima el precio final de subasta de una obra gráfica en euros a partir del artista, la técnica, la firma, el estado, el área y el año de creación.

## Datos y limpieza

Pasaron las validaciones los 25.408 registros originales. Conservamos las 3.223 filas iguales adicionales porque pueden representar ventas distintas. Conservamos también los precios extremos dentro del rango publicado. Se agregó `artwork_id` para consultas y se conservaron los códigos de categoría. El ID queda fuera del modelo.

## Mini EDA

- La mediana es de 99 EUR y el 75 % de las ventas cuesta como máximo 200 EUR.
- La técnica 3 reúne 17.713 ventas y tiene una mediana de 95 EUR. La técnica 4 tiene una mediana de 201,50 EUR en 166 ventas.
- El área y el precio tienen una relación positiva débil, con una correlación de Spearman de 0,23.
- El artista 354 es el más frecuente, con 2.160 ventas de un total de 25.408.

## Comparación

Promedios de cuatro particiones de validación cruzada sobre las 20.060 filas de entrenamiento. Se agruparon perfiles de obra idénticos para mantenerlos juntos tanto en validación como en la división inicial. El test quedó reservado para el modelo elegido y contiene 5.348 filas (21,05 %).

| Modelo | MAE (EUR) | RMSE (EUR) | R² | MAE train (EUR) | Desv. MAE validación (EUR) |
|---|---:|---:|---:|---:|---:|
| Dummy | 178,38 | 521,97 | −0,066 | 178,37 | 7,59 |
| Regresión lineal | 198,22 | 430,06 | 0,276 | 181,36 | 4,00 |
| Random Forest | 158,18 | 404,45 | 0,357 | 128,71 | 8,04 |
| CatBoost | 145,67 | 393,85 | 0,392 | 115,13 | 7,77 |

## Selección y prueba final

Elegimos CatBoost. Su MAE de validación fue 12,51 EUR menor que el de Random Forest, una reducción de cerca del 8 %. El archivo pesa 339,1 KiB y tardó en promedio 0,29 ms por fila en 50 predicciones locales, sin incluir la carga del archivo ni una llamada HTTP. Requiere CatBoost para cargarlo y admite las seis entradas directas en un DataFrame.

En test, el MAE fue **130,87 EUR**, el RMSE **390,16 EUR** y el R² **0,401**. El MAE de entrenamiento en validación cruzada fue de 115,13 EUR frente a 145,67 EUR en validación, así que el modelo ajusta mejor las filas con las que aprende. Para la fila de prueba elegida, el precio real fue 150 EUR y el predicho 156,86 EUR. La predicción coincidió antes y después de exportar.

## Limitaciones

En las 190 ventas de 1.000 EUR o más del test, el modelo subestimó el precio por 1.018,46 EUR en promedio. En las 25 ventas de artistas ausentes de train, el MAE fue de 220,10 EUR. Esa muestra es pequeña. Los códigos se usan sin equivalencias de nombres verificadas, y la falta de fechas de venta impide medir el desempeño en subastas posteriores.
