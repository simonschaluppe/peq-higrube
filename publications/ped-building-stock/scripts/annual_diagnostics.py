"""Notebook 02 §9. Annual contrasts from archived outputs, without new stock runs."""
from zipfile import ZipFile

import numpy as np
import pandas as pd

from stock_inputs import PAPER, SIMULATION

TABLES = PAPER / "results/tables"


def classification(tables=TABLES):
    """Classify individual configurations or the weighted mean of each geometry."""
    with ZipFile(tables / "PED-catalogue-v7.zip") as archive:
        rows, weights, totals = [pd.read_csv(archive.open(f)) for f in
                                 ("configurations.csv", "weights_m2.csv", "stock_totals.csv")]
    x = rows.merge(weights, on="scenario_name", validate="one_to_one")
    assert len(x) == len(weights) == len(rows) == 43200
    output = []
    for stock in weights.columns[1:]:
        a = x[stock]
        group_area = a.groupby(x.geometry).sum()
        rec = totals.set_index("pathway").loc["2024" if stock == "Reference" else stock]
        for kind in ("electricity", "primary"):
            b = x[kind + "_balance"]
            net = (a*b).groupby(x.geometry).sum()
            before = 100*a[b > 0].sum()/a.sum()
            after = 100*group_area[net > 0].sum()/a.sum()
            np.testing.assert_allclose(before, rec["positive_" + kind + "_area_pct"], atol=1e-5)
            np.testing.assert_allclose(net.sum()/1e9, rec[kind + "_balance_TWh_a"], atol=1e-5)
            output.append([stock, kind, before, after, after-before, net.sum()/1e9])
    return pd.DataFrame(output, columns=["stock", "indicator", "configuration_pct",
                                         "geometry_mean_pct", "change_pp", "net_TWh_a"])


def annual_yield(tables=TABLES):
    """Scale generation only in the PV30 experiment, keeping each mapping's demand."""
    raw = pd.read_csv(tables / "detached_mapping.csv")
    v = raw.pivot(index="stock", columns="mapping",
                  values=["PV30_gap_TWh", "difference_pp", "demand_TWh"])
    assert len(v) == 48 and not v.isna().any().any()
    bal, gain, demand = v.PV30_gap_TWh, v.difference_pp, v.demand_TWh
    assert (bal.Baseline < 0).all() and (bal.Split > 0).all()
    out = []
    for f in (.90, .95, 1., 1.05, 1.10):
        b = f*(bal+demand) - demand
        out.append([f, (b.Baseline > 0).sum(), (b.Split > 0).sum(),
                    ((b.Baseline < 0) & (b.Split > 0)).sum(), (b.Split-b.Baseline).median()])
    return pd.DataFrame(out, columns=["yield_factor", "positive_baseline", "positive_split",
                                      "deficit_to_surplus", "median_paired_change_TWh_a"])


def denominators(tables=TABLES):
    """Compare the same positive NFA against total NFA and equipped NFA."""
    a = pd.read_csv(tables / "geometry_priority.csv")
    a = a.loc[a.setting.eq("Transition") & a.strategy.isin(["Low-rise", "Tall"]),
              ["stock", "strategy", "positive_pct", "equipped_pct"]].copy()
    assert len(a) == 96 and (a.equipped_pct >= a.positive_pct).all()
    a["positive_among_equipped_pct"] = 100*a.positive_pct/a.equipped_pct
    return a


def sizes(tables=TABLES):
    """Stress the sizing mix and uptake bounds at 30 TWh in the reference mapping."""
    sim = pd.read_parquet(SIMULATION, columns=["scenario_name", "EUI_el_total", "EUIev_el",
                                                "EUI_plugAuxLight", "PV_total"])
    sim.index = sim.scenario_name.str.replace(" ", "", regex=False)
    observed = pd.read_csv(tables / "detached_mapping.csv").query("mapping == 'Baseline'")
    observed = observed.set_index("stock").difference_pp
    out = []
    raw = pd.read_parquet(tables / "matrix_nfa.parquet").filter(regex="_P00$")
    base = raw.groupby(raw.index.str.replace(r"\|PV\d+\|", "|PV0|", regex=True)).sum()
    m2 = base.to_numpy()
    heights = np.array([int(t[-2]) for t in base.index.str.split("|").str[0]])
    b = sim.loc[base.index]
    demand = (b.EUI_el_total-b.EUIev_el).to_numpy()
    plugs = b.EUI_plugAuxLight.to_numpy()
    cuts = (demand @ m2-30e9)/(plugs @ m2)
    load = demand[:, None]-plugs[:, None]*cuts
    assert (load > 0).all()
    np.testing.assert_allclose((load*m2).sum(0)/1e9, 30)
    pv = [sim.loc[base.index.str.replace("PV0", s), "PV_total"].to_numpy()
          for s in ("PV30", "PV70", "PV90")]

    def by_height(matrix):
        return np.stack([matrix[heights == i].sum(axis=0) for i in np.unique(heights)])

    def test(shares, lo, hi):
        g = by_height(sum(p[:, None]*w for p, w in zip(pv, shares))*m2)/1e9
        plus = by_height(sum((p[:, None] > load)*w for p, w in zip(pv, shares))*m2)
        u = 30/g.sum(axis=0)
        if (u > hi).all() or (u < lo).all():
            out.append([name, lo, hi, u.min()*100, u.max()*100, 0, np.nan, np.nan, np.nan])
            return
        assert ((u <= hi) & (u >= lo)).all()

        def rate(step):
            gg = g[::step]
            prior = gg.cumsum(0)-gg
            part = lo+np.clip((30-lo*gg.sum(0)-(hi-lo)*prior)/gg, 0, hi-lo)
            np.testing.assert_allclose((part*gg).sum(0), 30)
            return 100*(part*plus[::step]).sum(0)/m2.sum(0)
        delta = rate(-1)-rate(1)
        out.append([name, lo, hi, u.min()*100, u.max()*100, len(delta),
                    delta.min(), np.median(delta), delta.max()])
        return delta

    for name, mix in [("3/4/4", [3/11, 4/11, 4/11]), ("PV30", [1, 0, 0]),
                      ("PV70", [0, 1, 0]), ("PV90", [0, 0, 1])]:
        delta = test(mix, .25, .55)
        if name == "3/4/4":
            expected = observed.loc[base.columns.str[:-4]].to_numpy()
            np.testing.assert_allclose(delta, expected, atol=.001)
        test(mix, 0, 1)
    return pd.DataFrame(out, columns=["pv_mix", "lower_fraction", "upper_fraction",
                                      "uniform_min_pct", "uniform_max_pct", "feasible_sets",
                                      "min_pp", "median_pp", "max_pp"])
