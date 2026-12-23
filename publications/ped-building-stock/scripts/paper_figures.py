"""Render paper figures from archived tables without starting the stock model."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from figure_style import (ROOT, TABLES, BLUE, TEAL, ORANGE, GOLD, PURPLE,
                          INK, PALE, GRID, save, styled)


def table(name):
    return pd.read_csv(TABLES / (name + ".csv"))


@styled
def stock_figures(cases, national):
    cases = cases.set_index("scenario")
    main = cases.index[cases.index.str.startswith("Transition_")].item()
    cases = cases.loc[[main, "Paper_2040_Effizienz", "Paper_2040_Fernwaerme", "Paper_2040_Elektrifizierung"]]
    national = national.set_index("Szenario").loc[["transition_2040","wem_2023","wam_2023","wem_2025","wam_2025"]]
    labels = ["Main", "Efficiency", "District heat", "Electrification"]
    np.testing.assert_allclose(cases.pv_TWh_a - cases.electricity_TWh_a, cases.electricity_balance_TWh_a)

    def panel(ax, title, unit):
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold", pad=12)
        ax.set_xlabel(unit)
        ax.grid(axis="x", color=GRID, linewidth=.7)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)

    # Keep the V4 cohort experiment separate from the four pathway totals.
    fig = plt.figure(figsize=(9.4, 7.4), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=[1.55, 1])
    axes = [fig.add_subplot(grid[0, k]) for k in range(2)]
    positions = [0, 1, 2, 3, 4, 5.6, 6.6, 7.6, 8.6]
    names = ["Transition 2040", "WEM 2023", "WAM 2023", "WEM 2025", "WAM 2025", *labels]
    for k, (ax, title, benchmark, model, limits) in enumerate(zip(
            axes, ["A   Electricity demand and rooftop PV", "B   Final energy demand"],
            ["Gebäudestrom", "Endenergie Gebäude"], ["electricity_TWh_a", "final_TWh_a"],
            [(28, 45), (60, 118)])):
        panel(ax, title, "TWh per year")
        colour = PURPLE if k else BLUE
        for j, (y, value) in enumerate(zip(positions, [*national[benchmark], *cases[model]])):
            if not k and j >= 5:
                pv = cases.pv_TWh_a.iloc[j-5]
                ax.plot([value, pv], [y, y], color=GRID, lw=2)
                ax.scatter(pv, y, marker="|", s=180, linewidth=2.4, c=TEAL, zorder=4)
                ax.annotate(f"{pv:.2f}", (pv, y), xytext=(6, 0), textcoords="offset points",
                            va="center", color=TEAL, fontsize=9)
            ax.scatter(value, y, c=colour, marker="D" if j < 5 else "o", s=32, zorder=3)
            left = not k and j >= 5
            ax.annotate(f"{value:.2f}" if left else f"{value:.1f}", (value, y), xytext=(-7 if left else 7, 0),
                        textcoords="offset points", va="center", ha="right" if left else "left",
                        color=colour, fontsize=9)
        ax.axhline(4.8, color=GRID)
        ax.set(ylim=(9.25, -.65), xlim=limits, yticks=positions, yticklabels=names if not k else [])
    ax = fig.add_subplot(grid[1, :])
    panel(ax, "C   Main pathway with alternative heat supply and PV uptake", "Rooftop PV minus electricity demand (TWh per year)")
    cohort = table("pv_heat_sensitivity").query("pathway == 'Main'")
    heat = ["dense_target_pct", "house_target_pct"]
    values = cohort.pivot(index=heat, columns="pv_path", values="balance_TWh")
    np.testing.assert_allclose(cohort.pv_TWh - cohort.demand_TWh, cohort.balance_TWh)
    assert values.shape == (4, 5) and values.notna().all().all()
    ax.axvline(0, color=INK, lw=1)
    for name, colour, marker in zip(["Stress", "Stress + retrofit", "Low", "Moderate", "Reference"],
                                    [ORANGE, PURPLE, INK, BLUE, TEAL], ["X", "^", "s", "D", "o"]):
        ax.scatter(values[name], range(4), color=colour, marker=marker, s=48, label=name)
    ax.set(yticks=range(4), yticklabels=[f"DH {dh:.0f}%   HP {hp:.0f}%" for dh, hp in values.index],
           xlim=(-30, 5), ylim=(3.5, -0.5))
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(.5, -.33), columnspacing=1.5)
    energy = save(fig,"stock_energy_balances")

    fig,axes=plt.subplots(1,3,figsize=(11.2,3.3),sharey=True,layout="constrained")
    for ax,title,metric in zip(axes,["A   New construction","B   Thermal renovation","C   Heat supply change"],
                               ["new_million_m2","renovated_million_m2","supply_switch_million_m2"]):
        panel(ax,title,"Million m² NFA")
        for y,value in enumerate(cases[metric]):
            ax.barh(y,value,height=.48,color=BLUE if y==0 else TEAL)
            ax.text(value+5,y,f"{value:.1f}",va="center",fontsize=9)
        ax.set(xlim=(0,435),xticks=[0,100,200,300,400],yticks=range(4),yticklabels=labels)
    axes[0].tick_params(axis="y", labelsize=11)
    axes[0].invert_yaxis()
    return energy, save(fig,"stock_transformation")


@styled
def flexibility(cases):
    cases = cases.set_index("participation_pct")
    assert cases.index.is_unique and set(cases.index) == {0, 10, 20, 50}
    cases = cases.sort_index()
    change = cases.subtract(cases.loc[0])
    metrics = ["EUIh_el_GWh_a", "EUIc_el_GWh_a"]
    np.testing.assert_allclose(change[metrics].sum(axis=1), change.EUI_el_total_GWh_a, atol=1e-8)

    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    y = np.arange(len(cases))
    for metric, offset, colour, label in zip(metrics, [-.19, .19], [ORANGE, BLUE], ["Heating", "Cooling"]):
        values = change[metric]
        bars = ax.barh(y + offset, values, height=.30, color=colour, label=label)
        ax.bar_label(bars, labels=[f"+{v:.1f}" if v else "0.0" for v in values], padding=5, fontsize=10)
    ax.set_yticks(y, ["0% (reference)", "10%", "20%", "50%"])
    ax.invert_yaxis()
    ax.set(xlim=(0, 24), xlabel="Change in annual electricity demand (GWh/year)",
           ylabel="Eligible floor area participating")
    ax.set_xticks([0,5,10,15,20])
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.spines[["top","right","left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="upper right", ncol=2)
    return save(fig, "heat_pump_flex_electricity_change")


@styled
def space_heat(values):
    values = values.set_index("pathway").loc[["Transition","Efficiency","District heating","Electrification"]]
    change = values.subtract(values.loc["Transition"])
    fig, ax = plt.subplots(figsize=(8,2.4),layout="constrained")
    for offset,column,label,color in [(-.16,"space_heat_final_TWh","All delivered energy",BLUE),
                                        (.16,"space_heat_electricity_TWh","Electricity component",ORANGE)]:
        y = np.arange(3)+offset
        series = change[column].iloc[1:]
        ax.scatter(series,y,color=color,label=label,zorder=3)
        for x,pos in zip(series,y):
            ax.annotate(f"{x:+.1f}",(x,pos),xytext=(7,0),textcoords="offset points",va="center",fontsize=9)
    ax.axvline(0,color=INK,lw=.8)
    ax.set_yticks(range(3),values.index[1:])
    ax.invert_yaxis()
    ax.set_xlim(change.min().min()-1,change.max().max()+2)
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1),ncol=2,frameon=False)
    ax.set_xlabel("Change from Transition in annual space-heating energy (TWh/year)")
    return save(fig, "space_heat_changes")


@styled
def wind(per_type, sector):
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11,4.2),layout="constrained")
    ordered=per_type.sort_values("signal_pct")
    x=np.arange(1,len(ordered)+1)
    ax.stackplot(x,ordered.flex_signal_pct,ordered.minimum_signal_pct,100-ordered.signal_pct,
                 colors=[TEAL,GOLD,PALE],labels=["Signal: flexible load","Signal: minimum load","Ordinary imports"])
    ax.set(xlabel="Flexible configurations, ranked by signal share",ylabel="Share of annual grid imports (%)",xlim=(1,len(x)),ylim=(0,100))
    ax.set_title("A   Individual heat-pump configurations",loc="left")
    ax.legend(loc="upper left",fontsize=9,frameon=True,facecolor="white",edgecolor="none",framealpha=1)
    xx=np.arange(len(sector))
    bx.bar(xx,sector.flex_signal_pct,color=TEAL)
    bx.bar(xx,sector.minimum_signal_pct,bottom=sector.flex_signal_pct,color=GOLD)
    for j, share in enumerate(sector.flex_signal_pct):
        if share > 0:
            bx.text(j, share/2, f"{share:.3f}%", color="white", weight="bold",
                    fontsize=9, va="center", ha="center")
    for j,v in enumerate(sector.signal_pct):
        bx.annotate(f"{v:.3f}%",(j,v),xytext=(0,4),textcoords="offset points",ha="center")
    bx.set(xticks=xx,xticklabels=["0%","10%","20%","50%"],xlabel="Eligible floor area participating",ylabel="Signal-attributed share of sector imports (%)",ylim=(0,sector.signal_pct.max()*1.25))
    bx.set_title("B   Austrian building stock, 2040",loc="left")
    return save(fig,"wind_grid_imports")


@styled
def geometry(balance):
    # Both unassigned geometries remain in the unweighted library.
    absent = balance.geometry.isin(["EFH_1G", "RH_2G"])
    assert balance.loc[absent, ["surplus", "deficit"]].eq(0).all().all()
    balance = balance.loc[~absent]
    fig,axes=plt.subplots(1,2,figsize=(9,4),sharex=True,sharey=True,layout="constrained")
    for ax,(year,g) in zip(axes,balance.groupby("year")):
        ax.barh(g.geometry,g.deficit,color=ORANGE,label="Deficit")
        ax.barh(g.geometry,g.surplus,color=TEAL,label="Surplus")
        ax.axvline(0,color="#394349",lw=.8)
        ax.set(title=f"{year}   |   {g.surplus.sum()+g.deficit.sum():+.1f} TWh/year",
               xlabel="Annual electricity balance (TWh/year)")
    axes[0].legend(loc="upper right")
    return save(fig,"electricity_by_geometry")


@styled
def cohorts(results, pvshares):
    fig,axes=plt.subplots(2,2,sharex=True,sharey=True,figsize=(10,6),layout="constrained")
    paths=["Reference","Moderate","Low","Stress"]
    for ax,((hp,dh),group) in zip(axes.flat,results.query("pathway=='Main'").groupby(["house_target_pct","dense_target_pct"])):
        g=group.set_index("pv_path").loc[paths]
        for i,r in enumerate(g.itertuples()):
            ax.plot([r.pv_TWh,r.demand_TWh],[i,i],color="#849398",lw=2,zorder=1)
        ax.scatter(g.pv_TWh,range(4),marker="D",s=40,color=TEAL,label="Roof PV",zorder=2)
        ax.scatter(g.demand_TWh,range(4),s=42,color=BLUE,label="Building demand",zorder=3)
        ax.set(yticks=range(4),yticklabels=paths,ylim=(3.6,-.6))
        if ax in axes[0]:
            ax.set_title(f"Dense housing · {dh:.0f}% district heat target")
        if ax in axes[:, 0]:
            ax.set_ylabel(f"Houses · {hp:.0f}% HP target", labelpad=9, weight="bold")
        ax.grid(axis="x")
        ax.spines[["right","top"]].set_visible(False)
    for ax in axes[-1]: ax.set_xlabel("Annual electricity (TWh)")
    fig.legend(*axes.flat[0].get_legend_handles_labels(),loc="outside lower center",ncol=2,frameon=False)
    heat = save(fig,"pv_heat_sensitivity")
    fig,axes=plt.subplots(1,3,figsize=(11,3.8),sharey=True,layout="constrained")
    for ax,cohort in zip(axes,["New","Renovated","Other existing"]):
        data=pvshares.query("pathway=='Main' and cohort==@cohort").set_index("pv_path").loc[paths]
        left=np.zeros(len(data))
        for label,colour in zip(["PV0","PV30","PV70","PV90"],[PALE,"#93C6BB",TEAL,INK]):
            ax.barh(range(4),data[label],left=left,color=colour,label=label)
            left+=data[label].to_numpy()
        np.testing.assert_allclose(left,100)
        ax.set(title=cohort,xlabel="Share of cohort NFA (%)",xlim=(0,100),yticks=range(4),yticklabels=paths,ylim=(3.6,-.6))
        ax.spines[["right","top"]].set_visible(False)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=4,frameon=False)
    return heat, save(fig,"pv_cohort_mix")


@styled
def matrix_grid(matrix):
    fig, axes = plt.subplots(2,3,figsize=(10,6),sharex=True,sharey=True,layout="constrained")
    colors = {"V1":TEAL,"V2":ORANGE}
    for (area,demolition),ax in zip([(a,d) for a in ["NGRP","UBA"] for d in ["A020","A010","A005"]],axes.flat):
        panel = matrix[(matrix.area==area)&(matrix.demolition==demolition)]
        for row in panel.itertuples():
            x = ["P00","P15","P30"].index(row.pv)
            offset = (0.09 if row.supply=="V2" else -0.09)+(0.035 if row.untreated=="U06" else -0.035)
            ax.scatter(x+offset,row.balance_TWh,marker="o" if row.envelope=="S55" else "^",
                       edgecolors=colors[row.supply],facecolors=colors[row.supply] if row.untreated=="U06" else "none",s=27)
        ax.axhline(0,color=INK,lw=.8)
        name = {"NGRP": "Reference", "UBA": "Transition"}[area]
        ax.set_title(f"{name} area · {int(demolition[1:])/100:g}% demolition/yr", fontsize=9.5)
        ax.set_xticks(range(3),["45%","60%","75%"])
        ax.grid(axis="y",alpha=.9)
    fig.supxlabel("Floor area assigned to the no-PV configuration")
    fig.supylabel("Rooftop PV minus building demand (TWh/year)")
    return save(fig, "matrix_balances")


@styled
def contrasts(pairs):
    labels = {"area":"Smaller stock area", "demolition":"Demolition 0.20% to 0.05%",
              "untreated":"Untreated share 6.4% to 0%", "envelope":"Insulation 50:50 to 80:20",
              "supply":"Heat supply V1 to V2", "P15":"No-PV area 45% to 60%", "P30":"No-PV area 45% to 75%"}
    groups = pairs.factor.where(pairs.factor.ne("pv"), pairs.alternative.str.rsplit("_",n=1).str[-1])
    changes = pairs.groupby(groups).balance_TWh.agg(["min","median","max"]).reindex(labels).dropna()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.1), sharey=True, layout="constrained")
    y = np.arange(len(changes))
    for ax, title, limits in zip(axes, ["A   All changes", "B   Detail near zero"], [(-24, 2), (-1.6, .6)]):
        ax.set_title(title, loc="left")
        ax.set_xlim(limits)
        ax.grid(axis="x")
        ax.axvline(0, color=INK, lw=1)
        ax.hlines(y, changes["min"], changes["max"], color=TEAL, lw=3)
        ax.scatter(changes["median"], y, color=INK, s=30, zorder=3)
    axes[1].set_xticks([-1.5, -1, -.5, 0, .5])
    axes[0].set_yticks(y, [labels[k] for k in changes.index])
    for i, v in enumerate(changes["median"]):
        if v < -1.6:
            axes[1].text(-1.5, i, f"←  {v:+.1f}", va="center", color=BLUE)
    fig.supxlabel("Change in annual electricity balance (TWh/year)", fontsize=10)
    return save(fig, "matrix_contrasts")


@styled
def national_electricity(benchmarks):
    """Use published totals independently of the rounded component sums."""
    source = ROOT.parents[1] / "Daten/sektorenmodell"
    order = ["transition_2040", "wem_2023", "wam_2023", "wem_2025", "wam_2025"]
    labels = ["Transition", "WEM 2023", "WAM 2023", "WEM 2025", "WAM 2025"]

    def read_pj(name):
        data = pd.read_csv(source / (name + "_2040.csv"))
        if not data.year.eq(2040).all():
            raise ValueError(f"{name}: expected only 2040 data")
        return data.pivot(index="scenario", columns="metric", values="value_pj").loc[order]

    gen, use = read_pj("stromerzeugung"), read_pj("strombedarf")
    total_g = gen.pop("generation_published_total")
    total_d = use.pop("electricity_demand_published_total")
    trade = gen.pop("net_imports")
    ref = benchmarks.set_index("Szenario").loc[order]
    for series, column in [(gen.pv, "PV national"), (use.gebaeude, "Gebäudestrom"),
                           (total_d, "Österreich")]:
        np.testing.assert_allclose(series, ref[column] * 3.6)
    generation = {"hydro":"Hydro", "wind":"Wind", "pv":"Solar PV", "biomass":"Biomass",
                  "fossil":"Fossil", "geothermal":"Other renewables", "hydrogen_electricity":"Hydrogen"}
    demand = {"gebaeude":"Buildings", "industrie":"Industry", "verkehr":"Transport",
              "landwirtschaft":"Agriculture", "transportverluste":"Grid losses",
              "verbrauch_sektor_energie":"Energy sector", "umwandlungseinsatz":"Conversion"}
    fig, axes = plt.subplots(3, 1, figsize=(9.4, 8), layout="constrained",
                             gridspec_kw={"height_ratios":[1,1,1]})
    y = np.arange(5)
    for ax, title, frame, keys, total, colors in [
        (axes[0], "A   Electricity generation", gen, generation, total_g,
         [BLUE, "#88B2D4", TEAL, "#93C6BB", ORANGE, PURPLE, GOLD]),
        (axes[1], "B   Electricity demand", use, demand, total_d,
         [BLUE, "#88B2D4", PURPLE, GOLD, "#93C6BB", ORANGE, "#8D9CA8"])]:
        if set(frame) != set(keys) or frame.isna().any().any():
            raise ValueError("Check source categories and missing data")
        left = np.zeros(len(y))
        for (field, label), colour in zip(keys.items(), colors):
            ax.barh(y, frame[field], left=left, height=.63, color=colour, label=label)
            left += frame[field].to_numpy()
        ax.scatter(total, y, marker="D", s=32, color=INK, edgecolor="white", zorder=4)
        for i, v in enumerate(total):
            ax.text(v+10, i, str(v), va="center", weight="bold", fontsize=9)
        ax.set_title(title + " (PJ/year)", loc="left")
        ax.set(xlim=(0,500), xticks=range(0,501,100))
        ax.legend(loc="center left", bbox_to_anchor=(1, .5), handlelength=1.1)
    ax = axes[-1]
    ax.set_title("C   Net electricity imports (PJ/year)", loc="left")
    ax.axvline(0, color=INK, lw=1)
    ax.barh(y, trade, color=[ORANGE if v > 0 else TEAL for v in trade], height=.55)
    for i, v in enumerate(trade):
        ax.text(v + np.sign(v)*.8, i, f"{v:+}", va="center",
                ha="left" if v>0 else "right", fontsize=9, weight="bold")
    ax.set(xlim=(-15,44))
    for ax in axes:
        ax.set(yticks=y, yticklabels=labels, ylim=(4.6,-.6))
        ax.grid(axis="x")
    return save(fig, "electricity_generation_and_demand_2040", png=True)



@styled
def archetypes():
    """Reuse the model's plotting functions without running or editing its notebooks."""
    import importlib.util
    from figure_style import library_style

    model = ROOT.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
    spec = importlib.util.spec_from_file_location("gebaeudepool", model / "modell/gebaeudepool.py")
    gp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gp)
    source = model / "data/simulation/scenarios_v5.parquet"
    data = gp.ergebnisdaten(gp.lade_parquet(source, gp.ERGEBNIS_SPALTEN))
    balances = gp.bilanzdaten(gp.lade_parquet(source, gp.BILANZ_SPALTEN))
    if len(data) != 43200 or len(balances) != 43200 or (balances.bilanz == "beide").sum() != 8509:
        raise ValueError("Check V5 configuration library and balance categories")
    heat = gp.lade_hwb_gesamt(TABLES / "heating_demand_plausibility_summary.csv")
    shapes = gp.lade_kubaturen(model / "data/referenz/geometrie/archetypes_all.obj")
    plots = [
        ("energy_demand_and_pv", gp.abbildung_kennwerte(data), (11.4, 4.7)),
        ("heating_demand_plausibility_linear",
         gp.abbildung_hwb_gesamt(heat, skala="linear", kubaturen=shapes), (12, 7)),
        ("energy_balances_by_archetype", gp.abbildung_bilanzen(balances), (11, 4)),
        ("positive_energy_determinants", gp.abbildung_einflussgroessen(balances), (9.4, 7.7))]
    return [save(library_style(fig, size), name) for name, fig, size in plots]


