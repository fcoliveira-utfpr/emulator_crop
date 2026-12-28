"""Framework diagrams of the paper: sampling design (fig_design) and versions of the emulators (fig_versions)."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

import common  # noqa: F401  (rcParams, replaced by estilo)
import estilo as S
from estilo import BLUE, GREEN, INK, INK2, ORANGE

OUT = common.FIG
HEAD, SOFT, PALE = "#3b4650", "#f4f5f6", "#dcefe6"


def canvas(w, h):
    """Axes in inches, origin at the bottom left."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, w), ylim=(0, h))
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, fc="white", ec=S.AXIS, lw=.8, ls="-", r=.05, z=2):
    ax.add_patch(FancyBboxPatch((x + r, y + r), w - 2 * r, h - 2 * r, boxstyle=f"round,pad={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))


def arrow(ax, a, b, color=INK2, lw=1.1, **k):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, color=color, lw=lw, shrinkA=0, shrinkB=0, zorder=3, **k))


def put(ax, x, y, s, fs=8.5, b=False, c=INK, ha="center", va="center", **k):
    ax.text(x, y, s, fontsize=fs, fontweight="bold" if b else "normal", color=c, ha=ha, va=va, zorder=6, **k)


def step(ax, y, h, n, title):
    """Dark label at the left of a row."""
    box(ax, .05, y, .95, h, fc=HEAD, ec=HEAD)
    put(ax, .525, y + h / 2, f"{n}\n{title}" if n else title, 8.8, True, "white", linespacing=1.25)


