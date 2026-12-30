"""Paper views of heating, services and PV. Reuse the stock model's artists and data."""
import sys

import matplotlib.pyplot as plt
from matplotlib.colors import to_hex
from matplotlib.lines import Line2D
import numpy as np
from figure_style import (BLUE, ENVELOPE, GRID, INK, ORANGE, PURPLE, PV_LEVELS,
                          TABLES, save, styled)
from paper_figures import GEOMETRIES, table
from stock_inputs import MODEL, SIMULATION

sys.path.insert(0, str(MODEL / "modell"))
import gebaeudepool as gp


def type_band(ax, name, x=None):
    colour = BLUE if name.startswith("NiWo") else ORANGE
    alpha = .033+.017*int(name[-2])
    if x is None:
        ax.axhspan(0, ax.get_ylim()[1], color=colour, alpha=alpha, lw=0, zorder=-2)
    else:
        ax.axvspan(x-.47, x+.47, color=colour, alpha=alpha, lw=0, zorder=-2)


@styled
def heating():
    """Rebuild the original ten panels, including the OBJ icons and reference ranges."""
    ref = gp.lade_hwb_gesamt(TABLES/"heating_demand_plausibility_summary.csv")
    comparison = table("heating_demand_plausibility_v5_v7_summary").set_index(ref.index.names)
    assert len(ref) == len(comparison) == 90
    np.testing.assert_allclose(ref.modell_median, comparison.loc[ref.index, "modell_median_v7"], atol=.001)
    other = comparison[["modell_median_v5"]].rename(columns={"modell_median_v5": "modell_median"})
    shapes = gp.lade_kubaturen(MODEL/"data/referenz/geometrie/archetypes_all.obj")
    plot = gp.abbildung_hwb_gesamt(ref, skala="linear", kubaturen=shapes, zusatz=other,
                                   label="V7 median", zusatz_label="V5 median")
    plot.set_size_inches(7.10, 5.85)
    assert [a.get_title(loc="left") for a in plot.axes] == list(GEOMETRIES)
    for ax, (key, name) in zip(plot.axes, GEOMETRIES.items()):
        title = name.replace("Apartment block", "Apartment\nblock")
        ax.set_title(title, fontsize=8.1, weight="bold", loc="left", pad=5, linespacing=1)
        type_band(ax, key)
        ax.tick_params(axis="both", labelsize=7.1)
        ax.tick_params(axis="y", pad=1.5)
        ax.tick_params(axis="x", pad=2)
        ax.grid(axis="y", alpha=.45)
        if ax.get_ylabel():
            ax.set_ylabel("Heating demand (kWh/m² GFA per year)", fontsize=7.55)
    for item in plot.legends[0].get_texts():
        item.set_fontsize(7.35)
    return save(plot, "heating_demand_plausibility_linear_v5_v7", png=False)


def restyle_panel(ax, geom, title, colours, legend=False):
    """Update each median and its percentile segment together on an existing axis."""
    ax.set_title(title, fontsize=8.45, loc="left", pad=7)
    ax.grid(axis="y", alpha=.57)
    ax.yaxis.label.set_size(7.8)
    ax.tick_params(axis="y", labelsize=7.4, pad=2)
    ax.tick_params(axis="x", labelsize=7.25, pad=2)
    if geom:
        keys = [item.get_text() for item in ax.get_xticklabels()]
        assert keys == list(GEOMETRIES)
        ax.set_xticks(range(len(keys)), [GEOMETRIES[k] for k in keys], rotation=90)
        ax.set_xlim(-.52, len(keys)-.48)
        for i, g in enumerate(keys):
            type_band(ax, g, i)
    for marker in ax.lines:
        old = to_hex(marker.get_color())
        marker.set_color(colours[old])
        if to_hex(marker.get_markerfacecolor()) != "#ffffff":
            marker.set_markerfacecolor(colours[old])
    for segment in ax.collections:
        segment.set_color(colours[to_hex(segment.get_edgecolors()[0])])
    if legend:
        handles, labels = ax.get_legend_handles_labels()
        ax.legend(handles, [s.replace("Unrefurbished", "Original") for s in labels],
                  loc="upper right", fontsize=7, handlelength=1, handletextpad=.2)


@styled
def demand_panels():
    """Use the archived matched simulations with separate exports for V7 and V5/V7."""
    def source(path):
        return gp.lade_parquet(path, gp.ERGEBNIS_SPALTEN)
    v7 = source(SIMULATION)
    pairs = gp.vergleich_paaren(source(SIMULATION.with_name("scenarios_v5.parquet")), v7, "v5", "v7")
    assert len(pairs) == 43200
    raw = gp.abbildung_kennwerte(gp.ergebnisdaten(v7))
    both = gp.abbildung_kennwerte_vergleich(pairs)
    envelope = dict(zip(["#7a7a7a", "#c36532", "#e9be4e", "#405d77"], ENVELOPE.values()))
    roof = dict(zip(["#e9be4e", "#c36532", "#7a2e1a"], PV_LEVELS))
    for plot, height in [(raw, 4.65), (both, 4.65)]:
        plot.set_size_inches(7.10, height)
        restyle_panel(plot.axes[0], True, "A   Space heating", envelope, legend=plot is raw)
        restyle_panel(plot.axes[1], False, "B   Electricity demand", {"#405d77": PURPLE})
    restyle_panel(raw.axes[2], True, "C   Roof PV", roof, legend=True)
    for ax in (raw.axes[0], raw.axes[2]):
        ax.get_legend().remove()
    keys = [Line2D([], [], color=c, marker="s", markersize=5, lw=0, label=k)
            for k, c in ENVELOPE.items()]
    keys += [Line2D([], [], color=c, marker="o", markersize=4, lw=0, label=f"{p}% roof")
             for p, c in zip((30, 70, 90), PV_LEVELS)]
    raw.legend(handles=keys, loc="outside lower center", ncol=7, fontsize=7.8,
               handlelength=.85, columnspacing=1.45)
    both.legends[0].remove()
    handles = [Line2D([], [], color=INK, marker="o", mfc=face, markersize=4, lw=0, label=lab)
               for lab, face in [("V5", "white"), ("V7", INK)]]
    handles += [Line2D([], [], color=c, marker="s", markersize=5, lw=0, label=name)
                for name, c in ENVELOPE.items()]
    both.legend(handles=handles, loc="outside lower center", ncol=6, fontsize=8, handlelength=.85)
    return (save(raw, "energy_demand_and_pv", png=False),
            save(both, "energy_demand_and_pv_v5_v7", png=False))
