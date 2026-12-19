# Alquiler en España. Dos cuentas antes de buscar piso

**CatCasa · 19 de diciembre de 2026 · Madrid, Valencia y Barcelona**

[Resumen en una página](alquiler-espana-2026-12-19.pdf) · [Pisos enteros, 135 escenarios](pisos.csv) · [Dos habitaciones en Madrid, 153 combinaciones](parejas-madrid.csv) · [Comprobaciones en Python](verificar.py)

## ¿Cuántos pisos quedan al apartar 100 € al mes para suministros?

En la muestra de CatCasa, con un presupuesto mensual de **1.600 €** y sin apartar nada para gastos entraban siete anuncios. Si el hogar reservaba 100 € para suministros, el alquiler máximo bajaba a 1.500 € y quedaban cinco. Los dos anuncios que salían del presupuesto eran de Madrid.

| Presupuesto del hogar | Reserva | Tope de alquiler | Madrid (7) | Valencia (4) | Barcelona (6) | Total (17) |
|---|---:|---:|---:|---:|---:|---:|
| 1.600 € | 0 € | 1.600 € | 5 | 1 | 1 | 7 |
| 1.600 € | 100 € | 1.500 € | 3 | 1 | 1 | 5 |
| 1.800 € | 0 € | 1.800 € | 6 | 2 | 1 | 9 |
| 1.800 € | 100 € | 1.700 € | 5 | 1 | 1 | 7 |

Con **1.800 €** también quedan fuera dos anuncios al apartar 100 €, uno en Madrid y otro en Valencia. Barcelona mantiene un anuncio en las cuatro filas. Solo se observaron seis anuncios en esa ciudad.

El [archivo de pisos](pisos.csv) cruza 27 presupuestos mensuales, de 1.300 € a 2.600 € en pasos de 50 €, con cinco reservas de 0 € a 200 €. En cada fila se cuentan los alquileres anunciados **menores o iguales** al presupuesto menos la reserva. La última columna indica cuántos resultados se pierden frente a la misma búsqueda sin reserva.

La reserva es una hipótesis para probar el presupuesto. Conviene pedir por escrito los conceptos incluidos, el límite de consumo y las posibles regularizaciones antes de sumar gastos a un alquiler. Un piso que cabe en el presupuesto puede no tener los dormitorios necesarios.

## ¿Da igual cómo se repartan 1.500 € entre dos personas?

En el segundo cálculo, cada persona busca **una habitación anunciada por separado en Madrid**. Los dos límites suman lo mismo. Lo que varía es la cantidad de anuncios que puede asumir quien tiene menos margen.

| Límites individuales | Anuncios al alcance de cada persona | Pares distintos | En el mismo punto del mapa | En puntos distintos |
|---|---|---:|---:|---:|
| 750 € y 750 € | 6 y 6 | 15 | 10 | 5 |
| 700 € y 800 € | 3 y 6 | 12 | 9 | 3 |

Con 750 € cada una hay seis anuncios y 6 × 5 ÷ 2 = 15 pares. Con 700 € y 800 €, tres anuncios caben en el límite menor y seis en el mayor. Hay tres pares entre los primeros tres más 3 × 3 = 9 pares que combinan un anuncio de cada tramo. En total quedan doce.

En [la tabla de Madrid](parejas-madrid.csv), cada anuncio se distingue por su identificador. Para cada par de anuncios distintos se comprueba que el más barato quepa en el límite menor y el otro en el mayor. Si las dos asignaciones son posibles, se cuenta el par una sola vez. El archivo incluye los límites de 600 € a 1.000 € en pasos de 25 €.

**Un par es una combinación de anuncios.** La coincidencia de coordenadas no permite identificar una vivienda ni acreditar que haya dos habitaciones libres al mismo tiempo. Puede haber ubicaciones aproximadas, anuncios repetidos o contratos incompatibles. Si es imprescindible vivir en el mismo piso, hay que confirmar vivienda, fechas y condiciones con quien lo ofrece.

## Fuente y comprobación

La plataforma de búsqueda de alquileres [CatCasa](https://catcasa.io/en/about) consultó dos veces su catálogo público de larga estancia el 19 de diciembre de 2026, entre las 09:07:58 y las 09:08:56 UTC. Los identificadores, precios, tipos y puntos del mapa coincidieron en las dos consultas, hechas en orden inverso.

| Ciudad | Pisos enteros | Habitaciones | Estudios | Anuncios distintos |
|---|---:|---:|---:|---:|
| [Madrid](https://catcasa.io/en/madrid) | 7 | 11 | 3 | 21 |
| [Valencia](https://catcasa.io/en/valencia) | 4 | 8 | 3 | 15 |
| [Barcelona](https://catcasa.io/en/barcelona) | 6 | 0 | 0 | 6 |
| Total | 17 | 19 | 6 | 42 |

La muestra procede de un solo proveedor, Spacest. Los 17 pisos se usan en la primera cuenta y las 11 habitaciones de Madrid en la segunda. Los seis estudios y las ocho habitaciones de Valencia quedan fuera de ambas. Las cifras describen el catálogo observado. No permiten inferir precios representativos, disponibilidad real ni capacidad de los inmuebles. El catálogo actual puede cambiar.

Para comprobar los totales, los límites inclusivos, la progresión de los recuentos y la fórmula de las parejas, guarde los dos archivos CSV y el programa en una carpeta y ejecute `python3 verificar.py` sin conexión. El programa comprueba las tablas agregadas. No reconstruye las ubicaciones ni vuelve a consultar los anuncios.