def fig_design():
    W, H = 6.9, 5.35
    fig, ax = canvas(W, H)
    x0, x1 = 1.12, W - .05
    # 1 sites
    y, h = 4.3, 1.0
    step(ax, y, h, "1", "Where")
    w, g = 1.68, .3
    t = [("Global grid, 0.5°", "soybean area and\nother cropland"),
         ("Strata", "climate class × 10° latitude\nweight: √(soybean area)"),
         ("1,962 sites", "1,671 soybean, 291 expansion\n285 blocks of 5°, 8 regions")]
    for i, (a, b) in enumerate(t):
        x = x0 + i * (w + g) + (0 if i < 3 else 0)
        ww = w if i < 2 else x1 - x
        box(ax, x, y, ww, h, fc=PALE if i == 2 else "white")
        put(ax, x + ww / 2, y + .75, a, 9.8, True)
        put(ax, x + ww / 2, y + .36, b, 8.3, c=INK2, linespacing=1.3)
        if i < 2:
            arrow(ax, (x + ww + .04, y + h / 2), (x + ww + g - .04, y + h / 2))
    # 2 what varies
    y, h = 2.12, 1.86
    step(ax, y, h, "2", "What varies\n(60 seasons\nper site)")
    arrow(ax, (x1 - .85, 4.26), (x1 - .85, y + h + .04))
    put(ax, x1 - .95, 4.14, "each site: 60 seasons by Latin hypercube", 8.3, c=INK2, ha="right", style="italic")
    n, g = 5, .07
    ws = np.array([.92, 1.0, 1.36, .98, 1.18])
    ws = ws * (x1 - x0 - g * (n - 1)) / ws.sum()
    xs = x0 + np.r_[0, np.cumsum(ws + g)[:-1]]
    for x, w, name in zip(xs, ws, ["Year", "Sowing date", "Cultivar", "Water", "Climate"]):
        box(ax, x, y, w, h)
        put(ax, x + w / 2, y + h - .17, name, 9.8, True)
    yb = y + 1.0  # base of the small graphics

    def bar(x, w, share, colors, labels):
        ww = w - .2
        ax.add_patch(Rectangle((x + .1, yb), ww * share, .26, fc=colors[0], ec=INK, lw=.7, zorder=4))
        ax.add_patch(Rectangle((x + .1 + ww * share, yb), ww * (1 - share), .26, fc=colors[1], ec=INK, lw=.7, zorder=4))
        put(ax, x + .1, yb + .35, labels[0], 8.3, True, ha="left")
        put(ax, x + w - .1, yb + .35, labels[1], 8.3, True, ha="right")

    x, w = xs[0], ws[0]
    for v in np.linspace(x + .12, x + w - .12, 40):
        ax.plot([v, v], [yb, yb + .22], color=INK2, lw=.7, zorder=4)
    put(ax, x + w / 2, y + .62, "1985 to 2024\n(40 years)", 8.3, c=INK2, linespacing=1.3)
    x, w = xs[1], ws[1]
    c = x + w / 2
    ax.annotate("", (x + .1, yb + .1), (x + w - .1, yb + .1), arrowprops=dict(arrowstyle="<|-|>", color=INK2, lw=1, shrinkA=0, shrinkB=0), zorder=4)
    ax.plot([c], [yb + .1], "o", ms=6, mfc=GREEN, mec=INK, mew=.7, zorder=5)
    put(ax, c, y + .62, "crop calendar\n± 30 days", 8.3, c=INK2, linespacing=1.3)
    x, w = xs[2], ws[2]
    for yy, col, a, b in ((y + .84, BLUE, "DSSAT", "maturity group ± 2\n13 coefficients"),
                          (y + .13, ORANGE, "AquaCrop", "cycle × 0.75 to 1.25\n11 parameters")):
        ax.add_patch(Rectangle((x + .08, yy), .06, .6, fc=col, ec="none", zorder=4))
        put(ax, x + .2, yy + .5, a, 8.5, True, ha="left")
        put(ax, x + .2, yy + .2, b, 8.3, c=INK2, ha="left", linespacing=1.2)
    x, w = xs[3], ws[3]
    bar(x, w, .8, ["#e9d9c3", "#a9cbe8"], ["80%", "20%"])
    put(ax, x + w / 2, y + .62, "rainfed (80%)\nor without water\nstress (20%)", 8.3, c=INK2, linespacing=1.25)
    x, w = xs[4], ws[4]
    bar(x, w, .7, ["#e3e6e9", "#f5b9b2"], ["70%", "30%"])
    put(ax, x + w / 2, y + .52, "historical (70%) or\nperturbed (30%):\n−1 to +4 °C\nrain × 0.7 to 1.3\n350 to 800 ppm CO$_2$", 8.1, c=INK2, linespacing=1.18)
    # 3 what is fixed
    y3, h3 = 1.3, .62
    step(ax, y3, h3, "3", "What is fixed")
    box(ax, x0, y3, x1 - x0, h3, fc=SOFT, ls=(0, (4, 2.5)))
    t = ["Plant population\n30 m$^{-2}$ (campaign 1)", "Row spacing\n0.5 m", "Nitrogen\nno stress", "Water 30 days before\nsowing: half of available"]
    for a, b in zip([.86, 2.3, 3.35, 4.78], t):
        put(ax, x0 + a, y3 + h3 / 2, b, 8.3, linespacing=1.3)
    for a in (1.72, 2.86, 3.86):
        ax.plot([x0 + a] * 2, [y3 + .1, y3 + h3 - .1], color="#c5c9cd", lw=.7, zorder=4)
    # 4 simulations
    y4, h4 = .08, .94
    step(ax, y4, h4, "4", "Simulations")
    box(ax, x0, y4, 2.5, h4, fc=PALE)
    put(ax, x0 + 1.25, y4 + .64, "117,720 seasons", 10.5, True)
    put(ax, x0 + 1.25, y4 + .3, "1,962 sites × 60 seasons, per model", 8.3, c=INK2)
    arrow(ax, (x0 + 1.25, y3 - .04), (x0 + 1.25, y4 + h4 + .04))
    arrow(ax, (x0 + 1.25, y - .02), (x0 + 1.25, y3 + h3 + .01))
    xm = x0 + 3.0
    for yy, col, a in ((y4 + .5, BLUE, "DSSAT CROPGRO-Soybean"), (y4, ORANGE, "AquaCrop")):
        box(ax, xm, yy, 1.62, .44, fc=col)
        put(ax, xm + .81, yy + .22, a, 8.6, True, "white" if col == BLUE else INK)
        arrow(ax, (x0 + 2.54, y4 + h4 / 2), (xm - .03, yy + .22))
    put(ax, (xm + 1.62 + x1) / 2 + .02, y4 + h4 / 2, "same sites,\nyears, dates,\nwater and\nclimate", 8.3, c=INK2, linespacing=1.2)
    fig.savefig(OUT / "fig_design.png", dpi=400)
    plt.close(fig)


