"""Print figures for notebook 03 section 7. Read archived model outputs and national projections."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from catalogue_views import paired_sets, distributions
from figure_style import ROOT, BLUE, TEAL, ORANGE, PURPLE, INK, GRID, save, styled
from paper_figures import GEOMETRIES, PRIMARY, table
from stock_inputs import BASE

WIDTH = 7.05  # inches, intended for a 180 mm two-column layout


@styled
def workflow():
    base = table("stock_v7").set_index("scenario").loc[BASE]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.95))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 1), ylim=(0, 4))
    ax.axis("off")
    rows = [
        ("Simulate", BLUE, "Geometry · envelope · heat supply · PV coverage",
         "Control · climate · thermal mass   /   43,200 configurations"),
        ("Classify", BLUE, "8,760 hours → annual balance per m² of net floor area (NFA)",
         "Test electricity and primary energy separately before aggregation"),
        ("Weight", TEAL, f"2024 census: {base.nfa_million_m2:.1f} million m² of NFA",
         f"Assign area to {base.occupied:,.0f} configurations and retain both signs"),
        ("Compare", TEAL, "Four pathways to 2040 and a separate allocation test",
         "Compare energy totals and the NFA share with a surplus")]
    for i, (head, colour, a, b) in enumerate(rows):
        y = 3.5-i
        ax.add_patch(Rectangle((.01,y-.397),.98,.794,facecolor=colour,alpha=.065))
        ax.add_patch(Rectangle((.01,y-.397),.007,.794,facecolor=colour))
        ax.text(.038,y,f"{i+1}  {head}",va="center",color=colour,fontsize=11,weight="bold")
        ax.text(.26,y+.138,a,va="center",fontsize=9.6,weight="bold")
        ax.text(.26,y-.145,b,va="center",fontsize=9.35)
        if i<3:
            ax.annotate("",xy=(.105,y-.728),xytext=(.105,y-.28),
                        arrowprops=dict(arrowstyle="-|>",lw=1.6,color=colour))
    return save(fig,"catalogue_workflow")


@styled
def pairs():
    data = table("positive_energy_shares_summary")
    systems = {"WP_Luft":"Air-source HP", "WP_Sole":"Ground-source HP",
               "WP_Sole_fc":"Ground HP, free cooling", "WP_Wasser":"Groundwater HP",
               "FW_Wien":"Vienna district heat", "FW_erneuerbar":"Renewable district heat",
               "Biomasse":"Biomass", "Erdgas":"Gas", "Oel":"Oil", "Elektro":"Direct electric"}
    fig, axes = plt.subplots(2, 4, figsize=(WIDTH, 7.6), sharex=True, sharey="row")
    fig.subplots_adjust(left=.258, right=.985, bottom=.08, top=.88, hspace=.45, wspace=.16)
    rows = [(GEOMETRIES, ["0.0","0.3","0.7","0.9"], ["0%", "30%", "70%", "90%"]),
            (systems, ["unsaniert","10 cm","20 cm","30 cm"], ["Original","10 cm","20 cm","30 cm"])]
    y = np.arange(10)
    for row, (labels, levels, titles) in enumerate(rows):
        for ax, level, title in zip(axes[row], levels, titles):
            g = data[data.spalte.eq(level)].pivot(index="zeile",columns="kriterium",values="anteil").loc[list(labels)]
            ax.set(yticks=y, yticklabels=list(labels.values()), ylim=(9.5,-.5),
                   xticks=[0,50,100], xlim=(-10,112))
            ax.set_title(title, fontsize=10)
            ax.tick_params(labelbottom=True, labelsize=9.5)
            ax.grid(axis="x")
            ax.hlines(y, 0, 100, colors=GRID, lw=.7)
            if row == 0:
                for j, key in enumerate(labels):
                    ax.axhspan(j-.5,j+.5,color=BLUE if key.startswith("NiWo") else ORANGE,
                               alpha=.035+.016*int(key[-2]),lw=0)
            ax.scatter(100*g.strom_positiv, y-.135, c=PURPLE, s=23, label="Electricity", zorder=3)
            ax.scatter(100*g.pe_positiv, y+.135, facecolor="white",edgecolor=PRIMARY, s=20, marker="D", label="Primary energy", zorder=3)
    fig.text(.01,.95,"(A)  Geometry and roof coverage", weight="bold", fontsize=10.5)
    fig.text(.01,.465,"(B)  Heat supply and envelope package", weight="bold", fontsize=10.5)
    fig.legend(*axes[0,0].get_legend_handles_labels(), loc="upper right", ncol=2,
               bbox_to_anchor=(1,.99), fontsize=9.5, columnspacing=.7, handletextpad=.1)
    fig.supxlabel("Share of configurations with an annual surplus (%)", x=.61, fontsize=10)
    return save(fig,"catalogue_pairs")


@styled
def geometry():
    g = table("electricity_by_geometry")
    order = [k for k in GEOMETRIES if k not in ("EFH_1G","RH_2G")]
    fig,axes = plt.subplots(1,2,figsize=(WIDTH,4.35),sharex=True,sharey=True)
    fig.subplots_adjust(left=.226,right=.992,top=.81,bottom=.18,wspace=.10)
    y = np.arange(len(order))
    for ax,(year,vals) in zip(axes,g.groupby("year")):
        v=vals.set_index("geometry").loc[order]
        for j,key in enumerate(order):
            ax.axhspan(j-.5,j+.5,color=BLUE if key.startswith("NiWo") else ORANGE,
                       alpha=.035+.016*int(key[-2]),lw=0)
        ax.barh(y,v.deficit,color=ORANGE,height=.58,label="Deficit")
        ax.barh(y,v.surplus,color=TEAL,height=.58,label="Surplus")
        ax.axvline(0,color=INK,lw=1.5)
        ax.set(yticks=y,yticklabels=[GEOMETRIES[k] for k in order],ylim=(7.5,-.5))
        ax.tick_params(labelsize=9.5)
        ax.set_title(f"{int(year)}    {v.surplus.sum()+v.deficit.sum():+.1f} TWh/year",loc="left",fontsize=10.5)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=2,fontsize=10)
    fig.supxlabel("Annual electricity balance (TWh/year)",x=.60,fontsize=10.5)
    return save(fig,"catalogue_geometry")


def draw():
    from catalogue_comparison import stock_path, roof_example, matched_changes, scenarios
    from catalogue_release import export
    from benchmarks import user_threshold_figure, allocation_plot
    from paper_figures import cohorts
    from figure_style import TABLES, style_supplement
    import pandas as pd
    df, areas = export()
    plots = {"catalogue_workflow": workflow(), "catalogue_stock_path": stock_path(),
             "catalogue_roofs": roof_example(),
             "catalogue_distributions": distributions(df, areas),
             "catalogue_changes": matched_changes(), "catalogue_geometry": geometry(),
             "catalogue_scenarios": scenarios(), "catalogue_mapping": paired_sets(),
             "catalogue_pairs": pairs(),
             "user_electricity_threshold": user_threshold_figure(table("user_electricity_threshold"))}
    for fig in cohorts(table("pv_heat_sensitivity"), table("pv_cohort_shares")):
        plt.close(fig)
    plt.close(allocation_plot(pd.read_csv(TABLES / "pv_site_balance.csv.gz")))
    style_supplement()
    # Figure 3 uses the existing V5/V7 model export displayed in section 6.
    build = ROOT / "_preview/build"
    build.mkdir(parents=True, exist_ok=True)
    for name, plot in plots.items():
        plot.savefig(build / f"{name}.png", dpi=370, bbox_inches="tight")
    return tuple(plots.values())
