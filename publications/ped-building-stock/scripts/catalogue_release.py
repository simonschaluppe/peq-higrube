"""Notebook 03, section 7. Publish the V7 catalogue without running the model."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import numpy as np
import pandas as pd
from benchmarks import weights
from stock_inputs import SIMULATION, PATHWAYS, BASE, PAPER
from stock_sensitivities import primary_balance

TABLES = PAPER / "results/tables"
CASES = {BASE: "Reference", **PATHWAYS}
DIMS = ["geometry", "envelope", "heat_supply", "roof_pv", "control", "weather", "thermal_mass"]
EXAMPLE = "MFH_4G|Neu_20cm|WP_Luft|PV90|noFlex|Wien|mittel"


def catalogue():
    cols = ["scenario_name", "NFA_total", "UED_heating", "EUI_el_total", "EUIev_el",
            "PV_total", "PEI_saldo_project", "EUIh_district_heating", "EUIdhw_district_heating"]
    raw = pd.read_parquet(SIMULATION, columns=cols).set_index("scenario_name")
    raw.index = raw.index.str.replace(" ", "", regex=False)
    assert raw.index.is_unique and len(raw) == 43200 and raw.notna().all().all()
    raw = raw.sort_index()
    keys = raw.index.to_series().str.split("|", regex=False, expand=True)
    keys.columns = DIMS
    assert keys.nunique().tolist() == [10, 9, 10, 4, 2, 2, 3]
    assert keys.apply(lambda row: "|".join(row), axis=1).eq(raw.index).all()
    keys["model_nfa_m2"] = raw.NFA_total
    keys["space_heat"] = raw.UED_heating
    keys["electricity"] = raw.EUI_el_total - raw.EUIev_el
    keys["roof_generation"] = raw.PV_total
    keys["electricity_balance"] = keys.roof_generation - keys.electricity
    keys["primary_raw"] = raw.PEI_saldo_project
    keys["district_dhw"] = raw.EUIdhw_district_heating
    keys["primary_balance"] = primary_balance(raw)
    for name in ("electricity", "primary"):
        keys[name+"_positive"] = (keys[name+"_balance"] > 0).astype(int)
    changed = (keys.primary_raw > 0) != (keys.primary_balance > 0)
    assert changed.sum() == 41 and keys.loc[changed, "heat_supply"].eq("FW_erneu").all()
    assert [keys.electricity_positive.sum(), keys.primary_positive.sum()] == [19249, 9272]
    return keys


def summarise(df):
    ref = pd.read_csv(TABLES/"stock_v7.csv").set_index("scenario")
    all_weights, by_type = {}, []
    for case, label in CASES.items():
        w = weights(case)
        assert w.index.isin(df.index).all() and len(w) == ref.at[case, "occupied"]
        w = w.reindex(df.index, fill_value=0.)
        all_weights[label] = w
        np.testing.assert_allclose(w.sum()/1e6, ref.at[case, "nfa_million_m2"])
        g = df.geometry
        area = w.groupby(g).sum()
        data = pd.DataFrame({"nfa_m2": area, "occupied": w.gt(0).groupby(g).sum()})
        for name in ("electricity", "primary"):
            rate = df[name+"_balance"]
            pct = df[name+"_positive"]*100
            np.testing.assert_allclose(w@rate/1e9, ref.at[case, name+"_balance_TWh_a"], atol=1e-8)
            np.testing.assert_allclose(w@pct/w.sum(), ref.at[case, "positive_"+name+"_area_pct"])
            data[name+"_positive_area_pct"] = (w*pct).groupby(g).sum()/area.where(area > 0)
        data["stock"] = label
        by_type.append(data)
        assert w[(df.primary_positive == 1) & (df.electricity_positive == 0)].sum() == 0
    return pd.DataFrame(all_weights), pd.concat(by_type).reset_index()


def export():
    df = catalogue()
    areas, by_type = summarise(df)
    by_type.to_csv(TABLES/"catalogue_area_v7.csv", index=False, lineterminator="\n")
    release = TABLES/"PED-catalogue-v7.zip"
    code = Path(__file__).with_name("read_catalogue.py").read_text(encoding="utf-8")
    documentation = (PAPER/"inputs/catalogue-guide.md").read_text(encoding="utf-8")
    items = {
        "configurations.csv": df.to_csv(lineterminator="\n"),
        "weights_m2.csv": areas.to_csv(lineterminator="\n"),
        "areas_by_type.csv": by_type.to_csv(index=False, lineterminator="\n"),
        "stock_totals.csv": (TABLES/"stock_v7.csv").read_text(encoding="utf-8"),
        "read_catalogue.py": code, "README.md": documentation,
    }
    with ZipFile(release, "w") as archive:
        for name, value in items.items():
            entry = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, value, compress_type=ZIP_DEFLATED, compresslevel=9)
    print(release.name, release.stat().st_size, "bytes")
    return df, by_type


if __name__ == "__main__":
    export()
