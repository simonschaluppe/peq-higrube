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


def _main_interventions(ax, text, line, flows, main):
    """Use only the disjoint surviving V7 areas. Heating flows are a subset of panel C."""
    from figure_style import DH, GAS, BIOMASS, pathway_icon

    area = flows.NGF_m2 / 1e6
    heat = flows.pre_energy.ne(flows.post_energy)
    renovation = flows.pre_quality.ne(flows.post_quality)
    np.testing.assert_allclose([area[heat].sum(), area[renovation].sum()],
                               main[["Versorgungswechselrate", "Thermische Sanierungsrate"]])
    fuels = {"Erdgas": "Gas", "Oel": "Oil", "Elektro": "Direct electric"}
    targets = {"DH": ("District heating", DH), "HP": ("Heat pumps", BLUE),
               "Bio": ("Biomass", BIOMASS)}
    destination = flows.post_energy.str.replace(r"^WP_.+", "HP", regex=True)
    links = area[heat].groupby([flows.pre_energy, destination]).sum().unstack(fill_value=0)
    assert set(links.index) == set(fuels) and set(links.columns) == set(targets)
    links = links.loc[list(fuels), list(targets)]
    np.testing.assert_allclose(links.values.sum(), area[heat].sum())

    text(0, 315, "B   Changes in heat supply", 10.5, bold=True)
    pathway_icon(ax, 452, 315, "Main", size=12)
    text(465, 315, "Main", 9.5, bold=True)
    text(0, 333, "2024 source", 8.7, bold=True)
    text(255, 333, f"{area[heat].sum():.1f} million m² change system", 8.7, "center")
    text(509, 333, "2040 destination", 8.7, "right", INK, True)
    scale = 105 / area[heat].sum()

    def nodes(sums, x, labels, colours, left):
        cursor = 346
        starts = {}
        for key, value in sums.items():
            height = value*scale
            starts[key] = cursor
            ax.bar(x, height, bottom=cursor, width=5, color=colours[key], lw=0, zorder=3)
            y = cursor + height/2
            text(0 if left else x+10, y, labels[key], 8.8)
            text(x-10 if left else 509, y, f"{value:.1f}", 9, "right", INK, True)
            cursor += height + 12
        return starts

    start = nodes(links.sum(axis=1), 129, fuels, dict(Erdgas=GAS, Oel=INK, Elektro=PURPLE), True)
    end = nodes(links.sum(axis=0), 373, {k: v[0] for k, v in targets.items()},
                {k: v[1] for k, v in targets.items()}, False)
    t = np.linspace(0, 1, 80)
    for source in fuels:
        for target in targets:
            thickness = links.at[source, target]*scale
            if thickness == 0:
                continue
            y = start[source] + (end[target]-start[source]) * t*t*(3-2*t)
            ax.fill_between(129+244*t, y, y+thickness, fc=targets[target][1],
                            alpha=.61, edgecolor="white", lw=.4, zorder=1)
            start[source] += thickness
            end[target] += thickness
    line(0, 490, 510, 490)
    text(0, 507, "C   Overlap of interventions on surviving floor area", 10.5, bold=True)
    pathway_icon(ax, 452, 507, "Main", size=12)
    text(465, 507, "Main", 9.5, bold=True)
    pv = flows.pv_upgrade
    assert pv.dtype == bool
    colours = ["#30814C", "#BDC9D4"]
    text(0, 528, "Thermal", 8.5, bold=True)
    text(0, 539, "renovation", 8.5, bold=True)
    text(68, 528, "Heat supply", 8.5, bold=True)
    text(68, 539, "change", 8.5, bold=True)
    for j, title in enumerate(["Larger PV system", "Unchanged PV size"]):
        x = 138 + 116*j
        ax.barh(534, 8, left=x, height=8, color=colours[j])
        text(x+12, 534, title, 8.35)
    text(402, 534, "Larger PV", 8.3, "right", colours[0], True)
    text(467, 534, "Unchanged", 8.3, "right", INK, True)
    text(509, 534, "Total", 8.3, "right", INK, True)
    line(0, 548, 510, 548)
    grouped = area.groupby([renovation, heat, pv]).sum().unstack(fill_value=0)
    np.testing.assert_allclose(grouped.sum().sum(), area.sum())
    for i, ((ren, switch), row) in enumerate(grouped.sort_index(ascending=False).iterrows()):
        y = 560 + 19*i
        text(0, y, "Yes" if ren else "No", 8.8)
        text(68, y, "Yes" if switch else "No", 8.8)
        left = 138
        for j, value in enumerate([row.at[True], row.at[False]]):
            width = value * 209 / grouped.sum(axis=1).max()
            ax.barh(y, width, left=left, height=11, color=colours[j])
            text([402, 467][j], y, f"{value:.1f}", 8.8, "right", INK if j else colours[0], not j)
            left += width
        text(509, y, f"{row.sum():.1f}", 8.8, "right", INK, True)
    line(0, 629, 510, 629)
    text(0, 644, f"Each surviving area is counted once in C. Total area retained from 2024 is {area.sum():.1f} million m².", 8.6)


