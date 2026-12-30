"""Render paper figures from archived tables without starting the stock model."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from figure_style import (ROOT, TABLES, BLUE, TEAL, ORANGE, GOLD, PURPLE,
                          INK, PALE, GRID, PV, PV_LEVELS, save, styled)


PRIMARY = "#A06A0D"
GEOMETRIES = {
    "EFH_1G": "Detached · 1", "EFH_2G": "Detached · 2", "RH_2G": "Terraced · 2",
    "MFH_2G": "Multi-family · 2", "MFH_4G": "Multi-family · 4",
    "GWB_5G": "Apartment block · 5", "GWB_7G": "Apartment block · 7",
    "NiWo_1G": "Retail / other · 1", "NiWo_2G": "Office · 2", "NiWo_3G": "School proxy · 3",
}


def table(name):
    return pd.read_csv(TABLES / (name + ".csv"))


@styled
def stock_figures(cases, national):
    from stock_inputs import PATHWAYS
    cases = cases.set_index("scenario").loc[list(PATHWAYS)]
    national = national.set_index("Szenario").loc[["transition_2040","wem_2023","wam_2023","wem_2025","wam_2025"]]
    labels = ["Main", "Efficiency", "District heat", "Electrification"]
    np.testing.assert_allclose(cases.pv_TWh_a - cases.electricity_TWh_a, cases.electricity_balance_TWh_a)

    def panel(ax, title, unit):
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold", pad=12)
        ax.set_xlabel(unit)
        ax.grid(axis="x", color=GRID, linewidth=.7)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)

    fig = plt.figure(figsize=(10.2, 5.2), layout="constrained")
    grid = fig.add_gridspec(2, 2, width_ratios=[1, 1.35])
    ax = fig.add_subplot(grid[:, 0])
    panel(ax, "A   Final energy demand", "TWh/year")
    positions = [0, 1, 2, 3, 4, 5.6, 6.6, 7.6, 8.6]
    names = ["Transition 2040", "WEM 2023", "WAM 2023", "WEM 2025", "WAM 2025", *labels]
    values = [*national["Endenergie Gebäude"], *cases.final_TWh_a]
    for j, (y, value) in enumerate(zip(positions, values)):
        ax.scatter(value, y, c=BLUE, marker="D" if j < 5 else "o", s=32, zorder=3)
        ax.text(value+2, y, f"{value:.1f}", va="center", color=BLUE, fontsize=9)
    ax.axhline(4.8, color=GRID)
    ax.set(ylim=(9.25, -.65), xlim=(55, 121), yticks=positions, yticklabels=names)
    y = np.arange(len(cases))
    ax = fig.add_subplot(grid[0, 1])
    panel(ax, "B   Primary energy balance", "TWh of primary energy/year")
    ax.barh(y, cases.primary_balance_TWh_a, height=.54, color=PRIMARY)
    for pos, value in enumerate(cases.primary_balance_TWh_a):
        ax.text(value-1, pos, f"{value:.1f}", ha="right", va="center", fontsize=9)
    ax.set(yticks=y, yticklabels=labels, xlim=(cases.primary_balance_TWh_a.min()-10, 0), ylim=(3.5, -.5))
    ax = fig.add_subplot(grid[1, 1])
    panel(ax, "C   Surplus area", "Share of net floor area (%)")
    for offset, field, colour, title in [
        (-.16, "positive_electricity_area_pct", PURPLE, "Electricity"),
        (.16, "positive_primary_area_pct", PRIMARY, "Primary energy"),
    ]:
        values = cases[field]
        ax.barh(y+offset, values, height=.28, color=colour, label=title)
        for pos, value in zip(y+offset, values):
            ax.text(value+.4, pos, f"{value:.1f}", va="center", color=colour, fontsize=9)
    ax.set(yticks=y, yticklabels=labels, xlim=(0, 50), ylim=(3.5, -.5))
    ax.legend(ncol=2, loc="lower right", bbox_to_anchor=(1, 1))
    return save(fig, "stock_energy_balances")


def _ribbons(ax, frame, left, right, colours, x0, x1, tint_right=False):
    """Allocate each link its observed area on a common million-m² scale."""
    matrix = frame.reindex(index=left, columns=right, fill_value=0).fillna(0)
    def column(totals, x):
        cursor = 0
        starts = {}
        for key, value in totals.items():
            starts[key] = cursor
            ax.bar(x, value, bottom=cursor, width=.018, color=colours[key], zorder=3)
            cursor += value + 34
        return starts
    start = column(matrix.sum(axis=1), x0)
    end = column(matrix.sum(), x1)
    t = np.linspace(0, 1, 80)
    for a in left:
        for b in right:
            size = matrix.at[a,b]
            if size > 0:
                y = start[a] + (end[b]-start[a])*t*t*(3-2*t)
                ax.fill_between(x0+(x1-x0)*t, y, y+size, linewidth=0,
                                color=colours[b if tint_right else a], alpha=.52)
                start[a] += size
                end[b] += size
    return (pd.Series(start)-matrix.sum(axis=1)/2, pd.Series(end)-matrix.sum()/2)


@styled
def stock_flows():
    """Reference mapping and reconstructed envelope transitions, both in million m² NFA."""
    from benchmarks import weights
    from stock_inputs import BASE, TARGET
    data = table("stock_mapping_flows")
    uses = ["Residential, 1 dwelling", "Residential, 2 dwellings", "Residential, 3+ dwellings",
            "Communal residences", "Wholesale and retail", "Industry and storage", "Office",
            "Transport and communication", "Hotels and similar", "Culture, education, health"]
    geo = [key for key in GEOMETRIES if key in data.source.values]
    levels = ["vor1919","1919-44","1945-59","1960-79","1980-89","Neu_10cm","Neu_20cm","Neu_30cm"]
    labels = dict(zip(levels, ["Pre-1919","1919–44","1945–59","1960–79","1980–89","10 cm","20 cm","30 cm"]))
    colours = dict(zip(uses, ["#F49A51","#E67938","#BE492B","#923127","#8AA82E","#68869D",
                              BLUE,"#4389A2","#9877A8",PURPLE]))
    colours.update(zip(geo, ["#F8AA62","#EE8644","#DC5B27","#B73928","#852726","#8AA82E",BLUE,PURPLE]))
    colours.update(zip(levels, ["#9F342C","#C35030","#D87731","#E79D3F","#ECC452","#B1BD57","#60A876",TEAL]))
    colours.update({"Construction":BLUE, "Demolition":INK})
    links = data.pivot(index="source", columns="target", values="nfa_m2").fillna(0)/1e6
    base = weights(BASE)
    keys = base.index.str.split("|")
    observed = base.groupby([keys.str[0],keys.str[1]]).sum().unstack(fill_value=0)/1e6
    np.testing.assert_allclose(links.loc[geo,levels], observed.loc[geo,levels], atol=1e-8)
    np.testing.assert_allclose(links.loc[uses,geo].sum(), observed.loc[geo].sum(axis=1))
    fig, ax = plt.subplots(figsize=(11,6.6), layout="constrained")
    u, g = _ribbons(ax, links, uses, geo, colours, 0, .74)
    _, q = _ribbons(ax, links, geo, levels, colours, 1.28, 2, True)
    for x, title, pos, names, align in [
            (-.04,"Statistical use",u,{}, "right"), (1.01,"Geometry · storeys",g,GEOMETRIES,"center"),
            (2.04,"Envelope class",q,labels,"left")]:
        ax.text(x,-55,title,ha=align,weight="bold")
        for key, y in pos.items():
            ax.text(x,y,names.get(key,key),va="center",ha=align,fontsize=9)
    ax.set(xlim=(-.87,2.52), ylim=(1215,-95))
    ax.axis("off")
    mapping = save(fig,"stock_mapping")

    pairs = table("interventions_v7_main")
    links = pairs.pivot_table(index="pre_quality",columns="post_quality",values="NGF_m2",
                              aggfunc="sum",fill_value=0)/1e6
    def classes(w):
        return w.groupby(w.index.str.split("|").str[1]).sum()/1e6
    links["Demolition"] = classes(base) - links.sum(axis=1)
    links.loc["Construction",levels] = classes(weights(TARGET)) - links[levels].sum()
    links = links.fillna(0)
    if links.min().min() < -1e-6:
        raise ValueError("Surviving area exceeds stock area")
    links = links.clip(lower=0)
    fig, ax = plt.subplots(figsize=(9,6.3), layout="constrained")
    start, end = _ribbons(ax, links, levels+["Construction"], levels+["Demolition"], colours, 0, 1)
    for x, title, pos, totals, align in [
            (-.04,"2024 and additions",start,links.sum(axis=1),"right"),
            (1.04,"2040 and removals",end,links.sum(),"left")]:
        ax.text(x,-62,title,ha=align,weight="bold")
        for key, y in pos.items():
            ax.text(x,y,f"{labels.get(key,key)}    {totals[key]:.1f}",va="center",ha=align,fontsize=9)
    ax.set(xlim=(-.56,1.56), ylim=(1330,-105))
    ax.axis("off")
    return mapping, save(fig,"envelope_transitions")


@styled
def flows(measures):
    """Show measures from the four V7 reconstructions."""
    labels = ["Main", "Efficiency", "District heating", "Electrification"]
    cases = measures.pivot(index="pathway", columns="Massnahme", values="Flaeche_m2").loc[labels] / 1e6
    fig,axes=plt.subplots(1,3,figsize=(11.2,3.3),sharey=True,layout="constrained")
    for ax,title,metric in zip(axes,["A   New construction","B   Thermal renovation","C   Heat supply change"],
                               ["Neubaurate","Thermische Sanierungsrate","Versorgungswechselrate"]):
        ax.set(title=title, xlabel="Million m² NFA")
        for y,value in enumerate(cases[metric]):
            ax.barh(y,value,height=.48,color=BLUE if y==0 else TEAL)
            ax.text(value+5,y,f"{value:.1f}",va="center",fontsize=9)
        ax.set(xlim=(0,435),xticks=[0,100,200,300,400],yticks=range(4),yticklabels=labels)
    axes[0].tick_params(axis="y", labelsize=11)
    axes[0].invert_yaxis()
    return save(fig,"stock_transformation")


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
    values = values.set_index("pathway").loc[["Main","Efficiency","District heating","Electrification"]]
    change = values.subtract(values.loc["Main"])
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
    ax.set_xlabel("Change from main pathway in annual space-heating energy (TWh/year)")
    return save(fig, "space_heat_changes")


@styled
def wind(per_type, sector):
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11,4.2),layout="constrained")
    ordered=per_type.sort_values("signal_pct")
    x=np.arange(1,len(ordered)+1)
    layers = ax.stackplot(x,ordered.flex_signal_pct,ordered.minimum_signal_pct,100-ordered.signal_pct,
                 colors=[TEAL,GOLD,PALE],labels=["Signal: flexible load","Signal: minimum load","Ordinary imports"])
    layers[1].set_hatch("///")
    layers[1].set_edgecolor("#916A2D")
    ax.set(xlabel="Flexible configurations, ranked by signal share",ylabel="Share of all building grid imports (%)",xlim=(1,len(x)),ylim=(0,100))
    ax.set_title("A   Individual heat-pump configurations",loc="left")
    ax.legend(loc="upper left",fontsize=9,frameon=True,facecolor="white",edgecolor="none",framealpha=1)
    xx=np.arange(len(sector))
    bx.bar(xx,sector.flex_signal_pct,color=TEAL)
    bx.bar(xx,sector.minimum_signal_pct,bottom=sector.flex_signal_pct,color=GOLD,hatch="///",edgecolor="#916A2D")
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
    order = [k for k in GEOMETRIES if k not in ("EFH_1G", "RH_2G")]
    fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.5), sharex=True, sharey=True, layout="constrained")
    y = np.arange(len(order))
    for ax, (year, g) in zip(axes, balance.groupby("year")):
        g = g.set_index("geometry").loc[order]
        for j, key in enumerate(order):
            floors = int(key[-2])
            ax.axhspan(j-.5, j+.5, color=BLUE if key.startswith("NiWo") else ORANGE,
                       alpha=.035+.016*floors, lw=0)
        ax.barh(y, g.deficit, color=ORANGE, height=.58, label="Deficit")
        ax.barh(y, g.surplus, color=TEAL, height=.58, label="Surplus")
        ax.axvline(0, color=INK, lw=.8)
        ax.set(yticks=y, yticklabels=[GEOMETRIES[k] for k in order], ylim=(7.5,-.5),
               xlabel="Annual electricity balance (TWh/year)")
        ax.set_title(f"{year}   |   {g.surplus.sum()+g.deficit.sum():+.1f} TWh/year", loc="left")
    axes[1].legend(loc="lower right", bbox_to_anchor=(1.02,1), ncol=2, columnspacing=.9, handlelength=1.3)
    return save(fig,"electricity_by_geometry")


@styled
def determinants():
    """Compare surplus frequencies for the same subsets of the unweighted library."""
    data = table("positive_energy_shares_summary")
    systems = {"WP_Luft":"Air-source HP", "WP_Sole":"Ground-source HP",
               "WP_Sole_fc":"Ground HP + free cooling", "WP_Wasser":"Groundwater HP",
               "FW_Wien":"Vienna district heat", "FW_erneuerbar":"Renewable district heat",
               "Biomasse":"Biomass", "Erdgas":"Gas", "Oel":"Oil", "Elektro":"Direct electric"}
    fig, axes = plt.subplots(2, 4, figsize=(10, 7.6), sharex=True, sharey="row")
    fig.subplots_adjust(left=.215, right=.98, bottom=.08, top=.86, hspace=.45, wspace=.12)
    rows = [(GEOMETRIES, ["0.0","0.3","0.7","0.9"], ["0%", "30%", "70%", "90%"]),
            (systems, ["unsaniert","10 cm","20 cm","30 cm"], ["Unrefurbished","10 cm","20 cm","30 cm"])]
    y = np.arange(10)
    for row, (labels, levels, titles) in enumerate(rows):
        for ax, level, title in zip(axes[row], levels, titles):
            g = data[data.spalte.eq(level)].pivot(index="zeile",columns="kriterium",values="anteil").loc[list(labels)]
            ax.set(yticks=y, yticklabels=list(labels.values()), ylim=(9.5,-.5),
                   xticks=[0,50,100], xlim=(-5,105), title=title)
            ax.tick_params(labelbottom=True)
            ax.grid(axis="x")
            ax.hlines(y, 0, 100, colors=GRID, lw=.55)
            ax.scatter(100*g.strom_positiv, y-.13, c=PURPLE, s=22, label="Electricity", zorder=3)
            ax.scatter(100*g.pe_positiv, y+.13, c=PRIMARY, s=21, marker="D", label="Primary energy", zorder=3)
    fig.text(.215,.932,"A   Geometry and roof coverage", weight="bold", fontsize=12)
    fig.text(.215,.47,"B   Heat supply and insulation", weight="bold", fontsize=12)
    fig.legend(*axes[0,0].get_legend_handles_labels(), loc="upper right", ncol=2, bbox_to_anchor=(.99,.972))
    fig.supxlabel("Share of configurations with an annual surplus (%)", x=.6, fontsize=10)
    return save(fig, "positive_energy_determinants", png=True)


@styled
def cohorts(results, pvshares):
    fig,axes=plt.subplots(2,2,sharex=True,sharey=True,figsize=(10,6),layout="constrained")
    paths=["Reference","Moderate","Low","Stress"]
    for ax,((hp,dh),group) in zip(axes.flat,results.query("pathway=='Main'").groupby(["house_target_pct","dense_target_pct"])):
        g=group.set_index("pv_path").loc[paths]
        for i,r in enumerate(g.itertuples()):
            ax.plot([r.pv_TWh,r.demand_TWh],[i,i],color="#849398",lw=2,zorder=1)
        ax.scatter(g.pv_TWh,range(4),marker="D",s=40,color=PV,label="Roof PV",zorder=2)
        ax.scatter(g.demand_TWh,range(4),s=42,color=PURPLE,label="Building demand",zorder=3)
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
        for label,colour in zip(["PV0","PV30","PV70","PV90"],[PALE,*PV_LEVELS]):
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
    for ax, title, limits in zip(axes, ["A   All changes", "B   Detail near zero"], [(-24, 2), (-1.6, .8)]):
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
    fig, ax = plt.subplots(figsize=(10.5, 6), layout="constrained")
    y = np.arange(5)
    legends = []
    for offset, frame, keys, total, colors, title in [
        (-.19, gen, generation, total_g, [BLUE, "#88B2D4", "#008653", "#93C6BB", ORANGE, PURPLE, GOLD], "Generation"),
        (.19, use, demand, total_d, [PURPLE, "#88B2D4", BLUE, GOLD, "#93C6BB", ORANGE, "#8D9CA8"], "Demand")]:
        if set(frame) != set(keys) or frame.isna().any().any():
            raise ValueError("Check source categories and missing data")
        left = np.zeros(len(y))
        bars = []
        for (field, label), colour in zip(keys.items(), colors):
            bars.append(ax.barh(y+offset, frame[field], left=left, height=.32, color=colour, label=label))
            left += frame[field].to_numpy()
        ax.scatter(total, y+offset, marker="D", s=24, color=INK, edgecolor="white", zorder=4)
        for i, v in enumerate(total):
            ax.text(v+10, i+offset, str(v), va="center", weight="bold", fontsize=9)
        legends.append(ax.legend(handles=bars, title=title, loc="upper left",
                                 bbox_to_anchor=(1, 1 if offset < 0 else .5), handlelength=1.1))
    ax.add_artist(legends[0])
    ax.set_title("National generation and demand in 2040", loc="left")
    ax.text(563, -.51, "Net imports", ha="center", weight="bold", fontsize=9)
    for i, v in enumerate(trade):
        ax.text(563, i, ("← " if v < 0 else "→ ") + f"{v:+}", ha="center",
                va="center", weight="bold", color=TEAL if v < 0 else ORANGE)
    ax.set(yticks=y, yticklabels=labels, ylim=(4.6,-.65), xlim=(0,610), xticks=range(0,501,100),
           xlabel="Electricity (PJ/year)")
    ax.grid(axis="x")
    return save(fig, "electricity_generation_and_demand_2040", png=True)



@styled
def paired_flexibility():
    """Match V7 operating modes and reconcile with the stock totals."""
    from stock_inputs import SIMULATION as source
    metrics = ["EUIh_el", "EUIc_el"]
    sim = pd.read_parquet(source, columns=["scenario_name", *metrics]).set_index("scenario_name")
    sim.index = sim.index.str.replace(" ", "", regex=False)
    area = table("wind_grid_types").set_index("type").eligible_NGF_m2
    assert sim.index.is_unique and area.index.is_unique and len(area) > 0 and area.gt(0).all()
    ref = area.index.str.replace("|Flex|", "|noFlex|", regex=False)
    delta = sim.loc[area.index] - sim.loc[ref].set_axis(area.index)
    cases = table("heavy_newbuild_hp_flex").set_index("participation_pct")
    for pct, row in cases.iterrows():
        totals = delta.mul(area, axis=0).sum() * pct / 1e8
        np.testing.assert_allclose(totals, (row-cases.loc[0])[[m+"_GWh_a" for m in metrics]], atol=1e-8)
    delta["NFA_m2"] = area
    delta["supply"] = area.index.str.split("|").str[2]
    delta.to_csv(TABLES / "flex_pair_changes_v7.csv")
    grid = table("wind_grid_types").set_index("type").loc[delta.index]
    delta["signal"] = 100 * grid.VRGrid_to_flex / grid.Grid_total_flexandnotflex
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    for key, name, colour, mark in [
            ("WP_Luft", "Air", BLUE, "o"), ("WP_Wasser", "Water", TEAL, "s"),
            ("WP_Sole", "Ground", ORANGE, "^"), ("WP_Sole_fc", "Ground + free cooling", PURPLE, "D")]:
        g = delta[delta.supply == key]
        ax.scatter(g.EUIh_el + g.EUIc_el, g.signal, s=g.NFA_m2 / 2400, color=colour,
                   alpha=.68, edgecolors="white", linewidths=.5, label=name, marker=mark)
    ax.set(xlabel="Change in heating and cooling electricity (kWh/m² NFA per year)",
           ylabel="Flexible signal load / all grid imports (%)", xlim=(0, 3.7), ylim=(0, 40))
    ax.grid()
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(.5, 1))
    return save(fig, "flex_pair_changes_v7")
