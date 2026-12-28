"""Style cell shared by the example notebooks (the same look as the figures of the article)."""

STYLE = """BLUE, ORANGE, GREEN, YELLOW, PURPLE, OLIVE, PETROL, RED = SERIES = [
    "#4f7cac", "#ee7d1c", "#4f9d7f", "#fdc02f", "#9583c0", "#5f7d35", "#1c6e78", "#e0282b"]
LIGHT, GRAY, INK = "#9dbcdb", "#8494a8", "#111111"
LEVEL_COLOR = {"recommended": GREEN, "caution": YELLOW, "not recommended": RED}
import logging; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)      # Times is not installed everywhere
plt.rcParams.update({
    "font.family": ["Times New Roman", "Liberation Serif", "STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix", "font.size": 10.5,
    "figure.titleweight": "bold", "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10.5, "axes.labelweight": "bold", "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8, "axes.grid": True, "axes.axisbelow": True, "grid.color": "#e2e2e2", "grid.linewidth": 0.6,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9.5,
    "legend.frameon": False, "patch.force_edgecolor": True, "patch.edgecolor": INK, "patch.linewidth": 0.6, "figure.dpi": 110,
    "axes.prop_cycle": plt.cycler(color=SERIES)})"""