@styled
def flows(measures):
    """Show measures from the four V7 reconstructions on one common scale."""
    from matplotlib.patches import Rectangle
    from catalogue_views import sheet, tint
    from figure_style import pathway_icon
    from stock_inputs import PATHWAYS

    labels = list(PATHWAYS.values())
    cases = measures.pivot(index="pathway", columns="Massnahme", values="Flaeche_m2").loc[labels] / 1e6
    metrics = [("Neubaurate", "New construction", BLUE),
               ("Thermische Sanierungsrate", "Thermal renovation", TEAL),
               ("Versorgungswechselrate", "Heat supply change", ORANGE)]
    fig, ax, text, line = sheet(657)
    text(0, 9, "A   Stock transformations from 2024 to 2040", 10.5, bold=True)
    text(509, 9, "Million m² of net floor area", 8.7, "right", INK, True)
    left, width, limit = 217, 255, 400
    text(0, 33, "Stock scenario", 9, bold=True)
    text(112, 33, "Intervention", 9, bold=True)
    for i, name in enumerate(labels):
        y = 73 + i * 64
        ax.add_patch(Rectangle((0, y-31), 510, 62,
                               fc=tint(BLUE, .055 if i%2 == 0 else .015), lw=0, zorder=-2))
        line(0, y-32, 510, y-32)
        pathway_icon(ax, 10, y, name, size=16)
        text(24, y, name.replace("District heating", "District\nheating"), 9.6, bold=True)
        for j, (key, intervention, colour) in enumerate(metrics):
            v = cases.at[name, key]
            assert 0 <= v <= limit
            h = y + (j-1)*18
            text(112, h, intervention, 8.7)
            w = v*width/limit
            ax.add_patch(Rectangle((left, h-5), w, 10, fc=colour, lw=0))
            text(left+w+5, h, f"{v:.1f}", 9.2, colour=INK, bold=True)
    for tick in range(0, limit+1, 100):
        x = left + tick*width/limit
        text(x, 33, str(tick), 8.7, "center")
        ax.plot([x, x], [41, 297], color=GRID if tick else "#8A9DA9", lw=.65, zorder=-1)
    line(0, 297, 510, 297)
    _main_interventions(ax, text, line, table("interventions_v7_main"), cases.loc["Main"])
    return save(fig, "stock_transformation")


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