def fig_versions():
    W, H = 6.9, 5.4
    fig, ax = canvas(W, H)
    x0, g = 1.12, .24
    w = (W - .05 - x0 - 2 * g) / 3
    xs = [x0 + i * (w + g) for i in range(3)]
    rows = {"Training\ndata": (3.92, .5), "Inputs": (2.9, .86), "Networks": (1.52, 1.22), "Outputs": (.92, .44), "Used for": (.05, .71)}
    for t, (y, h) in rows.items():
        step(ax, y, h, "", t)
    for x, v, s in zip(xs, ("v1", "v2", "v3"), ("reference", "proposed method", "released emulators")):
        box(ax, x, 4.56, w, .44, fc=HEAD, ec=HEAD)
        put(ax, x + .12, 4.78, v, 12, True, "white", ha="left")
        put(ax, x + .5, 4.775, s, 9, c="white", ha="left")
    for i, t in enumerate(("+ daily weather\n+ ensemble for the dates", "+ plant population\n+ daily curves")):
        arrow(ax, (xs[i] + w + .01, 4.78), (xs[i + 1] - .01, 4.78), GREEN, 1.8)
        put(ax, xs[i] + w + g / 2, 5.2, t, 8.3, True, "#2f7259", linespacing=1.15)
    ax.add_patch(Rectangle((.07, 4.72), .16, .12, fc=PALE, ec=GREEN, lw=1.2, zorder=4))
    put(ax, .29, 4.78, "new in the\nversion", 8.3, ha="left", linespacing=1.05)

    def tile(x, y, h, title, sub="", new=False, xw=None):
        ww = xw or w
        box(ax, x, y, ww, h, fc=PALE if new else SOFT, ec=GREEN if new else "#aab0b6", lw=1.3 if new else .8)
        if sub:
            put(ax, x + ww / 2, y + h / 2 + .085, title, 8.6, True)
            put(ax, x + ww / 2, y + h / 2 - .085, sub, 8.1, c=INK2)
        else:
            put(ax, x + ww / 2, y + h / 2, title, 8.6, True, linespacing=1.2)

    y, h = rows["Training\ndata"]
    for x, (a, b, n) in zip(xs, (("Campaign 1", "30 plants m$^{-2}$", 0), ("Campaign 1", "30 plants m$^{-2}$", 0), ("Campaign 2", "15 to 50 plants m$^{-2}$", 1))):
        tile(x, y, h, a, b, n)
    y, h = rows["Inputs"]
    tile(xs[0], y + .45, .41, "Season inputs", "79 (DSSAT), 82 (AquaCrop)")
    tile(xs[1], y + .45, .41, "Season inputs", "79 (DSSAT), 82 (AquaCrop)")
    tile(xs[1], y, .41, "Daily weather", "9 series × 201 days", 1)
    tile(xs[2], y + .45, .41, "Season inputs + population", "80 (DSSAT), 83 (AquaCrop)", 1)
    tile(xs[2], y, .41, "Daily weather", "9 series × 201 days")
    y, h = rows["Networks"]
    q = .38
    ys = [y + h - q, y + (h - q) / 2, y]
    tile(xs[0], ys[0], q, "Dates: one MLP")
    tile(xs[0], ys[1], q, "Other outputs: one MLP")
    tile(xs[1], ys[0], q, "Dates: mean of four MLPs", new=1)
    tile(xs[1], ys[1], q, "Other outputs: CNN", new=1)
    tile(xs[2], ys[0], q, "Dates: mean of four MLPs")
    tile(xs[2], ys[1], q, "Other outputs: CNN")
    tile(xs[2], ys[2], q, "Daily curves: second CNN", new=1)
    y, h = rows["Outputs"]
    tile(xs[0], y, h, "Season outputs")
    tile(xs[1], y, h, "Season outputs")
    tile(xs[2], y, h, "Season outputs", xw=w / 2 - .03)
    tile(xs[2] + w / 2 + .03, y, h, "Daily curves", new=1, xw=w / 2 - .03)
    y, h = rows["Used for"]
    for x, s in zip(xs, ("baseline of the comparison,\ntraining data requirement", "benchmark, world regions,\nerror structure,\nresponse to climate",
                         "library and web application,\nsowing decision, monitoring\nand hindcast")):
        box(ax, x, y, w, h)
        put(ax, x + w / 2, y + h / 2, s, 8.3, linespacing=1.25)
    for x in xs:
        for a, b in (("Training\ndata", "Inputs"), ("Inputs", "Networks"), ("Networks", "Outputs"), ("Outputs", "Used for")):
            t, d = rows[a][0], rows[b][0] + rows[b][1]
            if x == xs[0] and a == "Inputs":
                t += .45
            if x < xs[2] and a == "Networks":
                t += ys[1] - ys[2]
            arrow(ax, (x + w / 2, t - .01), (x + w / 2, d + .01), lw=1)
    fig.savefig(OUT / "fig_versions.png", dpi=400)
    plt.close(fig)


if __name__ == "__main__":
    fig_design()
    fig_versions()
