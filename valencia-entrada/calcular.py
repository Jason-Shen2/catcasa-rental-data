"""València, 19 de diciembre de 2026. Solo recuentos del catálogo, sin conexión."""
from csv import DictReader, writer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

directorio = Path(__file__).resolve().parent


def recuentos():
    with (directorio / "catalogo.csv").open(encoding="utf-8", newline="") as f:
        datos = list(DictReader(f))
    limites = {}
    totales = {}
    for fila in datos:
        url = urlsplit(fila["url"])
        assert url.netloc == "catcasa.io" and url.path == "/api/browse"
        q = parse_qs(url.query)
        assert q["term"] == ["long"] and q["city"] == ["valencia"] and q["view"] == ["count"]
        assert fila["fecha_utc"].startswith("2026-12-19T08:23:")
        tipo = "habitacion" if q.get("types") == ["room"] else "todos"
        assert tipo == fila["tipo"] and fila["moneda"] == "EUR"
        assert q.get("max", [""])[0] == fila["max_mes"]
        n = int(fila["anuncios"])
        if fila["max_mes"]:
            assert tipo == "habitacion"
            limites[int(fila["max_mes"])] = n
        else:
            totales[tipo] = n
    assert len(datos) == 15 and totales == {"todos": 15, "habitacion": 8}
    assert sorted(limites) == list(range(400, 701, 25))
    assert [limites[k] for k in sorted(limites)] == [0, 0, 3, 5, 5, 5, 5, 6, 6, 6, 7, 8, 8]
    return limites, totales["habitacion"]


def ejemplo(presupuesto, disponible, limites, muestra):
    meses, gastos, mudanza, deposito = 5, 60, 200, 400
    neto = presupuesto - mudanza - meses * gastos
    assert neto % meses == 0
    por_estancia = neto // meses
    por_entrada = disponible - gastos - mudanza - deposito
    tope = min(por_estancia, por_entrada)
    # Comprobación independiente con el coste completo de cada opción.
    admisibles = [r for r in limites
                  if (r + gastos) * meses + mudanza <= presupuesto
                  and r + gastos + mudanza + deposito <= disponible]
    assert tope == max(admisibles)
    return (presupuesto, disponible, meses, gastos, mudanza, deposito, por_estancia,
            por_entrada, tope, limites[tope], muestra)


if __name__ == "__main__":
    limites, muestra = recuentos()
    filas = [ejemplo(p, d, limites, muestra) for p in range(2500, 4001, 125)
             for d in range(1060, 1361, 25)]
    assert len(filas) == 169
    assert [f[-2] for f in filas if f[0] == 3000][:5] == [0, 0, 3, 5, 5]
    with (directorio / "ejemplos.csv").open("w", encoding="utf-8", newline="") as f:
        salida = writer(f, lineterminator="\n")
        salida.writerow(["presupuesto", "disponible", "meses", "gastos_mes", "mudanza",
                         "deposito", "tope_estancia", "tope_entrada", "tope_efectivo",
                         "anuncios", "muestra"])
        salida.writerows(filas)
    print("169 escenarios comprobados, con 13 límites de alquiler distintos.")