@styled
def paired_flexibility():
    """Match archived V4 operating modes and reconcile with the stock totals."""
    source = ROOT.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/data/simulation/scenarios_v4.parquet"
    metrics = ["EUIh_el", "EUIc_el"]
    sim = pd.read_parquet(source, columns=["scenario_name", *metrics]).set_index("scenario_name")
    sim.index = sim.index.str.replace(" ", "", regex=False)
    area = table("wind_grid_types").set_index("type").eligible_NGF_m2
    assert sim.index.is_unique and area.index.is_unique and len(area) == 137 and area.gt(0).all()
    ref = area.index.str.replace("|Flex|", "|noFlex|", regex=False)
    delta = sim.loc[area.index] - sim.loc[ref].set_axis(area.index)
    cases = table("heavy_newbuild_hp_flex_v4").set_index("participation_pct")
    for pct, row in cases.iterrows():
        totals = delta.mul(area, axis=0).sum() * pct / 1e8
        np.testing.assert_allclose(totals, (row-cases.loc[0])[[m+"_GWh_a" for m in metrics]], atol=1e-8)
    delta["NFA_m2"] = area
    delta["supply"] = area.index.str.split("|").str[2]
    delta.to_csv(TABLES / "flex_pair_changes_v4.csv")
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    for key, name, colour, mark in [
            ("WP_Luft", "Air", BLUE, "o"), ("WP_Wasser", "Water", TEAL, "s"),
            ("WP_Sole", "Ground", ORANGE, "^"), ("WP_Sole_fc", "Ground + free cooling", PURPLE, "D")]:
        g = delta[delta.supply == key]
        ax.scatter(g.EUIh_el, g.EUIc_el, s=g.NFA_m2 / 2400, color=colour,
                   alpha=.68, edgecolors="white", linewidths=.5, label=name, marker=mark)
    ax.set(xlabel="Change in heating electricity (kWh/m² NFA per year)",
           ylabel="Change in cooling electricity (kWh/m² NFA per year)", xlim=(0, 5.4), ylim=(0, 1.5))
    ax.grid()
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(.5, 1))
    return save(fig, "flex_pair_changes_v4")
