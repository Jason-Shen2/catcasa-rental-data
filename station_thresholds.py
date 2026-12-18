"""Compare Euclidean radius with reported walk times. No API, ads or private locations."""
import argparse
import csv
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HERE = ROOT / "docs" / "polimi-walk"
if not HERE.is_dir():
    HERE = ROOT.parent if (ROOT.parent / "station-metrics.csv").is_file() else ROOT
FILENAME = "station-thresholds.csv"


def load(file):
    with file.open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def measure(group, minutes, gate, station):
    # At the routing model's nominal 4.8 km/h, one minute corresponds to 80 metres.
    metres, seconds = minutes * 80, minutes * 60
    straight = {i for i, r in enumerate(group) if int(r["straight_metres"]) <= metres}
    on_path = {i for i, r in enumerate(group) if int(r["to_gate_metres"]) <= metres}
    inbound = {i for i, r in enumerate(group) if int(r["to_gate_seconds"]) <= seconds}
    outbound = {i for i, r in enumerate(group) if int(r["return_seconds"]) <= seconds}
    both = inbound & outbound
    values = [gate, station, minutes, metres, len(group), len(straight), len(on_path),
              len(inbound), len(outbound), len(both), len(straight - both), len(both - straight)]
    assert len(straight) - len(straight - both) + len(both - straight) == len(both)
    return values


def build():
    rows = load(HERE / "station-metrics.csv")
    ids = {(r["gate"], r["osm_node"]) for r in rows}
    keys = sorted({(r["gate"], r["station"]) for r in rows})
    assert len(ids) == len(rows) == 56 and len(keys) == 11
    assert len({n for g, n in ids}) == 26
    record = {}
    for minutes in range(5, 31):
        total = measure(rows, minutes, "all", "all")
        record["all","all",minutes] = total
        detail = []
        for gate, name in keys:
            grp = [r for r in rows if (r["gate"], r["station"]) == (gate, name)]
            result = measure(grp, minutes, gate, name)
            record[gate,name,minutes] = result
            detail.append(result)
        assert [sum(r[i] for r in detail) for i in range(4,12)] == total[4:]
    assert len(record) == 312
    for minute, counts in {5:(12,2),8:(26,20),10:(26,25),15:(41,27),20:(46,45),25:(56,46),30:(56,56)}.items():
        r = record["all","all",minute]
        assert (r[5],r[9]) == counts
    assert record["leonardo","piola",5][4:10] == [4,4,0,0,0,0]
    assert record["leonardo","lambrate",15][4:6] == [7,7]
    assert record["leonardo","lambrate",15][9] == 1
    return record


def generate():
    stream = io.StringIO(newline="")
    out = csv.writer(stream,lineterminator="\n")
    out.writerow(["gate","station","minutes_each_way","radius_metres","pairs","in_radius",
                  "to_gate_within_metres","to_gate_within_time","return_within_time",
                  "both_within_time","radius_only","time_only"])
    out.writerows(build().values())
    return stream.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true",help="Rebuild the comparison CSV")
    cli = parser.parse_args()
    path = HERE / FILENAME
    expected = generate().encode()
    if cli.write:
        path.write_bytes(expected)
    assert path.read_bytes() == expected
    print("Verified 312 rows from 56 public entrance and address pairs at 26 time limits.")
