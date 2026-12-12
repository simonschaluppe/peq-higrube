"""Build the common electricity ledger and paper figures from validated model runs."""
from matrix_runs import paper, tables, model, runtime
import sys
import pandas as pd

import matplotlib.pyplot as plt


rows = pd.read_csv(tables / "matrix_inputs.csv", sep=";")
records = []
energy_details = []
def add(family, case, demand, generation, **meta):
    records.append(dict(family=family, scenario=case, demand_TWh=demand,
                        rooftop_TWh=generation, balance_TWh=generation-demand, **meta))

def energy(case, target_area=None, expected_state=None):
    retry = runtime / "precision_retry/szenarien" / case / "Kennwerte.csv"
    source = retry if retry.exists() else model / "results/szenarien" / case / "Kennwerte.csv"
    data = pd.read_csv(source, sep=";")
    if expected_state is not None:
        assert data.Zustand_ID.eq(expected_state).all(), f"State mismatch in {case}"
    if target_area is not None:
        floor_area = data.loc[data.Bereich.eq("Gesamt") & data.Kennwert.eq("NGF") & data.Gruppe.eq("Fläche") & data.Status.eq("OK"), "Wert"].item()
        assert abs(floor_area-target_area) <= 1, f"Floor-area mismatch in {case}"
    values = data.loc[data.Bereich.eq("Gesamt") & data.Einheit.eq("GWh/a") & data.Status.eq("OK")]
    if expected_state is not None:
        energy_details.append(values[["Szenario_ID","Zustand_ID","Kennwert","Kategorie","Wert","Einheit"]])
    return tuple(values.loc[values.Kennwert.eq(k), "Wert"].item()/1000
                 for k in ["Strom-Bruttobedarf ohne Mobilität", "PV-Erzeugung"])

main = pd.read_csv(tables / "stock_sensitivities_2040.csv")
for row in main.itertuples():
    add("National pathway", row.scenario, row.electricity_TWh_a, row.pv_TWh_a)
for case in ["Paper_2040_AreaOnly", "Paper_2040_EnvelopeOnly"]:
    add("Area/envelope contrast", case, *energy(case))
for row in pd.read_csv(tables / "pv_heat_sensitivity.csv").itertuples():
    name = f"{row.pathway} / {row.pv_path} / DH {row.dense_target_pct:g} / HP {row.house_target_pct:g}"
    add("Cohort PV and heat supply", name, row.demand_TWh, row.pv_TWh)
flex = pd.read_csv(tables / "heavy_newbuild_hp_flex_v4.csv").set_index("participation_pct")
ref = main.set_index("scenario").loc["Transition_2040_v4_2_HighDH"]
for participation, delta in (flex.EUI_el_total_GWh_a-flex.loc[0,"EUI_el_total_GWh_a"]).items():
    add("Heat-pump operation", f"Participation {participation:g}%", ref.electricity_TWh_a+delta/1000, ref.pv_TWh_a)
status = pd.concat([pd.read_csv(runtime / case / "outcome.csv") for case in rows.ID if (runtime / case / "outcome.csv").exists()])
if "--preview" not in sys.argv and set(status.Szenario_ID) != set(rows.ID):
    raise ValueError("Incomplete matrix. Use --preview for an explicitly partial local review.")
status["Hinweis"] = status.Hinweis.str.replace(str(model), "<model>", regex=False)
status.to_csv(tables / "matrix_status.csv", index=False)
targets = rows.set_index("ID").Ziel_NGF_m2
verified = status.loc[status.Rekonstruktionsstatus.eq("MACHBAR") & status.Status.ne("FEHLER")]
for case, state_id in verified[["Szenario_ID","Zustand_ID"]].itertuples(index=False,name=None):
    _, area, demolition, untreated, envelope, supply, pv = case.split("_")
    anchor_controls = (untreated, envelope, supply) == ("U06", "S55", "V1")
    anchor_setting = (area, demolition, pv) == ("NGRP", "A020", "P00")
    near_anchor = sum([untreated != "U06", envelope != "S55", supply != "V1"]) == 1
    tier = "Core 21" if anchor_controls or (anchor_setting and near_anchor) else "Extended 123"
    add("National matrix", case, *energy(case, targets[case], state_id), tier=tier, area=area, demolition=demolition,
        untreated=untreated, envelope=envelope, supply=supply, pv=pv)
