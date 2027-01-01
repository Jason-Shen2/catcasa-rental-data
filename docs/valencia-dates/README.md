# Valencia en mayo con ocho noches de alojamiento provisional

[Español](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#es) · [Italiano](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#it) · [English](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#en) · [中文](https://jason-shen2.github.io/catcasa-rental-data/valencia-affitto-maggio.html#zh)

**Revisión del 1 de enero de 2027.** El ejercicio sustituye el antiguo calendario de precios por dos presupuestos ficticios. No representa una oferta, una tarifa del mercado o una regla general de prorrateo. Las cantidades del ejemplo proceden de CatCasa. Las páginas de la universidad solo sirven para comprobar el campus y el proceso de búsqueda.

## Una estancia del 4 de mayo al 1 de julio de 2027

- A comienza el 4 de mayo. Son 58 noches por 1.510 €. B empieza el día 12. Son 50 noches por 1.170 €. La salida del 1 de julio queda fuera de ambos recuentos. Pide que te confirmen las fechas y la estancia mínima antes de comparar.
- Puedes destinar 340 € a los ocho días que faltan. Si los gastos fijos del alojamiento provisional son 30 €, quedan 310 €. El límite por noche es 310 ÷ 8, o 38,75 €.
- A 36 € por noche, el coste total de B es 1.170 + 8 × 36 + 30 = 1.488 €. Ahorras 22 €. Si la tarifa sube a 38,76 €, A cuesta ocho céntimos menos.
- Con fianzas reembolsables de 600 € y 800 €, antes de recuperarlas habrás pagado 2.110 € y 2.288 €. Con B adelantas 178 € más. El cálculo supone una devolución íntegra y no estima el calendario de cobros.

## Tablas y límites

[Fechas para confirmar](minimum.csv) · [Presupuestos](rent.csv) · [Once tarifas](moves.csv)

Las rutas de los CSV se conservan. La nueva columna `basis` identifica `fictional_example_v2`. La primera tabla recoge las noches que se quieren contratar y una pregunta sobre la estancia mínima. No contiene mínimos de un proveedor. Al cambiar cualquier fecha pide presupuestos nuevos. La calculadora cuenta las noches en días de calendario. Calcula en céntimos y redondea el límite hacia abajo. Cuando B cuesta más incluso si el precio por noche es cero, no hay límite viable.

En tu descarga, `gap` indica el coste de A menos el de B. `cap` indica el máximo por noche o `not_feasible`. Los cambios se etiquetan con `user_scenario_v2` y permanecen en el dispositivo. Los enlaces antiguos abren el idioma correspondiente y el nuevo ejemplo. Ningún importe antiguo se aplica a los nuevos presupuestos.

[UPV para estudiantes de intercambio](https://www.upv.es/entidades/OPII/infoweb/pi/info/1213255normalc.html) · [Servicio de alojamiento](https://www.upv.es/perfiles/estudiante/alojamientos/) · [Cálculo](../../quote_cases.py) · [Comprobación](../../verify_valencia.py) · [Pruebas de interacción](../../verify_valencia.cjs)
