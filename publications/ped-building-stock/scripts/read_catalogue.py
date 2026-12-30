"""Unzip PED-catalogue-v7.zip and run python read_catalogue.py. Standard library only."""
import csv
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = "MFH_4G|Neu_20cm|WP_Luft|PV90|noFlex|Wien|mittel"


def read(name, key="scenario_name"):
    with (HERE/name).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    by_key = {row[key]: row for row in rows}
    assert len(by_key) == len(rows)
    return by_key


def main():
    rows, weights = read("configurations.csv"), read("weights_m2.csv")
    assert len(rows) == 43200 and rows.keys() == weights.keys()
    for r in rows.values():
        corrected = float(r["primary_raw"])
        if r["heat_supply"] == "FW_erneu":
            corrected -= (1.72 - .33)*float(r["district_dhw"])
        assert isclose(corrected, float(r["primary_balance"]), abs_tol=1e-10)
        for k in ("electricity", "primary"):
            assert int(r[k+"_positive"]) == int(float(r[k+"_balance"]) > 0)
    nfa = float(weights[KEY]["Main"])
    rate = float(rows[KEY]["electricity_balance"])
    print(f"{KEY}\n{nfa:,.1f} m² × {rate:.5f} kWh/m² = {nfa*rate/1e6:.4f} GWh/year")
    for case, target in read("stock_totals.csv", "pathway").items():
        name = "Reference" if case == "2024" else case
        w = {k: float(r[name]) for k, r in weights.items()}
        area = sum(w.values())
        assert isclose(area/1e6, float(target["nfa_million_m2"]))
        for carrier in ("electricity", "primary"):
            total = sum(w[k]*float(r[carrier+"_balance"]) for k, r in rows.items())/1e9
            share = 100*sum(w[k]*int(r[carrier+"_positive"]) for k, r in rows.items())/area
            assert isclose(total, float(target[carrier+"_balance_TWh_a"]), abs_tol=1e-7)
            assert isclose(share, float(target["positive_"+carrier+"_area_pct"]), abs_tol=1e-7)
            print(f"{name:18} {carrier:11} {total:+8.3f} TWh/year   {share:5.2f}% of NFA")
        ids = [k for k in rows if rows[k]["geometry"] == "MFH_4G"]
        share = 100*sum(w[k]*int(rows[k]["electricity_positive"]) for k in ids)/sum(w[k] for k in ids)
        print(f"  MFH_4G electricity surplus share within type: {share:.2f}%")


if __name__ == "__main__":
    main()