pd.concat(energy_details).to_csv(tables / "matrix_annual_energy.csv.gz", index=False,
                                 compression={"method":"gzip","mtime":0})
ledger = pd.DataFrame(records)
assert not ledger.duplicated(["family","scenario"]).any()
ledger.to_csv(tables / "electricity_ledger.csv", index=False)
benchmark_names = ["wem_2023", "wam_2023", "transition_2040", "wem_2025", "wam_2025"]
bench = pd.read_csv(model.parent / "outputs/konsolidierung/szenarienvergleich.csv").set_index("Szenario").loc[benchmark_names].reset_index()
comparison = ledger.merge(bench[["Szenario","Gebäudestrom","PV national"]], how="cross")
comparison["gross_demand_difference_TWh"] = comparison.demand_TWh-comparison["Gebäudestrom"]
comparison["remaining_national_PV_TWh"] = comparison["PV national"]-comparison.rooftop_TWh
assert len(comparison) == len(ledger) * 5 and comparison.remaining_national_PV_TWh.notna().all()
comparison.to_csv(tables / "electricity_benchmarks.csv", index=False)
matrix = ledger.loc[ledger.family.eq("National matrix")]
fig, axes = plt.subplots(2,3,figsize=(10,6),sharex=True,sharey=True,layout="constrained")
colors = {"V1":"#006c73","V2":"#c15e2c"}
for (area,demolition),ax in zip([(a,d) for a in ["NGRP","UBA"] for d in ["A020","A010","A005"]],axes.flat):
    panel = matrix[(matrix.area==area)&(matrix.demolition==demolition)]
    for row in panel.itertuples():
        x = ["P00","P15","P30"].index(row.pv)
        offset = (0.09 if row.supply=="V2" else -0.09)+(0.035 if row.untreated=="U06" else -0.035)
        ax.scatter(x+offset,row.balance_TWh,marker="o" if row.envelope=="S55" else "^",
                   edgecolors=colors[row.supply],facecolors=colors[row.supply] if row.untreated=="U06" else "none",s=27)
    ax.axhline(0,color="0.5",lw=.8)
    ax.set_title(f"{area} · demolition {int(demolition[1:])/100:g}%/yr")
    ax.set_xticks(range(3),["45%","60%","75%"])
    ax.grid(axis="y",alpha=.2)
fig.supxlabel("Floor area assigned to the no-PV configuration")
fig.supylabel("Rooftop PV minus building demand (TWh/year)")
fig.savefig(paper / "results/figures/matrix_balances.svg")
fig, ax = plt.subplots(figsize=(8,5),layout="constrained")
for family,group in ledger.groupby("family",sort=False):
    ax.scatter(group.demand_TWh,group.rooftop_TWh,s=24,alpha=.72,label=family)
# Label each benchmark explicitly on a second panel sharing the demand axis.
ax.set(xlabel="Gross building electricity demand (TWh/year)",ylabel="Building PV generation (TWh/year)")
ax.legend(fontsize=8, loc="best")
for demand in bench["Gebäudestrom"]:
    ax.axvline(demand,lw=.7,color="0.45",ls=":",zorder=0)
fig.savefig(paper / "results/figures/electricity_pathways.svg")
print(matrix.groupby("pv")[["balance_TWh","demand_TWh","rooftop_TWh"]].agg(["min","max"]))
print(matrix[matrix.scenario.eq("T2040_NGRP_A020_U06_S55_V1_P00")].to_string(index=False))
 
anchor_id = "T2040_NGRP_A020_U06_S55_V1_P00"
anchor = matrix.loc[matrix.scenario.eq(anchor_id)]
def span(values):
    digits = 3 if values.abs().max() < 0.1 else 1
    low, high = (f"{round(float(v), digits) + 0.0:.{digits}f}" for v in (values.min(), values.max()))
    return low if low == high else f"{low} to {high}"
