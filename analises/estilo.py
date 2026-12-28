"""Chart style of the paper figures: Times, boxed axes, ticks inside, joined panels, outlined bars, density scatter.

Import after `common` (it replaces the rcParams). DSSAT is always blue and AquaCrop always orange.
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap

RED, BLUE, YELLOW, GREEN, ORANGE = "#e0282b", "#4f7cac", "#fdc02f", "#4f9d7f", "#ee7d1c"
PURPLE, BEIGE, GREY, NAVY, PETROL, OLIVE = "#9583c0", "#bf9d77", "#8494a8", "#1d4b8f", "#1c6e78", "#5f7d35"
INK, INK2, GRID, AXIS = "#111111", "#444444", "#e2e2e2", "#333333"
OCEAN, LAND, BORDER, GRATICULE = "#e8eef3", "#f2f1ec", "#b9b8b0", "#9b9a92"
MODEL = {"dssat": BLUE, "aquacrop": ORANGE}
LIGHT = {"dssat": "#c5d4e5", "aquacrop": "#fad3b0"}
NAME = {"dssat": "DSSAT", "aquacrop": "AquaCrop"}
LEVEL = {"recommended": GREEN, "caution": YELLOW, "not recommended": RED}
DASH, DOT = (0, (5, 3)), (0, (1, 1.6))
ERROR = LinearSegmentedColormap.from_list("error", ["#cce3fd", "#84b9f3", "#4f8cc4", "#fbcfb4", "#f47230", "#a82527"])
SHIFT = LinearSegmentedColormap.from_list("shift", ["#b5440f", "#f6a66f", "#ffffff", "#8fb3d9", "#1d4b8f"])
CHANGE = LinearSegmentedColormap.from_list("change", ["#a82527", "#ec6a5e", "#f5b9b2", "#ffffff", "#a9cbe8", "#4f8cc4", "#0f4a96"])

RC = {
    "font.family": ["Times New Roman", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 9, "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.labelsize": 9.5, "axes.labelweight": "bold",
    "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5, "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.spines.top": True,
    "axes.spines.right": True, "axes.grid": False, "xtick.direction": "in", "ytick.direction": "in",
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "xtick.major.width": 0.7,
    "ytick.major.width": 0.7, "xtick.major.size": 3, "ytick.major.size": 3, "legend.frameon": False,
    "legend.fontsize": 8.5, "savefig.facecolor": "white", "savefig.dpi": 400, "figure.dpi": 150}
plt.rcParams.update(RC)


def num(v, d=2):
    """Number with a typographic minus."""
    return f"{round(v, d) + 0.0:.{d}f}".replace("-", "−")


def letter(ax, i, text="", x=.03, y=.97, **k):
    """Bold panel letter (and name) inside the panel."""
    ax.text(x, y, f"({'abcdefghijklmnopqrstuvwxyz'[i]}) {text}".strip(), transform=ax.transAxes, ha="left", va="top",
            **{**dict(fontweight="bold", fontsize=9.5, zorder=30), **k})


def bar_value(ax, x, y, text, horizontal=False, inside=True, color=INK, fs=8, pad=.02):
    """Bold value at the end of a bar, inside or outside it."""
    span = np.ptp(ax.get_xlim() if horizontal else ax.get_ylim()) * pad
    v = (x if horizontal else y) + (-span if inside else span)
    if horizontal:
        ax.text(v, y, text, ha="right" if inside else "left", va="center", fontsize=fs, fontweight="bold", color=color)
    else:
        ax.text(x, v, text, ha="center", va="top" if inside else "bottom", fontsize=fs, fontweight="bold", color=color)


def violin(ax, x, v, color, w=.36, seed=0, limits=None, n=700, mean=True):
    """Half violin (left), box of the quartiles with 5-95 % whiskers (centre), points (right), white square: mean."""
    from scipy.stats import gaussian_kde

    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    lo, hi = limits or (v.min(), v.max())
    y = np.linspace(lo, hi, 300)
    k = gaussian_kde(v[(v >= lo) & (v <= hi)])(y)
    k = k / k.max() * w
    ax.fill_betweenx(y, x - .07 - k, x - .07, color=color, alpha=.75, lw=0, zorder=2)
    ax.plot(np.r_[x - .07, x - .07 - k, x - .07], np.r_[lo, y, hi], color=INK, lw=.5, zorder=3)
    q5, q1, q2, q3, q95 = np.percentile(v, [5, 25, 50, 75, 95])
    ax.plot([x, x], [q5, q95], color=INK, lw=.8, zorder=3)
    ax.bar(x, q3 - q1, .085, bottom=q1, color=color, ec=INK, lw=.7, zorder=4)
    ax.plot([x - .042, x + .042], [q2, q2], color=INK, lw=1.4, zorder=5)
    if mean:
        ax.plot(x, v.mean(), "s", ms=3.4, mfc="white", mec=INK, mew=.6, zorder=6)
    r = np.random.default_rng(seed)
    s = r.choice(v[(v >= lo) & (v <= hi)], min(n, len(v)), replace=False)
    ax.scatter(x + .08 + r.uniform(0, w * .8, len(s)), s, s=2.2, color=color, alpha=.5, lw=0, zorder=2)


def density(ax, x, y, lim, bins=110):
    """Relative density of the points (log colour), 1:1 line and regression line. Returns the image."""
    from matplotlib.colors import LogNorm

    x, y = np.asarray(x, float), np.asarray(y, float)
    h, ex, ey = np.histogram2d(x, y, bins=bins, range=[lim, lim])
    h = np.where(h > 0, h / h.max(), np.nan)
    im = ax.pcolormesh(ex, ey, h.T, cmap="turbo", norm=LogNorm(1e-3, 1), rasterized=True, zorder=2)
    ax.plot(lim, lim, color=INK, lw=.9, ls=DASH, zorder=4)
    b, a = np.polyfit(x, y, 1)
    t = np.array(lim, float)
    ax.plot(t, a + b * t, color=RED, lw=1.1, zorder=4)
    ax.set(xlim=lim, ylim=lim)
    return im


def world(ax, xlim=(-130, 155), ylim=(-50, 66), step=(40, 20)):
    """Boxed world map: ocean, land, borders and dashed graticule with degree labels."""
    from common import draw_land

    def degrees(v, positive, negative):
        return "0°" if v == 0 else f"{abs(v)}°{positive if v > 0 else negative}"

    ax.set_facecolor(OCEAN)
    draw_land(ax, color=LAND, edge=BORDER)
    xs = [v for v in range(-160, 181, 20) if xlim[0] < v < xlim[1] and v % step[0] == 0]
    ys = [v for v in range(-80, 81, 10) if ylim[0] < v < ylim[1] and v % step[1] == 0]
    for v in xs:
        ax.axvline(v, color=GRATICULE, lw=.35, ls=DASH, zorder=1)
    for v in ys:
        ax.axhline(v, color=GRATICULE, lw=.35, ls=DASH, zorder=1)
    ax.set_xticks(xs, [degrees(v, "E", "W") for v in xs])
    ax.set_yticks(ys, [degrees(v, "N", "S") for v in ys])
    ax.tick_params(labelsize=8, length=2.5)
    ax.set(xlim=xlim, ylim=ylim, aspect="equal")


def steps(cmap, bounds, extend="neither"):
    """Discrete colours: (colormap, norm) for the class limits."""
    return cmap, BoundaryNorm(bounds, cmap.N, extend=extend)


def colorbar(fig, im, ax, label, **k):
    cb = fig.colorbar(im, ax=ax, **{**dict(shrink=.8, pad=.02, aspect=24), **k})
    cb.set_label(label)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=2, labelsize=8.5)
    return cb
