"""Paper graphics. Keep style local to each figure, also in interactive notebooks."""
from functools import wraps
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "results/figures"

INK, BLUE, TEAL, ORANGE = "#182F42", "#305C91", "#00796E", "#B65222"
GOLD, PURPLE, PALE, GRID = "#E8AE43", "#735991", "#DCE6ED", "#D5DFE5"
SITE = [TEAL, "#87B9A6", GOLD, PURPLE]
PRIORITY = {"Low-rise": BLUE, "Uniform": TEAL, "Tall": ORANGE}
STYLE = {
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.labelcolor": INK, "axes.edgecolor": "#A9BCC6", "axes.linewidth": .8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlepad": 10,
    "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "xtick.major.size": 3, "ytick.major.size": 0, "legend.fontsize": 9,
    "legend.frameon": False, "grid.color": GRID, "grid.linewidth": .7,
    "svg.fonttype": "none", "savefig.facecolor": "white",
    "figure.constrained_layout.w_pad": .11, "figure.constrained_layout.h_pad": .10,
}


def styled(func):
    @wraps(func)
    def draw(*args, **kwargs):
        with plt.rc_context(STYLE):
            return func(*args, **kwargs)
    return draw


def save(fig, name, *, png=False):
    """Stable vector exports. Refresh existing raster alternatives alongside them."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / (name + ".svg")
    with plt.rc_context({"svg.hashsalt": name, "svg.fonttype": "none"}):
        fig.savefig(path, metadata={"Date": None}, bbox_inches="tight")
        lines = path.read_text(encoding="utf8").splitlines()
        path.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf8")
        if png or path.with_suffix(".png").exists():
            fig.savefig(path.with_suffix(".png"), dpi=220, bbox_inches="tight")
    return fig


def library_style(fig, size):
    """Style the live Matplotlib artists returned by the stock model before export."""
    from matplotlib.colors import LinearSegmentedColormap, to_hex, to_rgba
    from matplotlib.lines import Line2D
    from matplotlib.collections import Collection
    from matplotlib.patches import Patch

    colours = {"#405d77": BLUE, "#c36532": ORANGE, "#e9be4e": GOLD,
               "#6b8e5a": TEAL, "#7a2e1a": PURPLE, "#bdbdbd": "#A7B7C2"}
    ramp = LinearSegmentedColormap.from_list("attainment", ["#F5F9FC", "#8BC8C0", TEAL, INK])
    fig.set_size_inches(*size)
    for ax in fig.axes:
        ax.tick_params(labelsize=8)
        ax.xaxis.label.set_size(9)
        ax.yaxis.label.set_size(9)
        title = ax.get_title(loc="left")
        if title:
            ax.set_title(title, fontsize=9.5, loc="left")
        for im in ax.images:
            im.set_cmap(ramp)
            for cell in ax.texts:
                cell.set_fontsize(9)
                cell.set_color("white" if float(cell.get_text()) >= 54 else INK)
    for legend in [*fig.legends, *(ax.get_legend() for ax in fig.axes)]:
        if legend:
            for label in legend.get_texts():
                label.set_size(8)
    for line in fig.findobj(Line2D):
        for attr in ("color", "markerfacecolor", "markeredgecolor"):
            old = getattr(line, "get_" + attr)()
            if isinstance(old, str) and old.lower() in colours:
                getattr(line, "set_" + attr)(colours[old.lower()])
    for item in fig.findobj(lambda a: isinstance(a, (Collection, Patch))):
        for attr in ("facecolor", "edgecolor"):
            rgba = getattr(item, "get_" + attr)()
            if isinstance(item, Collection):
                if len(rgba) != 1:
                    continue
                rgba = rgba[0]
            key = to_hex(rgba)
            if key in colours:
                getattr(item, "set_" + attr)(to_rgba(colours[key], rgba[3]))
    return fig