summary = [
    "## 3.7 Electricity balances across national scenarios {#sec-electricity-matrix}",
    f"All {len(matrix)} reported combinations satisfy the model’s floor-area transition rules. Gross building electricity demand spans {span(matrix.demand_TWh)} TWh/year and rooftop generation spans {span(matrix.rooftop_TWh)} TWh/year.",
    "![Annual building electricity balance by stock area and demolition rate. Within each panel, colour identifies heat supply (teal V1, orange V2), shape identifies insulation mix (circle 50:50, triangle 80:20), and fill identifies untreated area (open 0%, filled 6.4%). Values above zero indicate an annual surplus.](results/figures/matrix_balances.svg){#fig-matrix-balances}",
]
if len(anchor):
    a = anchor.iloc[0]
    summary.append(f"With the larger stock, 0.20% annual demolition, 6.4% untreated area, a 50:50 insulation mix, V1 heat supply and 45% without PV, the matrix gives {a.demand_TWh:.2f} TWh/year of demand and {a.rooftop_TWh:.2f} TWh/year of generation. Its balance is {a.balance_TWh:+.2f} TWh/year, compared with {ref.electricity_balance_TWh_a:+.2f} in the original Transition pathway. These cases have the same aggregate area, heat and PV targets but different envelope allocations.")
summary.append("| Floor area without PV | Verified cases | Gross demand (TWh/year) | Rooftop PV (TWh/year) | Annual balance (TWh/year) |\n|---|---:|---:|---:|---:|\n" + "\n".join(f"| {label} | {len(g)} | {span(g.demand_TWh)} | {span(g.rooftop_TWh)} | {span(g.balance_TWh)} |" for pv,g in matrix.groupby("pv") for label in [{"P00":"45%","P15":"60%","P30":"75%"}[pv]]))
# Matched contrasts fix every factor except the one in the first column.
factors = ["area", "demolition", "untreated", "envelope", "supply", "pv"]
contrasts = []
for factor, base, alternative in [
    ("area","NGRP","UBA"), ("demolition","A020","A005"), ("untreated","U06","U00"),
    ("envelope","S55","S82"), ("supply","V1","V2"), ("pv","P00","P15"), ("pv","P00","P30")
]:
    keys = [k for k in factors if k != factor]
    paired = matrix[matrix[factor].eq(alternative)].merge(matrix[matrix[factor].eq(base)],on=keys,
                                                            suffixes=("_alt","_base"),validate="one_to_one")
    for record in paired.to_dict("records"):
        contrasts.append(dict(factor=factor, base=record["scenario_base"], alternative=record["scenario_alt"],
                              **{measure:record[measure+"_alt"]-record[measure+"_base"]
                                 for measure in ["demand_TWh","rooftop_TWh","balance_TWh"]}))
pairs = pd.DataFrame(contrasts)
pairs.to_csv(tables / "matrix_paired_contrasts.csv",index=False)
if len(pairs):
    labels = {"area":"Smaller stock area", "demolition":"Demolition 0.20% to 0.05%",
              "untreated":"Untreated share 6.4% to 0%", "envelope":"Insulation 50:50 to 80:20",
              "supply":"Heat supply V1 to V2", "P15":"No-PV area 45% to 60%", "P30":"No-PV area 45% to 75%"}
    groups = pairs.factor.where(pairs.factor.ne("pv"), pairs.alternative.str.rsplit("_",n=1).str[-1])
    changes = pairs.groupby(groups).balance_TWh.agg(["min","median","max"]).reindex(labels).dropna()
    fig, ax = plt.subplots(figsize=(8,3.8),layout="constrained")
    y = range(len(changes))
    ax.hlines(y, changes["min"], changes["max"], color="#347681", linewidth=3)
    ax.scatter(changes["median"], y, color="#15424b", s=32, zorder=3)
    ax.set_yticks(y,[labels[k] for k in changes.index])
    ax.axvline(0,color="0.5",lw=0.8)
    ax.grid(axis="x",alpha=.2)
    ax.set_xlabel("Change in annual building electricity balance (TWh/year)")
    fig.savefig(paper / "results/figures/matrix_contrasts.svg")
    summary.append("![Effect of changing one assumption at a time. Lines span the minimum and maximum across matched pairs and dots mark the median. Changes are relative to the first setting named; the smaller stock is compared with the larger.](results/figures/matrix_contrasts.svg){#fig-matrix-contrasts}")
    supply = pairs.loc[pairs.factor.eq("supply"), "balance_TWh"]
    pv_change = pairs.loc[pairs.factor.eq("pv") & pairs.alternative.str.endswith("P30"), "balance_TWh"]
    summary.append(f"Raising the share of area without PV from 45% to 75% reduces the annual balance by {span(-pv_change)} TWh/year at fixed stock area, demolition, envelope and heat supply. Switching the supply mix from V1 to V2 reduces it by {span(-supply)} TWh/year across {len(supply)} matched pairs. The [paired results](results/tables/matrix_paired_contrasts.csv) give the changes in demand and generation separately.")
