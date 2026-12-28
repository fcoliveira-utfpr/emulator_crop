"""All the figures of the paper in one style, from analises/tables and data/.

    python analises/09_figures.py [figure ...]      # default: all

Run after 01-08 (they write the tables). Some figures also read the simulations in data/ (CROPEMU_ROOT: another
folder that holds data/ and benchmark/logs). fig_management needs CROPEMU_MANAGEMENT (simulations of the sowing
date x maturity group test) and CROPEMU_MANAGEMENT_TABLES (its result tables).
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import common
from common import FIG, MODELS, REGIONS, TAB, plt, regions
import estilo as S
from estilo import BLUE, DASH, DOT, GREEN, GREY, INK, INK2, MODEL, NAME, ORANGE, PURPLE, RED, YELLOW, letter, num
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.patheffects import withStroke

DATA = Path(os.environ.get("CROPEMU_ROOT", common.ROOT))
common.ROOT = DATA                                      # common.load reads ROOT / data
TON = "t ha$^{\\mathbf{-1}}$"
TON_N = "t ha$^{-1}$"
PANELS = "abcdefgh"


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight", pad_inches=.05)
    plt.close(fig)
    print(name, flush=True)


def line(**k):
    return Line2D([], [], **k)


def on(m):
    """Text colour inside a bar of the model."""
    return "white" if m == "dssat" else INK


def fig_sites():
    from cropemu_bench.evaluate import splits
    ind = [("Londrina", -23.19, -51.18, 6, -2, "left"), ("Rio Verde", -17.80, -50.92, 6, 3, "left"),
           ("Sorriso", -12.55, -55.71, -6, 0, "right"), ("Passo Fundo", -28.26, -52.41, 6, -5, "left"),
           ("Pergamino", -33.89, -60.57, -6, -1, "right"), ("Ames", 42.03, -93.62, -4, 6, "center"),
           ("Harbin", 46.20, 126.70, 0, 7, "center")]
    pts = pd.read_parquet(DATA / "data/dssat_v1/points.parquet").reset_index(drop=True)
    pts = pd.concat([pts, regions(pts["lat"], pts["lon"])], axis=1)
    color = dict(zip(REGIONS, [BLUE, RED, GREEN, ORANGE, PURPLE, YELLOW, S.PETROL, S.BEIGE]))
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 7.3), gridspec_kw={"hspace": .34})
    S.world(a)
    for r in REGIONS:
        for kind, mk, s in (("soy", "o", 8), ("expansion", "^", 10)):
            d = pts[(pts.region == r) & (pts.kind == kind)]
            soy = kind == "soy"
            a.scatter(d.lon, d.lat, s=s, marker=mk, lw=.25 if soy else .7, zorder=3,
                      fc=color[r] if soy else "white", ec="white" if soy else color[r])
    for n, la, lo, dx, dy, ha in ind:
        a.scatter(lo, la, marker="*", s=105, c=INK, ec="white", lw=.7, zorder=5)
        t = a.annotate(n, (lo, la), xytext=(dx, dy), textcoords="offset points", fontsize=8, fontweight="bold", ha=ha,
                       va="center" if ha != "center" else "bottom", zorder=6)
        t.set_path_effects([withStroke(linewidth=2.2, foreground="white")])
    n, k = pts.region.value_counts(), pts.kind.value_counts()
    h = [line(marker="o", ls="", color=color[r], ms=5, label=f"{r} ({n[r]})") for r in REGIONS]
    h += [line(marker="o", ls="", color=INK2, ms=5, label=f"Soybean area ({k['soy']:,})"),
          line(marker="^", ls="", mfc="white", mec=INK2, ms=5.5, label=f"Expansion area ({k['expansion']})"),
          line(marker="*", ls="", color=INK, ms=9, label=f"Independent site ({len(ind)})")]
    a.legend(handles=h, loc="upper center", bbox_to_anchor=(.5, -.07), ncol=4, fontsize=8, handletextpad=.2, columnspacing=1)
    a.set_title("(a) Training points and independent sites", loc="left")
    fold = {}
    for f, (_, te) in enumerate(splits(len(pts), pts["block"], 5, 0)):
        for q in pts["block"].iloc[te]:
            fold[q] = f
    fc = [BLUE, ORANGE, GREEN, YELLOW, PURPLE]
    S.world(b)
    for q, g in pts.groupby("block"):
        x, y = np.floor(g.lon.min() / 5) * 5, np.floor(g.lat.min() / 5) * 5
        b.add_patch(Rectangle((x, y), 5, 5, fc=fc[fold[q]], alpha=.8, ec="white", lw=.6, zorder=2))
    b.scatter(pts.lon, pts.lat, s=1.4, c=INK, lw=0, zorder=3)
    nb = pd.Series(fold).value_counts()
    b.legend(handles=[Patch(fc=fc[i], alpha=.8, ec=INK, lw=.5, label=f"Fold {i + 1} ({nb[i]} blocks)") for i in range(5)],
             loc="upper center", bbox_to_anchor=(.5, -.07), ncol=5, fontsize=8, handlelength=1.2, columnspacing=1.2)
    b.set_title(f"(b) Spatial cross-validation: {pts.block.nunique()} blocks of 5° × 5°", loc="left")
    save(fig, "fig_sites")


OUTS = {"dssat": {"EDAT_dap": "Emergence", "ADAT_dap": "Anthesis", "MDAT_dap": "Maturity", "HWAM": "Grain yield",
                  "CWAM": "Aboveground biomass", "HIAM": "Harvest index", "LAIX": "Maximum LAI",
                  "ETCM": "Evapotranspiration", "EPCM": "Transpiration", "ESCM": "Soil evaporation", "ROCM": "Runoff",
                  "DRCM": "Drainage"},
        "aquacrop": {"EMR_dap": "Emergence", "FLO_dap": "Flowering", "MAT_dap": "Maturity", "Y(dry)": "Grain yield",
                     "BioMass": "Aboveground biomass", "HI": "Harvest index", "CC_max": "Maximum canopy cover",
                     "ET_crop": "Evapotranspiration", "Tr_crop": "Transpiration", "E_crop": "Soil evaporation",
                     "Runoff": "Runoff", "Drain_crop": "Drainage"}}
HATCH = {"recommended": None, "caution": "....", "not recommended": "////"}


def fig_outputs_r2():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.6), gridspec_kw={"wspace": 0})
    for i, (a, (m, names)) in enumerate(zip(ax, OUTS.items())):
        t = pd.read_csv(DATA / f"data/{m}_v1/benchmark/acceptance_cnn_block.csv", index_col=0)
        a.set(xlim=(0, 1.0), ylim=(len(names) - .4, -.6))
        for j, k in enumerate(names):
            r = t.loc[k]
            a.barh(j, r.r2, .74, color=S.LEVEL[r.level], ec=INK, lw=.6, hatch=HATCH[r.level], zorder=2)
            a.text(r.r2 - .02, j, f"{r.r2:.2f}", ha="right", va="center", fontsize=8.5, fontweight="bold", zorder=4,
                   bbox=dict(fc="white", ec="none", pad=.9, alpha=.9))
        for y in (2.5, 6.5):
            a.axhline(y, color=INK2, lw=.6, ls=DASH)
        a.set_yticks(range(len(names)), names.values())
        a.tick_params(axis="y", length=0)
        a.grid(axis="x")
        a.set_title(f"({PANELS[i]}) {NAME[m]}")
        a.set_xticks([0, .2, .4, .6, .8] + ([1.0] if i else []))
        a.set_xlabel("R² (5° spatial blocks)")
    ax[1].yaxis.tick_right()
    ax[1].tick_params(axis="y", length=0)
    fig.legend(handles=[Patch(fc=c, ec=INK, lw=.6, hatch=HATCH[k], label=k.capitalize()) for k, c in S.LEVEL.items()],
               loc="lower center", bbox_to_anchor=(.5, -.09), ncol=3)
    save(fig, "fig_outputs_r2")


_cache = {}


def load(m):
    if m not in _cache:
        _cache[m] = common.load(m)
    return _cache[m]


def fig_scatter_key():
    fig, axes = plt.subplots(2, 3, figsize=(7.6, 4.6), gridspec_kw={"wspace": .5, "hspace": .3})
    ref = pd.read_csv(TAB / "key_outputs.csv").set_index(["model", "output"])
    for r, (m, cfg) in enumerate(MODELS.items()):
        _, Y, P, _ = load(m)
        for c, (col, lab, sc, d) in enumerate([(cfg["yld"], f"yield ({TON})", cfg["yscale"], 2),
                                                    (cfg["mat"], "maturity (d)", 1, 1),
                                                    (cfg["et"], "ET (mm)", 1, 1)]):
            a = axes[r, c]
            y, p = Y[col] * sc, P[col] * sc
            ok = y.notna() & p.notna()
            y, p = y[ok].to_numpy(), p[ok].to_numpy()
            lim = np.percentile(np.r_[y, p], [.05, 99.95])               # 0.1 % of the values left out
            lim = tuple(lim + np.array([-.02, .02]) * np.ptp(lim))
            out = np.mean((y < lim[0]) | (y > lim[1]) | (p < lim[0]) | (p > lim[1]))
            im = S.density(a, y, p, lim)
            e, q = p - y, ref.loc[(m, col)]
            assert abs(np.sqrt(np.mean(e ** 2)) - q["rmse"]) < 1e-3 * q["rmse"], (m, col)
            print(m, col, "outside the axes: %.3f %%" % (100 * out), "range", y.min(), y.max())
            a.text(.96, .05, f"R² = {q['r2']:.3f}\nRMSE = {q['rmse']:.{d}f}\nPBias = {num(100 * e.mean() / y.mean(), 1)}%\n"
                             f"n = {len(y):,}", transform=a.transAxes, ha="right", va="bottom", fontsize=8, linespacing=1.15,
                   path_effects=[withStroke(linewidth=2, foreground="white")], zorder=6)
            letter(a, 3 * r + c, NAME[m], x=.04, path_effects=[withStroke(linewidth=2, foreground="white")])
            a.set_box_aspect(1)
            a.locator_params(nbins=5)
            a.set_xlabel(f"Simulated {lab}", fontsize=9)
            a.set_ylabel(f"Emulated {lab}", fontsize=9, labelpad=2)
    S.colorbar(fig, im, axes, "Relative density", shrink=.75, aspect=30)
    fig.legend(handles=[line(color=INK, lw=.9, ls=DASH, label="1:1 line"), line(color=RED, lw=1.1, label="Linear regression")],
               loc="upper center", bbox_to_anchor=(.45, .955), ncol=2)
    save(fig, "fig_scatter_key")


def fig_regions():
    t = pd.read_csv(TAB / "yield_error_by_region.csv")
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 4.0), sharey=True, gridspec_kw={"wspace": 0})
    y, old = np.arange(len(REGIONS)), "#d5d9de"
    for i, (a, m) in enumerate(zip(ax, MODELS)):
        d = t[t.model == m].set_index("region").loc[REGIONS]
        a.set(xlim=(0, .88))
        a.barh(y - .2, d.rmse_v1, .38, color=old, ec=INK, lw=.55)
        a.barh(y + .2, d.rmse_v2, .38, color=MODEL[m], ec=INK, lw=.55)
        for j, (v1, v2, r) in enumerate(zip(d.rmse_v1, d.rmse_v2, d.r2_v2)):
            S.bar_value(a, v1, j - .2, f"{v1:.2f}", True, fs=7.8, pad=.01)
            S.bar_value(a, v2, j + .2, f"{v2:.2f}", True, fs=7.8, pad=.01, color=on(m))
            a.text(max(v1, v2) + .015, j + .2, f"R² {r:.2f}", va="center", fontsize=8)
        a.grid(axis="x")
        a.tick_params(axis="y", length=0)
        a.set_title(f"({PANELS[i]}) {NAME[m]}")
        a.set_xlabel(f"RMSE of grain yield ({TON})")
        a.set_xticks([0, .2, .4, .6] + ([.8] if i else []))
    names = [r.replace("Uruguay, Paraguay", "Uruguay,\nParaguay").replace("Central Asia", "\nCentral Asia") for r in REGIONS]
    ax[0].set_yticks(y, [f"{r} ({n})" for r, n in zip(names, d.points)])
    ax[0].invert_yaxis()
    h = [Patch(fc=c, ec=INK, lw=.55, label=s) for c, s in ((old, "v1: MLP on 30-day windows"),
         (BLUE, "v2: CNN on daily weather, DSSAT"), (ORANGE, "v2: CNN on daily weather, AquaCrop"))]
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(.45, -.07), ncol=3, columnspacing=1.4)
    save(fig, "fig_regions")


def fig_error_map():
    t = pd.read_csv(TAB / "yield_error_by_point.csv")
    bounds = [0, .1, .2, .3, .4, .5, .6, .8, 1.0]
    cm, norm = S.steps(S.ERROR, bounds, "max")
    fig = plt.figure(figsize=(7.2, 6.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, .2], hspace=.2, wspace=.03, bottom=.16, top=.97, left=.06, right=.99)
    for i, m in enumerate(MODELS):
        a, h = fig.add_subplot(gs[i, 0]), fig.add_subplot(gs[i, 1])
        d = t[t.model == m].sort_values("rmse")
        S.world(a, ylim=(-48, 63))
        im = a.scatter(d.lon, d.lat, c=d.rmse, s=9, cmap=cm, norm=norm, lw=.15, ec="#555555", zorder=3)
        a.set_title(f"({PANELS[2 * i]}) {NAME[m]}: RMSE of grain yield per site", loc="left")
        a.text(.015, .04, f"median: {d.rmse.median():.2f} {TON}", transform=a.transAxes, fontsize=9, fontweight="bold")
        edges = np.arange(-45, 61, 15)                                  # error by latitude band
        g = d.groupby(pd.cut(d.lat, edges), observed=False)["rmse"]
        q, mid = g.quantile([.25, .5, .75]).unstack(), (edges[:-1] + edges[1:]) / 2
        ok = g.size().to_numpy() >= 10
        h.hlines(mid[ok], q[.25][ok], q[.75][ok], color=INK, lw=1)
        h.scatter(q[.5][ok], mid[ok], s=30, c=MODEL[m], ec=INK, lw=.6, zorder=3)
        h.set(ylim=(-48, 63), xlim=(0, .75), xticks=[0, .3, .6], yticks=[-40, -20, 0, 20, 40, 60], yticklabels=[])
        h.grid(axis="x")
        h.set_title(f"({PANELS[2 * i + 1]}) By latitude", loc="left")
        a.set_anchor("W")
        fig.canvas.draw()
        p, w = a.get_position(), h.get_position()
        h.set_position([p.x1 + .015, p.y0, w.x1 - p.x1 - .015, p.height])
    h.set_xlabel(f"RMSE ({TON})")
    cax = fig.add_axes([.17, .085, .5, .016])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=bounds)
    cb.outline.set_visible(False)
    cb.set_label(f"RMSE of grain yield ({TON})")
    save(fig, "fig_error_map")


def fig_error_strata():
    t = pd.read_csv(TAB / "yield_error_by_stratum.csv")
    t["class"] = t["class"].str.replace("-", "–", regex=False)
    o = t[t.model == "dssat"].reset_index(drop=True)
    lab, groups, y, k = o["class"].tolist(), list(dict.fromkeys(o.stratum)), [], 0.
    for j, s in enumerate(o.stratum):
        k += (.8 if j and s != o.stratum[j - 1] else 0) + (1 if j else 0)
        y.append(k)
    y = np.array(y)
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 6.8), sharey=True, gridspec_kw={"wspace": 0})
    for i, (a, m) in enumerate(zip(ax, MODELS)):
        d = t[t.model == m].reset_index(drop=True)
        assert d["class"].tolist() == lab
        a.set(xlim=(0, .78), ylim=(y[-1] + .7, -.7))
        a.barh(y, d.rmse, .78, color=MODEL[m], ec=INK, lw=.55)
        for v, u, r in zip(d.rmse, y, d["rrmse_%"]):
            S.bar_value(a, v, u, f"{v:.2f}", True, fs=8, pad=.01, color=on(m))
            a.text(v + .012, u, f"{r:.0f}%", va="center", fontsize=8)
        for g in groups[1:]:
            a.axhline(y[o.stratum == g].min() - .9, color=INK2, lw=.6, ls=DASH)
        a.grid(axis="x")
        a.tick_params(axis="y", length=0)
        a.set_title(f"({PANELS[i]}) {NAME[m]}")
        a.set_xlabel(f"RMSE of grain yield ({TON})")
        a.set_xticks([0, .2, .4, .6])
    ax[0].set_yticks(y, [v[0].upper() + v[1:] for v in lab])
    for g in groups:
        ax[1].text(1.02, y[o.stratum == g].mean(), (g[0].upper() + g[1:]).replace("n g", "n\ng").replace("r r", "r\nr"), transform=ax[1].get_yaxis_transform(),
                   rotation=270, ha="left", va="center", fontsize=8.8, fontweight="bold", multialignment="center")
    save(fig, "fig_error_strata")


def fig_within_site():
    t = pd.read_csv(TAB / "within_site_variability.csv")
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw={"wspace": .22})
    for i, (a, c, lim, lab) in enumerate(zip(ax, ["r", "sd_ratio"], [(0, 1), (.3, 1.7)],
                                             ["Correlation within the site", "Ratio of the standard deviations"])):
        for j, m in enumerate(MODELS):
            v = t.loc[t.model == m, c].dropna()
            print(m, c, "outside the axis:", int(((v < lim[0]) | (v > lim[1])).sum()), "of", len(v))
            S.violin(a, j, v, MODEL[m], limits=(max(v.min(), lim[0]), min(v.max(), lim[1])), mean=i == 0)
            a.text(j, 1.02, f"median {v.median():.2f}", transform=a.get_xaxis_transform(), ha="center", fontsize=9,
                   fontweight="bold")
        a.set(xlim=(-.55, 1.5), ylim=lim, ylabel=lab)
        a.set_xticks([0, 1], [NAME[m] for m in MODELS], fontweight="bold")
        a.grid(axis="y")
        letter(a, i, y=.1 if i == 0 else .97)
    ax[1].axhline(1, color=INK, lw=.8, ls=DASH)
    save(fig, "fig_within_site")


def fig_responses():
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 4.3), sharey="row", sharex="col", gridspec_kw={"wspace": 0, "hspace": 0})
    for r, (m, cfg) in enumerate(MODELS.items()):
        _, Y, P, info = load(m)
        sel = info["perturbed"] & Y[cfg["yld"]].notna()
        d = pd.DataFrame({"y": Y.loc[sel, cfg["yld"]] * cfg["yscale"], "p": P.loc[sel, cfg["yld"]] * cfg["yscale"]}).join(
            info.loc[sel, ["dt", "rain_factor", "co2", "water"]]).dropna()
        for c, (v, lab, bins) in enumerate([("dt", "Temperature change (°C)", np.linspace(-1, 4, 6)),
                                            ("co2", "CO$_{\\mathbf{2}}$ (ppm)", np.linspace(350, 800, 6)),
                                            ("rain_factor", "Rain factor", np.linspace(.7, 1.3, 5))]):
            a = axes[r, c]
            q = d[d["water"]] if v == "rain_factor" else d
            g = q.groupby(pd.cut(q[v], bins, include_lowest=True), observed=True)[["y", "p"]].mean()
            x = [i.mid for i in g.index]
            a.plot(x, g.y, "-o", color=INK, lw=1.3, ms=5.5, mfc="white", mew=1.1)
            a.plot(x, g.p, ls=DASH, marker="s", color=MODEL[m], lw=1.5, ms=4, mec=INK, mew=.5)
            a.grid()
            letter(a, 3 * r + c, NAME[m], x=.04)
            a.set_xlabel(lab if r else "")
            a.margins(x=.08)
        lo, hi = axes[r, 0].get_ylim()
        axes[r, 0].set_ylim(lo - .05 * (hi - lo), hi + .16 * (hi - lo))
    fig.supylabel(f"Mean grain yield ({TON})", fontsize=9.5, fontweight="bold", x=.045)
    k = dict(marker="s", mec=INK, mew=.5, ms=4.5, ls=DASH)
    fig.legend(handles=[line(color=INK, marker="o", mfc="white", ms=5, label="Crop model"),
                        line(color=BLUE, label="Emulator, DSSAT", **k), line(color=ORANGE, label="Emulator, AquaCrop", **k)],
               loc="upper center", bbox_to_anchor=(.51, .96), ncol=3)
    save(fig, "fig_responses")


def fig_methods():
    t = pd.read_csv(TAB / "benchmark_methods.csv")
    names = {"ridge": "Ridge", "gb": "Gradient\nboosting", "mlp": "MLP", "mlp_grouped": "MLP by\ngroup",
             "mlp_offset": "MLP by\ngroup +\noffset", "cnn": "CNN +\nMLP\n(v2)"}
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True, gridspec_kw={"wspace": 0, "width_ratios": [5, 6]})
    for i, (a, m) in enumerate(zip(ax, MODELS)):
        d = t[t.model == m].set_index(["emulator", "validation"]).sort_index()
        em = [e for e in names if (e, "block") in d.index]
        a.set(ylim=(0, 1.38), xlim=(-.6, len(em) - .4))
        for j, e in enumerate(em):
            both, v = (e, "random") in d.index, d.loc[(e, "block")]
            xb = j + .2 if both else j
            if both:
                u = d.loc[(e, "random"), "yield_rmse"]
                a.bar(j - .2, u, .4, color=S.LIGHT[m], ec=INK, lw=.55)
                S.bar_value(a, j - .2, u, f"{u:.2f}", fs=7.4)
            a.bar(xb, v.yield_rmse, .4, color=MODEL[m], ec=INK, lw=.55)
            S.bar_value(a, xb, v.yield_rmse, f"{v.yield_rmse:.2f}", fs=7.4, color=on(m))
            a.text(xb, v.yield_rmse + .015, f"R² {v.median_r2:.2f}", ha="center", va="bottom", fontsize=7.6)
        a.set_xticks(range(len(em)), [names[e] for e in em], fontsize=8.2)
        a.tick_params(axis="x", length=0)
        a.grid(axis="y")
        letter(a, i, NAME[m], x=.025)
        a.legend(handles=[Patch(fc=S.LIGHT[m], ec=INK, lw=.55, label="Random folds"),
                          Patch(fc=MODEL[m], ec=INK, lw=.55, label="5° spatial blocks")], loc="upper right", fontsize=8,
                 handlelength=1.2)
    ax[0].set_ylabel(f"RMSE of grain yield ({TON})")
    save(fig, "fig_methods")


def fig_learning_curve():
    t = pd.read_csv(TAB / "learning_curve_all.csv")
    t.loc[t.model == "dssat", "rmse_yield"] *= 1e-3
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw={"wspace": .36})
    for i, (a, c, lab) in enumerate(zip(ax, ["rmse_yield", "rmse_maturity", "median_r2"],
                                        [f"RMSE of yield ({TON})", "RMSE of maturity (d)", "Median R² of all outputs"])):
        for m, mk in zip(MODELS, "os"):
            g = t[t.model == m].groupby("fraction").agg(x=("points", "mean"), y=(c, "mean"), lo=(c, "min"), hi=(c, "max"))
            a.errorbar(g.x, g.y, [g.y - g.lo, g.hi - g.y], color=MODEL[m], lw=1.4, marker=mk, ms=4.8, mec=INK, mew=.5,
                       elinewidth=.8, capsize=2, label=NAME[m])
        a.set(xscale="log", xlabel="Training sites", ylabel=lab)
        a.set_xticks([100, 300, 1000], ["100", "300", "1000"])
        a.minorticks_off()
        a.grid()
        letter(a, i, x=.86 if i < 2 else .04)
    h = [line(color=MODEL[m], lw=1.4, marker=mk, ms=4.8, mec=INK, mew=.5, label=NAME[m]) for m, mk in zip(MODELS, "os")]
    fig.legend(handles=h, loc="upper center", bbox_to_anchor=(.5, 1.02), ncol=2)
    save(fig, "fig_learning_curve")


def training_curves(start, stop=None):
    """Validation loss per epoch between two '===' headers of the log, one list per fit."""
    out, cur, on_ = [], [], False
    for row in open(DATA / "benchmark/logs/train_sequence2.log"):
        if row.startswith("==="):
            if on_ and (stop is None or stop in row):
                break
            on_ = start in row
        elif on_:
            e = re.match(r"\s+epoch (\d+): val ([\d.]+)", row)
            if e:
                cur.append(float(e.group(2)))
            elif re.match(r"conv fold \d+ done", row):
                out.append(cur)
                cur = []
    return out + ([cur] if cur else [])


def fig_training():
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw={"wspace": .25})
    for i, (a, lab, key, m) in enumerate(zip(ax, ["DSSAT, final fit", "AquaCrop, five folds", "AquaCrop, final fit"],
                                             ["dssat_v1 fit", "aquacrop_v1 cv", "aquacrop_v1 fit"], ["dssat", None, "aquacrop"])):
        cs = training_curves(key)
        for k, c in enumerate(cs):
            col = MODEL[m] if m else [BLUE, ORANGE, GREEN, YELLOW, PURPLE][k]
            a.plot(range(len(c)), c, lw=1.2, color=col, label=f"Fold {k + 1}")
            a.plot(int(np.argmin(c)), min(c), "o", ms=5, color=col, mec=INK, mew=.6, zorder=4)
        a.set(xlabel="Epoch", title=f"({PANELS[i]}) {lab}")
        a.grid()
        if len(cs) > 1:
            a.legend(ncols=2, fontsize=7.8, handlelength=1.2, columnspacing=.8)
        print(lab, [len(c) for c in cs])
    ax[0].set_ylabel("Validation loss (standardized MSE)")
    save(fig, "fig_training")


def fig_hindcast():
    b = pd.read_csv(TAB / "hindcast_by_das.csv")
    site = pd.read_csv(TAB / "hindcast_by_site.csv")
    s = pd.read_csv(TAB / "hindcast_seasons.csv")
    mat = s.drop_duplicates(["site", "model", "year"]).groupby("model")["truth_mat"].median()
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.4), sharex=True, gridspec_kw={"wspace": 0, "hspace": 0})
    k = dict(ms=4, mec=INK, mew=.5)
    for m, mk in zip(MODELS, "os"):
        d, c = b[b.model == m], MODEL[m]
        for _, g in site[site.model == m].groupby("site"):
            ax[1, 0].plot(g.das, g.coverage, color=c, lw=.5, alpha=.35)
        for a, v in zip(ax.flat, ["mae", "crpss", "coverage", "bss"]):
            a.plot(d.das, d[v], color=c, lw=1.7, marker=mk, **k)
            a.axvline(mat[m], color=c, lw=.9, ls="-.", alpha=.8, zorder=1)
        ax[0, 0].plot(d.das, d.mae_similar, color=c, lw=1.3, ls=DOT)
        ax[0, 0].plot(d.das, d.mae_sim, color=c, lw=1.3, ls=DASH)
        ax[1, 0].plot(d.das, d.coverage_sim, color=c, lw=1.3, ls=DASH)
        ax[1, 0].plot(d.das, d.coverage_sim_wide, color=c, lw=1.3, ls=DOT)
    ax[1, 0].axhline(80, color=INK, lw=.8)
    for a in (ax[0, 1], ax[1, 1]):
        a.axhline(0, color=INK, lw=.8)
        a.yaxis.tick_right()
        a.yaxis.set_label_position("right")
    ax[0, 0].set(ylabel=f"Mean absolute error ({TON})", ylim=(0, None))
    ax[0, 1].set(ylabel="CRPS skill relative to sowing")
    ax[1, 0].set(ylabel="Seasons in the 10–90% range (%)", ylim=(0, 109))
    ax[1, 1].set(ylabel="Brier skill, poor seasons")
    for i, a in enumerate(ax.flat):
        a.grid()
        letter(a, i, x=.92 if i == 0 else .03)
        if i > 1:
            a.set_xlabel("Days after sowing with known weather")
    styles = (dict(lw=1.7), dict(lw=1.3, ls=DASH), dict(lw=1.3, ls=DOT))
    for a, loc, names in ((ax[0, 0], (.44, .62), ["Against the emulator", "Against the crop model", "Most similar year"]),
                     (ax[1, 0], "lower left", ["Emulator", "Crop model", "Crop model, widened range"])):
        a.legend(handles=[line(color=INK2, label=n, **q) for n, q in zip(names, styles)], loc=loc, fontsize=8, handlelength=1.8)
    fig.legend(handles=[line(color=MODEL[m], lw=1.7, marker=mk, label=NAME[m], **k) for m, mk in zip(MODELS, "os")]
               + [line(color=INK2, lw=.9, ls="-.", label="Median maturity")], loc="upper center", bbox_to_anchor=(.5, .94), ncol=3)
    save(fig, "fig_hindcast")


def fig_hindcast_case():
    """Passo Fundo-RS, season 2021/22, sown on 30 November 2021."""
    from cropemu.weather import fetch, fill_gaps
    s = pd.read_csv(TAB / "hindcast_seasons.csv")
    c = s[(s.site == "Passo Fundo-RS") & (s.year == 2021)]
    fig = plt.figure(figsize=(7.2, 2.75))
    g1 = fig.add_gridspec(1, 2, right=.62, wspace=0)
    a0 = fig.add_subplot(g1[0])
    ax = [a0, fig.add_subplot(g1[1], sharey=a0), fig.add_subplot(fig.add_gridspec(1, 1, left=.71)[0])]
    for i, m in enumerate(MODELS):
        g, a = c[c.model == m].sort_values("das"), ax[i]
        a.fill_between(g.das, g.p10, g.p90, color=MODEL[m], alpha=.25, lw=0)
        a.plot(g.das, g.med, color=MODEL[m], lw=1.7, marker="os"[i], ms=4.2, mec=INK, mew=.5)
        a.axhline(g.truth.iloc[0], color=INK, lw=1, ls=DASH)
        a.axhline(g.sim.iloc[0], color=RED, lw=1.6, ls=DOT, zorder=5, clip_on=False)
        a.axvline(g.truth_mat.iloc[0], color=INK2, lw=.8, ls="-.")
        a.set(xlabel="Days of known weather")
        a.grid()
        letter(a, i, NAME[m], x=.04)
    ax[0].set(ylabel=f"Grain yield ({TON})", ylim=(0, 7.4))
    ax[1].tick_params(labelleft=False)
    fig.legend(handles=[line(color=INK2, lw=1.7, marker="o", ms=4, label="Expected yield"), Patch(fc="#c4c4c4", label="10–90% of the scenarios"),
                        line(color=INK, lw=1, ls=DASH, label="Emulator, actual weather"), line(color=RED, lw=1.6, ls=DOT, label="Crop model, actual weather")],
               loc="lower center", bbox_to_anchor=(.375, -.19), ncol=2, fontsize=8)
    w = fill_gaps(fetch(-28.26, -52.41, "1984-01-01", "2025-12-31"))["rain"]
    acc = {}
    for y in range(1984, 2025):
        r = w.loc[pd.Timestamp(y, 11, 30):pd.Timestamp(y, 11, 30) + pd.Timedelta(days=150)].to_numpy()
        if len(r) == 151:
            acc[y] = np.cumsum(r)
    o, x, a = np.array([v for y, v in acc.items() if y != 2021]), np.arange(151), ax[2]
    a.fill_between(x, *np.quantile(o, [.1, .9], axis=0), color=GREY, alpha=.3, lw=0, label="Other years, 10–90%")
    a.plot(x, np.median(o, axis=0), color=INK2, lw=1.1, ls=DASH, label="Other years, median")
    a.plot(x, acc[2021], color=S.PETROL, lw=1.8, label="2021/22")
    a.set(xlabel="Days after sowing", ylabel="Accumulated rain (mm)", ylim=(0, 1500), xlim=(0, 150))
    a.grid()
    letter(a, 2, x=.88, y=.12)
    a.legend(loc="upper left", fontsize=8)
    save(fig, "fig_hindcast_case")


def option_effects(here):
    """Simulated and emulated seasons of the 15 options at the 39 sites outside the training design."""
    emu, parts = pd.read_parquet(here / "sites_emu.parquet"), []
    for k in range(3):
        ds = pd.read_parquet(here / f"sim_{k}/dssat/design.parquet").set_index("sample")
        rank = ds.groupby("point")["mg"].rank(method="dense")
        for m, cfg in MODELS.items():
            f, c = here / f"sim_{k}/{m}", cfg["yld"]
            d = pd.read_parquet(f / "design.parquet").set_index("sample")
            y = pd.concat([pd.read_parquet(x) for x in sorted((f / "summary").glob("*.parquet"))]).set_index("sample")
            d = d.join(y[[c]])
            parts.append(pd.DataFrame({"point": d["point"], "model": m, "dmg": rank.reindex(d.index).map({1.: -1.5, 2.: 0., 3.: 1.5}),
                                       "off": d["sowing_offset"], "year": d["year"], "sim": d[c] * cfg["yscale"]}))
    return pd.concat(parts).merge(emu, on=["point", "model", "dmg", "off", "year"]).dropna(subset=["sim", "emu"])


def fig_management():
    tables = Path(os.environ["CROPEMU_MANAGEMENT_TABLES"])
    r = pd.read_csv(tables / "management_points.csv")
    ref = json.loads((tables / "management.json").read_text())["sites"]
    z = option_effects(Path(os.environ["CROPEMU_MANAGEMENT"]))
    fig = plt.figure(figsize=(7.2, 8.0))
    so, sg = [-37.5, -22.5, -7.5, 7.5, 22.5, 37.5], [-1, -.6, -.3, -.1, .1, .3, .6, 1]
    left, wid = (.06, .535), .455
    for k, (c, cm, lim, lab) in enumerate([("off", S.SHIFT, so, "Shift of the sowing date (d)"),
                                           ("gain", S.CHANGE, sg, f"Change in the median yield ({TON})")]):
        cmap, norm = S.steps(cm, lim, "both" if c == "gain" else "neither")
        y0 = .79 - .28 * k
        for i, m in enumerate(MODELS):
            a = fig.add_axes([left[i], y0, wid, .17])
            t = r[r.model == m].sort_values("soy_ha")
            S.world(a, ylim=(-45, 62), step=(60, 20))
            im = a.scatter(t.lon, t.lat, c=t[c], s=5, cmap=cmap, norm=norm, lw=.15, ec="#555555", zorder=3)
            a.set_title(f"({PANELS[2 * k + i]}) {NAME[m]}", loc="left")
            if i:
                a.set_yticklabels([])
        cb = fig.colorbar(im, cax=fig.add_axes([.27, y0 - .04, .5, .012]), orientation="horizontal",
                          ticks=[-30, -15, 0, 15, 30] if c == "off" else sg)
        cb.ax.xaxis.set_major_formatter(lambda v, _, c=c: num(v, 0 if c == "off" else 1))
        cb.outline.set_edgecolor(INK2)
        cb.outline.set_linewidth(.5)
        cb.ax.tick_params(length=2)
        cb.set_label(lab, labelpad=2)
    lim, first = (-2.4, 3.2), None
    for i, m in enumerate(MODELS):
        a = fig.add_axes([.09 + .45 * i, .045, .45, .325 * .96], sharey=first)
        first = first or a
        o = z[z.model == m].groupby(["point", "dmg", "off"])[["sim", "emu"]].median()
        d, q = (o - o.groupby("point").transform("mean")).reset_index(), ref[m]
        assert abs(d.sim.corr(d.emu) - q["effect_r"]) < 1e-6
        print(m, "range of the effects", d[["sim", "emu"]].min().min(), d[["sim", "emu"]].max().max())
        for v, cc, mk, s in ((-1.5, RED, "v", "Earlier maturity group"), (0., YELLOW, "o", "Typical"), (1.5, BLUE, "^", "Later")):
            u = d[d.dmg == v]
            a.scatter(u.sim, u.emu, s=15, c=cc, marker=mk, alpha=.8, lw=.3, ec=INK, label=s, zorder=3)
        a.plot(lim, lim, color=INK, lw=.9, ls=DASH, zorder=2)
        a.axhline(0, color=S.GRID, lw=.8, zorder=1)
        a.axvline(0, color=S.GRID, lw=.8, zorder=1)
        a.set(xlim=lim, ylim=lim, xlabel=f"Effect in the crop model ({TON})")
        a.text(.97, .04, f"r = {q['effect_r']:.2f}\nRMSE = {q['effect_rmse']:.2f} {TON_N}\nn = {len(d)}", transform=a.transAxes,
               ha="right", va="bottom", fontsize=8.5)
        letter(a, 4 + i, NAME[m])
        a.xaxis.set_major_formatter(lambda v, _: num(v, 0))
        a.yaxis.set_major_formatter(lambda v, _: num(v, 0))
        if i:
            a.tick_params(labelleft=False)
    first.set_ylabel(f"Effect in the emulator ({TON})")
    fig.legend(*first.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(.54, .388), ncol=3, handletextpad=.2)
    save(fig, "fig_management")


ALL = [fig_sites, fig_outputs_r2, fig_regions, fig_error_map, fig_error_strata, fig_within_site, fig_methods,
       fig_learning_curve, fig_training, fig_hindcast, fig_hindcast_case, fig_management, fig_scatter_key, fig_responses]
if __name__ == "__main__":
    for f in ALL:
        if not sys.argv[1:] or f.__name__ in sys.argv[1:]:
            f()
