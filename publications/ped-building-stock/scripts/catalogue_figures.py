"""Print figures for notebook 03 section 7. Read archived model outputs and national projections."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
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
        ("Simulate", BLUE, "10 geometries, seven design dimensions",
         f"{base.configurations:,.0f} configurations × 8,760 hours in PEXL"),
        ("Classify", BLUE, "Annual balance per m² of net floor area (NFA)",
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
        ax.text(.26,y+.138,a,va="center",fontsize=10.4,weight="bold")
        ax.text(.26,y-.145,b,va="center",fontsize=9.6)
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
            ax.scatter(100*g.strom_positiv, y-.135, c=PURPLE, s=22, label="Electricity", zorder=3)
            ax.scatter(100*g.pe_positiv, y+.135, c=PRIMARY, s=21, marker="D", label="Primary energy", zorder=3)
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


@styled
def mapping():
    df=table("detached_mapping")
    assert set(df.mapping)=={"Split","Baseline"} and not df.duplicated(["mapping","stock"]).any()
    assert df.groupby("mapping").size().eq(48).all()
    fig, axes=plt.subplots(2,1,figsize=(WIDTH,5.25))
    fig.subplots_adjust(left=.295,right=.965,top=.906,bottom=.12,hspace=1)
    for a in axes:
        a.grid(axis="x")
        a.spines["left"].set_visible(False)
        a.tick_params(labelsize=9.5)
    a,b=axes
    fig.text(.01,.945,"(A)  Every roof 30% covered, original electricity demand",weight="bold",fontsize=11)
    fig.text(.01,.477,"(B)  Fixed PV capacity, electricity demand adjusted to 30 TWh/year",weight="bold",fontsize=11)
    a.axvline(0,color=INK,lw=1.5)
    a.set(xlim=(-3,3),ylim=(1.5,-.5),yticks=[0,1],yticklabels=["Reference","Split by height"],
          xlabel="Annual electricity balance (TWh/year)")
    b.set(xlim=(26,39),ylim=(3.6,-.6),yticks=range(4),
          yticklabels=["Reference, low first","Reference, tall first","Split, low first","Split, tall first"],
          xlabel="Share of NFA with an electricity surplus (%)")
    b.axhline(1.5,color=GRID,lw=1)
    def mark(ax,vals,y,col):
        ax.scatter(vals,y+np.linspace(-.19,.19,len(vals)),s=10,color=col,alpha=.60)
        ax.vlines(vals.median(),y-.32,y+.32,color=INK,lw=2.2)
    for j,key in enumerate(["Baseline","Split"]):
        v=df.loc[df.mapping.eq(key)].sort_values("stock")
        mark(a,v.PV30_gap_TWh,j,[ORANGE,TEAL][j])
        for k,priority in enumerate(["Low-rise","Tall"]):
            mark(b,v[priority],2*j+k,[BLUE,TEAL][k])
    return save(fig,"catalogue_mapping")


def draw():
    from catalogue_comparison import stock_path, roof_example, matched_changes, scenarios
    from benchmarks import user_threshold_figure
    plots = {"catalogue_workflow": workflow(), "catalogue_stock_path": stock_path(),
             "catalogue_roofs": roof_example(), "catalogue_pairs": pairs(),
             "catalogue_changes": matched_changes(), "catalogue_geometry": geometry(),
             "catalogue_scenarios": scenarios(), "catalogue_mapping": mapping(),
             "user_electricity_threshold": user_threshold_figure(table("user_electricity_threshold"))}
    # Figure 3 uses the existing V5/V7 model export displayed in section 6.
    build = ROOT / "_preview/build"
    build.mkdir(parents=True, exist_ok=True)
    for name, plot in plots.items():
        plot.savefig(build / f"{name}.png", dpi=370, bbox_inches="tight")
    return tuple(plots.values())