summary.extend([
    "### Comparison with national projections",
    "![Gross electricity demand and building PV generation across the named pathways, area and envelope contrasts, cohort sensitivities, flexible operation cases and matrix combinations. Dotted lines show gross building electricity demand in the five national projections. Closely matched cases overlap.](results/figures/electricity_pathways.svg){#fig-electricity-pathways}",
    f"The national projections place annual building electricity demand between {bench.iloc[:,1].min():.1f} and {bench.iloc[:,1].max():.1f} TWh. Against the Transition projection alone (30.0 TWh building demand and 41.4 TWh national PV), the verified matrix cases imply a gross demand difference of {span(matrix.demand_TWh-30)} TWh/year and a residual national PV requirement of {span(bench.loc[bench.Szenario.eq('transition_2040'),'PV national'].item()-matrix.rooftop_TWh)} TWh/year. The supplementary tables give both comparisons for each case against all five benchmarks. Cases shared by two analyses retain both labels.",
    "[All scenario balances](results/tables/electricity_ledger.csv) · [Paired national comparisons](results/tables/electricity_benchmarks.csv) · [Matrix run outcomes](results/tables/matrix_status.csv) · [Annual matrix energy indicators (CSV, gzip)](results/tables/matrix_annual_energy.csv.gz)"
])
legacy = ledger.loc[ledger.family.eq("Cohort PV and heat supply")]
operating = ledger.loc[ledger.family.eq("Heat-pump operation")]
summary.append(f"The cohort-specific PV and heat-supply cases extend the annual balance range to {legacy.balance_TWh.min():.1f} TWh/year, below the matrix minimum of {matrix.balance_TWh.min():.1f}. In contrast, the operating cases share the same rooftop output and span only {(operating.balance_TWh.max()-operating.balance_TWh.min())*1000:.1f} GWh/year in annual balance. Their grid-import channels are reported separately in @fig-wind-grid.")
bench_names = {"wem_2023":"WEM 2023","wam_2023":"WAM 2023","transition_2040":"Transition 2040",
               "wem_2025":"WEM 2025","wam_2025":"WAM 2025"}
summary.append("| National projection | Gross building demand | National PV | Model minus projected demand | National PV less modelled rooftop PV |\n|---|---:|---:|---:|---:|\n" +
               "\n".join(f"| {bench_names[name]} | {d:.1f} | {pv:.1f} | {span(matrix.demand_TWh-d)} | {span(pv-matrix.rooftop_TWh)} |"
                         for name,d,_,pv,*_ in bench.itertuples(index=False,name=None)) +
               "\n\n: Annual electricity in TWh/year. Ranges cover the verified national matrix cases. {#tbl-matrix-benchmarks}")
matrix_panel = next(part for part in summary if "{#fig-matrix-balances}" in part)
contrast_panel = next(part for part in summary if "{#fig-matrix-contrasts}" in part)
summary.remove(matrix_panel)
summary[summary.index(contrast_panel)] = "\n\n".join([
    "::: {#fig-matrix-paired layout-ncol=1}", matrix_panel, contrast_panel,
    "Annual building balances for the national matrix and paired effects when one assumption changes.\n:::"
])
(paper / "sections/_matrix_results.qmd").write_text("\n\n".join(summary)+"\n", encoding="utf-8")
