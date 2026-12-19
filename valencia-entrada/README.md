# València · ¿Qué alquiler cabe en el presupuesto de cinco meses?

Una persona dispone de 3.000 € para cinco meses y 1.110 € al llegar. ¿Qué habitación puede pagar? En el ejemplo, **el tope efectivo es de 450 € al mes**. Tres de los ocho anuncios de habitación del catálogo consultado quedaban dentro de ese límite. Con 25 € más disponibles el primer día, entraban otros dos.

[13 límites de alquiler y dos totales](catalogo.csv) · [169 combinaciones de presupuesto y efectivo al entrar](ejemplos.csv) · [Cálculo sin conexión](calcular.py) · [Imagen para descargar](valencia-entrada.png)

![Con 1.060 o 1.085 euros al entrar no encajaba ningún anuncio. Con 1.110 euros encajaban tres. Con 1.135 o 1.160 euros encajaban cinco.](valencia-entrada.png)

## Dos límites para la misma habitación

1. **Coste de la estancia.** El ejercicio reserva 60 € al mes para gastos y 200 € una sola vez para la mudanza. Quedan 2.500 € para el alquiler. Al dividir por cinco se obtienen 500 € al mes.
2. **Dinero disponible al entrar.** El primer día se pagan 60 € de gastos, 200 € de mudanza y un depósito de 400 €. De los 1.110 € disponibles quedan 450 € para el primer alquiler. Ese alquiler ya forma parte de los cinco pagos mensuales.
3. **Límite efectivo.** Se elige el menor de los dos importes. Con 1.135 € al entrar el segundo límite sube a 475 €. Con 1.160 € alcanza los 500 €. Por encima de esa cantidad, añadir dinero el primer día no aumenta el tope de alquiler mientras se mantenga el mismo presupuesto total.

El cálculo supone que se recupera el depósito íntegro al terminar la estancia. Si no se devuelve, la parte retenida se suma al coste. El dinero disponible el primer día forma parte de los fondos de la persona. No se añade al presupuesto como ingreso adicional. La simulación no comprueba si dispone de fondos suficientes en cada una de las fechas intermedias.

## Lo que se observó

El 19 de diciembre de 2026 a las 08.23 UTC, CatCasa consultó el contador público de su catálogo de larga estancia en València. Ocho de los quince anuncios estaban clasificados como habitación. Los importes de la simulación son ficticios. El depósito y los gastos no son condiciones observadas ni una estimación de lo que se paga habitualmente. No se comprobó la disponibilidad ni la aceptación de contratos de cinco meses.

El [catálogo en inglés](https://catcasa.io/en/valencia) cambia con el tiempo. La columna `url` de [catalogo.csv](catalogo.csv) permite repetir la consulta de cada filtro. Cada tope es inclusivo. Los recuentos se solapan, de modo que no se deben sumar. Solo se usan resultados agregados. Los ocho anuncios no son representativos del mercado local.

## Cómo repetir la prueba

Con Python 3, desde la raíz del repositorio, ejecutar `python3 valencia-entrada/calcular.py`. No se necesitan paquetes externos ni acceso a internet. El programa reconstruye [ejemplos.csv](ejemplos.csv) a partir de los recuentos guardados. Cruza trece presupuestos de estancia, de 2.500 a 4.000 € en pasos de 125 €, con trece saldos de entrada, de 1.060 a 1.360 € en pasos de 25 €.

Cada fila del archivo de ejemplos expresa todos los importes en euros. `tope_estancia` y `tope_entrada` son los límites mensuales de los dos cálculos anteriores. `tope_efectivo` es el menor de ambos. `anuncios` cuenta los anuncios dentro de ese límite y `muestra` es el total de habitaciones antes de aplicar el filtro.

**Cómo citar.** CatCasa, «València · ¿Qué alquiler cabe en el presupuesto de cinco meses?», 19 de diciembre de 2026. Ocho anuncios de habitación, catálogo de larga estancia. Escenarios ilustrativos.
