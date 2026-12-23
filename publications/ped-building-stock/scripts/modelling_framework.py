"""Three model scales. Numeric annotations use the archived V5 mapping export."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from figure_style import TABLES, BLUE, TEAL, ORANGE, INK, save, styled


@styled
def framework():
    summary = pd.read_csv(TABLES / "stock_mapping_summary.csv")
    if set(summary.scenario) != {"Bestand_2024_v5red"}:
        raise ValueError("Check the stock version before updating the schematic")
    values = summary.set_index(["group", "quantity"]).value
    area = values["weights", "nfa_total"]
    np.testing.assert_allclose(area, values["statistics", "nfa_total"])
    np.testing.assert_allclose(values["weights", "gfa_total"], 1.25*area)
    total = values["weights", "configurations_total"]
    count = values["weights", "configurations_weighted"]
    rows = [
        (BLUE, "1   Building configurations",
         [("Archetype library", f"{total:,.0f} combinations\nof seven input dimensions"),
          ("Hourly simulation", "PEXL heat and power flows\n8,760 hours per year"),
          ("Annual indicators", "Demand, rooftop PV and\nbalances per m² of NFA")]),
        (TEAL, "2   Austrian building stock",
         [("2024 floor area", f"{area/1e6:.1f} million m² of NFA\nby use, height, age and region"),
          ("Stock weights", f"{count:,.0f} configurations with\npositive NFA in 2024"),
          ("Weighted totals", "Annual energy flows and NFA\nmeeting each surplus criterion")]),
        (ORANGE, "3   National comparison",
         [("2040 pathways", "Construction, renovation,\nheat supply and PV uptake"),
          ("National projections", "Transition, WEM and WAM\nDemand and total PV output"),
          ("Sector contribution", "Electricity demand gap and\nPV required at other sites")])]
    fig, ax = plt.subplots(figsize=(10.5, 5.35), layout="constrained")
    ax.set(xlim=(0, 3), ylim=(0, 3))
    ax.axis("off")

    def arrow(start, end):
        ax.annotate("", xy=end, xytext=start, arrowprops=dict(
            arrowstyle="-|>", color=INK, lw=1.3, shrinkA=1, shrinkB=1))

    for i, (colour, title, cells) in enumerate(rows):
        y = 2 - i
        ax.text(.01, y+.83, title, color=colour, weight="bold", fontsize=12)
        for j, (head, detail) in enumerate(cells):
            x = .01 + j*1.03
            ax.add_patch(Rectangle((x, y+.05), .92, .68, facecolor=colour, alpha=.075))
            ax.plot([x, x+.92], [y+.73]*2, color=colour, lw=1.7)
            ax.text(x+.46, y+.53, head, ha="center", color=colour, weight="bold")
            ax.text(x+.46, y+.255, detail, ha="center", va="center", linespacing=1.35)
            if j < 2 and (i < 2 or j == 1):
                arrow((x+.93, y+.39), (x+1.02, y+.39))
    for y in (1, 2):
        arrow((2.53, y+.04), (2.53, y-.26))
    # Pathway targets feed the stock weights, independently of the UBA benchmarks.
    arrow((.88, .74), (1.19, 1.04))
    return save(fig, "modelling_framework")


if __name__ == "__main__":
    framework()
