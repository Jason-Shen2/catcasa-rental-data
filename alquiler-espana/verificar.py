"""Comprueba los recuentos de las tablas sin conexión. Python 3.9 o posterior."""

import csv
import itertools
from math import comb
from pathlib import Path

BASE = Path(__file__).resolve().parent


def filas(archivo):
    with (BASE / archivo).open(encoding="utf-8", newline="") as datos:
        lector = csv.reader(datos)
        next(lector)
        return [tuple(map(int, fila)) for fila in lector]


def comprobar_pisos():
    pisos = filas("pisos.csv")
    claves = {(p, r) for p, r, *_ in pisos}
    assert claves == set(itertools.product(range(1300, 2601, 50), range(0, 201, 50)))
    assert len(pisos) == len(claves) == 135
    por_alquiler = {}
    for presupuesto, reserva, alquiler, madrid, valencia, barcelona, total, fuera in pisos:
        assert 0 <= madrid <= 7 and 0 <= valencia <= 4 and 0 <= barcelona <= 6
        assert presupuesto - reserva == alquiler
        assert madrid + valencia + barcelona == total
        valores = (madrid, valencia, barcelona, total)
        assert por_alquiler.setdefault(alquiler, valores) == valores
    for p, r, a, *resto in pisos:
        assert por_alquiler[p][-1] - por_alquiler[a][-1] == resto[-1] >= 0
    serie = [por_alquiler[a] for a in sorted(por_alquiler)]
    for anterior, actual in zip(serie, serie[1:]):
        assert all(i <= j for i, j in zip(anterior, actual))
    assert por_alquiler[1500] == (3, 1, 1, 5)
    assert por_alquiler[1600] == (5, 1, 1, 7)
    assert por_alquiler[1700] == (5, 1, 1, 7)
    assert por_alquiler[1800] == (6, 2, 1, 9)
    print("135 escenarios de pisos comprobados.")


def comprobar_parejas():
    pares = filas("parejas-madrid.csv")
    topes = range(600, 1001, 25)
    casos = {(a, b): tuple(t) for a, b, *t in pares}
    assert len(pares) == len(casos) == 153
    assert set(casos) == set(itertools.combinations_with_replacement(topes, 2))
    for (a, b), (n, m, total, mismo, distintos) in casos.items():
        assert 0 <= n <= m <= 11
        assert casos[a, a][0] == n and casos[b, b][1] == m
        assert comb(n, 2) + n * (m - n) == total == comb(m, 2) - comb(m - n, 2)
        assert mismo >= 0 and distintos >= 0 and mismo + distintos == total
        for menor, mayor in [(a, b + 25), (a + 25, b)]:
            if (menor, mayor) in casos:
                futuro = casos[menor, mayor]
                assert all(x <= y for x, y in zip(casos[a, b], futuro))
    assert casos[700, 800] == (3, 6, 12, 9, 3)
    assert casos[750, 750] == (6, 6, 15, 10, 5)
    print("153 combinaciones de límites individuales comprobadas.")


if __name__ == "__main__":
    comprobar_pisos()
    comprobar_parejas()