def wind(per_type, sector):
    from supplement_views import signal_shares
    return signal_shares(per_type, sector)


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
    """Show the same five Main allocations as the paired Main/Efficiency comparison."""
    from figure_style import pathway_icon

    def title_icon(ax, height):
        x, y = ax.transData.inverted().transform(ax.figure.transFigure.transform((.015, height)))
        pathway_icon(ax, x, y, "Main", size=11)

    paths = ["Reference", "Moderate", "Low", "Stress + retrofit", "Stress"]
    order = range(len(paths))
    main = results.query("pathway == 'Main'")
    assert len(main) == 4*len(paths)
    fig, axes = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(7.08, 4.65))
    fig.subplots_adjust(left=.202, right=.99, top=.857, bottom=.208, hspace=.20, wspace=.12)
    fig.text(.04, .95, "Main 2040   ·   Residential heat supply and PV allocation", fontsize=10.4, weight="bold")
    for ax, ((hp, dh), group) in zip(axes.flat, main.groupby(["house_target_pct", "dense_target_pct"])):
        g = group.set_index("pv_path").loc[paths]
        for i, r in enumerate(g.itertuples()):
            ax.plot([r.pv_TWh, r.demand_TWh], [i, i], color="#849398", lw=2, zorder=1)
        ax.scatter(g.pv_TWh, order, marker="D", s=32, color=PV, label="On-site PV generation", zorder=2)
        ax.scatter(g.demand_TWh, order, s=34, color=PURPLE, label="Gross building electricity demand", zorder=3)
        ax.set(yticks=order, yticklabels=paths, ylim=(len(paths)-.5, -.5), xlim=(10, 45))
        ax.tick_params(labelsize=8.7)
        if ax in axes[0]:
            ax.set_title(f"Dense housing · {dh:.0f}% district heat target", fontsize=8.75, pad=6)
        if ax in axes[:, 0]:
            ax.set_ylabel(f"Houses · {hp:.0f}% HP", fontsize=8.7, labelpad=5, weight="bold")
        ax.grid(axis="x")
    title_icon(axes[0, 0], .96)
    fig.text(.596, .103, "Annual electricity (TWh/year)", fontsize=8.7, ha="center")
    fig.legend(*axes.flat[0].get_legend_handles_labels(), loc="lower center", ncol=2, fontsize=8.7)
    heat = save(fig, "pv_heat_sensitivity")

    fig, axes = plt.subplots(1, 3, figsize=(7.08, 2.9), sharey=True)
    fig.subplots_adjust(left=.171, right=.98, top=.737, bottom=.245, wspace=.16)
    fig.text(.04, .927, "Main 2040   ·   On-site PV sizing by intervention cohort", fontsize=10.4, weight="bold")
    fig.text(.985, .927, "Share of cohort NFA (%)", fontsize=8.7, ha="right", weight="bold")
    for ax, cohort in zip(axes, ["New", "Renovated", "Other existing"]):
        data = pvshares.query("pathway=='Main' and cohort==@cohort").set_index("pv_path").loc[paths]
        area = data.area_million_m2
        np.testing.assert_allclose(area, area.iloc[0])
        left = np.zeros(len(data))
        for label, colour in zip(["PV0", "PV30", "PV70", "PV90"], [PALE, *PV_LEVELS]):
            ax.barh(order, data[label], left=left, color=colour, label=label, height=.7)
            left += data[label].to_numpy()
        np.testing.assert_allclose(left, 100)
        ax.set_title(f"{cohort}\n{area.iloc[0]:.1f} million m² NFA", fontsize=8.7, pad=5)
        ax.set(xlim=(0, 100), xticks=[0, 25, 50, 75, 100], yticks=order, yticklabels=paths, ylim=(len(paths)-.5,-.5))
        ax.tick_params(labelsize=8.7)
    title_icon(axes[0], .945)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, fontsize=8.7)
    return heat, save(fig, "pv_cohort_mix")


@styled
def matrix_grid(matrix):
    fig, axes = plt.subplots(2,3,figsize=(7.45,5),sharex=True,sharey=True,layout="constrained")
    colors = {"V1":TEAL,"V2":ORANGE}
    for (area,demolition),ax in zip([(a,d) for a in ["NGRP","UBA"] for d in ["A020","A010","A005"]],axes.flat):
        panel = matrix[(matrix.area==area)&(matrix.demolition==demolition)]
        for row in panel.itertuples():
            x = ["P00","P15","P30"].index(row.pv)
            offset = (0.09 if row.supply=="V2" else -0.09)+(0.035 if row.untreated=="U06" else -0.035)
            ax.scatter(x+offset,row.balance_TWh,marker="o" if row.envelope=="S55" else "^",
                       edgecolors=colors[row.supply],facecolors=colors[row.supply] if row.untreated=="U06" else "none",s=27)
        ax.axhline(0,color=INK,lw=.8)
        name = {"NGRP": "998.3", "UBA": "960.1"}[area]
        ax.set_title(f"{name} M m² · {int(demolition[1:])/100:g}%/yr", fontsize=9.5)
        ax.set_xticks(range(3),["45%","60%","75%"])
        ax.grid(axis="y",alpha=.9)
    fig.supxlabel("Floor area assigned to the no-PV configuration")
    fig.supylabel("On-site PV minus building demand (TWh/year)")
    return save(fig, "matrix_balances")


@styled
def contrasts(pairs):
    labels = {"area":"Smaller stock area", "demolition":"Demolition 0.20% to 0.05%",
              "untreated":"Untreated share 6.4% to 0%", "envelope":"Insulation 50:50 to 80:20",
              "supply":"Heat supply V1 to V2", "P15":"No-PV area 45% to 60%", "P30":"No-PV area 45% to 75%"}
    groups = pairs.factor.where(pairs.factor.ne("pv"), pairs.alternative.str.rsplit("_",n=1).str[-1])
    changes = pairs.groupby(groups).balance_TWh.agg(["min","median","max"]).reindex(labels).dropna()
    fig, axes = plt.subplots(1, 2, figsize=(7.45, 4.1), sharey=True, layout="constrained")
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
    from supplement_views import flex_scatter
    return flex_scatter(delta)
