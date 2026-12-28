"""Writes examples/application.ipynb: when to sow at three places of the world, and following the season.

    python tools/notebooks/make_application_nb.py examples
    jupyter nbconvert --to notebook --execute --inplace examples/application.ipynb

The notebook also draws the application figure of the article (saved to CROPEMU_FIGURE when it is set).
"""
import sys
from pathlib import Path

import nbformat as nbf

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
REPO = "https://github.com/fcoliveira-utfpr/emulator_crop"
APP = "https://fcoliveira-utfpr.github.io/emulator_crop/"
COLAB = "https://colab.research.google.com/github/fcoliveira-utfpr/emulator_crop/blob/main/examples/application.ipynb"

cells = [
md(f"""# When to sow, and how the season is going: a worked example

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB})

This notebook works through one problem from start to end, at three places of the world:

1. **a decision**: which sowing date gives more rainfed soybean yield and less risk?
2. **the follow-up**: once the crop is sown, what can be expected from it, week after week?

It uses [`cropemu`]({REPO}), fast emulators of two crop models (DSSAT CROPGRO-Soybean and FAO AquaCrop).
**Nothing has to be installed on your computer**: open it in Google Colab with the button above and choose
*Runtime > Run all*. Reading the data and running all the chapters takes some minutes.

**Without programming.** The [CropEmu web app]({APP}) does most of this in the browser, for **one place at a
time**: the tab equivalent to each chapter is given in the text. The code is for what the app does not do: many
places, dates, cultivars or scenarios in one run, and any chart or table you need.

**Contents**

*The worked example*: 1. [Setup](#1) · 2. [Three places: weather and soil](#2) · 3. [One season](#3) ·
4. [When to sow?](#4) · 5. [Would the crop models give the same answer?](#5) · 6. [Following the season](#6)

*What else can be done*: 7. [Date and maturity group together](#7) · 8. [Irrigation and the water gap](#8) ·
9. [Plant population](#9) · 10. [Climate scenarios](#10) · 11. [Which traits of the cultivar matter](#11) ·
12. [Calibration with observed yields](#12) · 13. [A map of a region](#13) · 14. [Your own place and data](#14)

15. [In the classroom](#15) · 16. [Limits](#16)

> The results are simulations of crop models that were **not calibrated** for these places. They are examples of
> use, not sowing recommendations."""),

md("""<a id="1"></a>
## 1. Setup

One package, from PyPI."""),
code("""try:
    import cropemu
except ImportError:
    %pip install -q cropemu
    import cropemu

import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

print("cropemu", cropemu.__version__, cropemu.available())"""),
md("""The next cell only sets the look of the charts (the colors and cards of the web app) and can be skipped."""),
code("""from matplotlib.patches import FancyBboxPatch
from matplotlib.transforms import Bbox

BLUE, ORANGE, AQUA, YELLOW, VIOLET, RED, RAIN, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#6250d6", "#e34948", "#86b6ef", "#8a8a85"
NAVY, MUTED, LINE, PAGE, GREEN = "#10324d", "#66757f", "#e2e7dc", "#f4f6f1", "#3d7010"
COLOR = {"DSSAT": BLUE, "AquaCrop": ORANGE}
plt.rcParams.update({"font.size": 9, "figure.dpi": 110, "figure.facecolor": PAGE, "savefig.pad_inches": 0.15, "text.color": NAVY,
                     "axes.edgecolor": "#cdd5c6", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": NAVY,
                     "ytick.labelcolor": NAVY, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "ytick.left": False,
                     "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True, "grid.color": "#e6e9e3", "legend.frameon": False, "legend.fontsize": 8})


def panel(ax, title, note=""):
    \"\"\"Title of a card and, below it, what is drawn and its unit.\"\"\"
    ax.set_title(title, loc="left", fontweight="bold", fontsize=10, pad=20 if note else 8)
    ax.annotate(note, (0, 1), (0, 7), xycoords="axes fraction", textcoords="offset points", color=MUTED, fontsize=8)


def tile(ax, label, value, note="", main=False):
    \"\"\"One headline number.\"\"\"
    ax.set(xticks=[], yticks=[]); ax.spines[:].set_visible(False); ax.patch.set_visible(False); ax.tile = "#edf4e3" if main else "white"
    ax.text(0.06, 0.80, label, fontsize=8, fontweight="bold", color=MUTED, va="center")
    ax.text(0.06, 0.47, value, fontsize=16 if main else 14, fontweight="bold", color=GREEN if main else NAVY, va="center")
    ax.text(0.06, 0.15, note, fontsize=7.5, color=MUTED, va="center")


def show(fig, title="", layout=True):
    \"\"\"Draw a white card behind each chart and show the figure.\"\"\"
    if layout:
        fig.tight_layout(w_pad=3.5, h_pad=3.5)
    fig.canvas.draw()
    boxes = {}
    for a in fig.axes:
        owner = a._colorbar.mappable.axes if hasattr(a, "_colorbar") else a          # a color bar belongs to the card of its chart
        box = a.get_window_extent() if hasattr(a, "tile") else a.get_tightbbox().padded(9 * fig.dpi / 72)
        boxes[owner] = Bbox.union([boxes[owner], box]) if owner in boxes else box
    for a, b in boxes.items():
        b = b.transformed(fig.transFigure.inverted())
        fig.add_artist(FancyBboxPatch((b.x0, b.y0), b.width, b.height, boxstyle="round,pad=0,rounding_size=0.008", transform=fig.transFigure,
                                      mutation_aspect=fig.get_figwidth() / fig.get_figheight(), fc=getattr(a, "tile", "white"), ec=LINE, lw=0.9, zorder=-5))
    if title:
        top = max(b.transformed(fig.transFigure.inverted()).y1 for b in boxes.values())
        fig.text(min(b.transformed(fig.transFigure.inverted()).x0 for b in boxes.values()), top + 0.14 / fig.get_figheight(), title, fontsize=12, fontweight="bold")
    plt.show()"""),
code("""# the two emulators, the output that holds the grain yield, its factor to t/ha and the date of maturity
EMU = {"DSSAT": cropemu.load("dssat-soybean-v3"), "AquaCrop": cropemu.load("aquacrop-soybean-v3")}
YIELD = {"DSSAT": ("HWAM", 1e-3), "AquaCrop": ("Y(dry)", 1.0)}
MATURITY = {"DSSAT": "MDAT_dap", "AquaCrop": "MAT_dap"}

# error of the emulated yield on regions not seen in training (t/ha) and its acceptance level
ERROR = {m: EMU[m].card["acceptance"][c]["rmse"] * f for m, (c, f) in YIELD.items()}
for m, (c, f) in YIELD.items():
    print(f"{m}: yield error {ERROR[m]:.2f} t/ha, level: {EMU[m].card['acceptance'][c]['level']}")"""),

md(f"""<a id="2"></a>
## 2. Three places: weather and soil

Londrina (Brazil, subtropical), Ames (United States, temperate) and Harbin (China, cold winter and summer
rain) are three of the sites used to test the emulators; none of them is in the training data. `planting` is the usual
planting day of the region and `cycle_days` the usual length of the cycle, both from the global crop calendar
GGCMI.

For **any other point of the globe**, two lines download the daily weather since 1984 (NASA POWER) and the
soil profile (SoilGrids):

```python
weather = fill_gaps(fetch(lat, lon, "1984-01-01", "2025-12-31"))
soil = soilgrids.fetch(lat, lon)
```

Here **no download service is used**: the weather and the SoilGrids profiles of the points of this notebook were saved
as CSV files in the repository ([`examples/data/application`]({REPO}/tree/main/examples/data/application)) and are read
by their raw links. The notebook does not depend on the SoilGrids server, and the numbers stay the same as in the article.

*In the web app: choose the place in the sidebar; the tab **Site** shows its climate and soil.*"""),
code(f"""DATA = Path("data/application")
if not DATA.exists():                     # Colab: read the files from GitHub
    DATA = "{REPO.replace('github.com', 'raw.githubusercontent.com')}/main/examples/data/application"

sites = pd.read_csv(f"{{DATA}}/sites.csv", index_col="id")
WEATHER = {{s: pd.read_csv(f"{{DATA}}/{{s}}_weather.csv.gz", index_col=0, parse_dates=True) for s in sites.index}}
SOIL = {{s: pd.read_csv(f"{{DATA}}/{{s}}_soil.csv") for s in sites.index}}
sites["maturity_group"] = [round(EMU["DSSAT"].typical_mg(p.lat), 1) for p in sites.itertuples()]
sites"""),
code("""fig, ax = plt.subplots(2, 3, figsize=(11, 5.4), sharey="row")
for (top, low), s in zip(ax.T, sites.index):
    w, month = WEATHER[s], WEATHER[s].index.month
    rain = w["rain"].groupby([w.index.year, month]).sum().groupby(level=1).mean()
    top.bar(rain.index, rain, color=RAIN, width=0.75); panel(top, f"{s}, {sites.country[s]}", f"rain, mm/month · {rain.sum():,.0f} mm/year")
    tx, tn = (w[c].groupby(month).mean() for c in ("tmax", "tmin"))
    low.fill_between(tx.index, tn, tx, color=ORANGE, alpha=0.12, lw=0)
    for t, c, name in ((tx, ORANGE, "Tmax"), (tn, BLUE, "Tmin")):
        low.plot(t.index, t, color=c, lw=1.6, marker="o", ms=3.5, mfc="white", label=name)
    low.axhline(0, color="#cdd5c6", lw=0.8); panel(low, "Temperature", "monthly mean, °C")
    for a in (top, low):
        a.set_xticks(range(1, 13), "JFMAMJJASOND"); a.axvline(int(sites.planting[s][:2]) + int(sites.planting[s][3:]) / 31 - 0.5, color=GREEN, ls="--", lw=1.1)
ax[1, 0].legend(ncol=2, loc="lower center")
show(fig, "Climate of the three places, 1984-2025 (green line: usual planting day)")"""),

md("""<a id="3"></a>
## 3. One season

The cultivar comes first. In DSSAT it is the typical maturity group of the latitude; in AquaCrop, the growing
degrees of the usual cycle at the place. Then `predict` returns every output of the season.

*In the web app: tab **One season**.*"""),
code("""def cultivar(model, s, shift=0.0):
    \"\"\"Default cultivar of a place; `shift`: maturity groups later (+) or earlier (-).\"\"\"
    p, emu = sites.loc[s], EMU[model]
    mg = emu.typical_mg(p.lat) + shift
    if model == "DSSAT":
        return emu.cultivar(mg=mg)
    return emu.cultivar(mg=mg, lat=p.lat, weather=WEATHER[s], sowing=f"2001-{p.planting}", cycle_days=int(p.cycle_days))


def simulate(model, s, sowing, shift=0.0, **options):
    \"\"\"Seasons of a place on a list of sowing dates (rainfed unless irrigated=True).\"\"\"
    p = sites.loc[s]
    return EMU[model].predict(WEATHER[s], lat=p.lat, elev=p.elev, soil=SOIL[s], sowing=sowing,
                              cultivar=cultivar(model, s, shift), **options)


season = simulate("DSSAT", "Londrina", ["2022-10-31"])
print("inputs outside the training data:", season.out_of_domain.iloc[0] or "none")
table = EMU["DSSAT"].describe().assign(value=season.outputs.iloc[0])
table[table["level"] == "recommended"].head(12)"""),
code("""curves = season.curves()
look = {"leaf": ("Leaf area index", "m²/m²", GREEN), "biomass": ("Biomass", "kg/ha", AQUA), "grain": ("Grain", "kg/ha", BLUE), "stress": ("Water stress", "0 to 1", RED)}
flowering, maturity = (season.outputs[c].iloc[0] for c in ("ADAT_dap", "MDAT_dap"))
fig, ax = plt.subplots(1, len(curves), figsize=(11, 2.7))
for a, (k, v) in zip(ax, curves.items()):
    title, unit, color = look.get(k, (k, "", BLUE)); x = v.columns.astype(float)
    a.plot(x, v.iloc[0], color=color, lw=1.8); a.fill_between(x, 0, v.iloc[0], color=color, alpha=0.12, lw=0)
    for d in (flowering, maturity):
        a.axvline(d, color=GRAY, ls="--", lw=0.8)
    a.set_ylim(0, 1 if k == "stress" else None); panel(a, title, f"{unit} · by day after sowing")
show(fig, "Londrina, sown on 31 October 2022, DSSAT emulator (dashed: flowering and maturity)")"""),

md("""<a id="4"></a>
## 4. When to sow?

**The problem.** It is before the 2024 season. A rainfed field is to be sown with the usual cultivar of the
place. Which date, from four weeks before to four weeks after the usual planting day?

**The method.** Simulate every date in each of the 30 years before the decision (1994 to 2023) with both
emulators. The **median** over the years is the yield to expect; the **risk** is the share of years below a
low yield, here the 20th percentile of all the seasons of the place. The season of 2024 is left out,
because at the time of the decision it is not known.

*In the web app: tab **Sowing window**.*"""),
code("""OFFSETS = np.arange(-28, 29, 7)            # days from the usual planting day
PAST = range(1994, 2024)


def sowing_dates(s, years, offsets=OFFSETS):
    return [(o, y, pd.Timestamp(f"{y}-{sites.planting[s]}") + pd.Timedelta(days=int(o))) for o in offsets for y in years]


rows = []
for model in EMU:
    col, factor = YIELD[model]
    for s in sites.index:
        d = sowing_dates(s, PAST)
        r = simulate(model, s, [x[2] for x in d])
        rows.append(pd.DataFrame({"model": model, "site": s, "offset": [x[0] for x in d], "year": [x[1] for x in d],
                                  "yield": r.outputs[col].to_numpy() * factor, "maturity": r.outputs[MATURITY[model]].to_numpy(),
                                  "outside": (r.out_of_domain.str.len() > 0).to_numpy()}))
grid = pd.concat(rows, ignore_index=True)
print(f"{len(grid)} seasons, {grid.outside.sum()} with an input outside the training data")"""),
code("""def by_date(df):
    low = df.groupby(["model", "site"])["yield"].transform(lambda v: v.quantile(0.2))
    g = df.assign(poor=df["yield"] < low).groupby(["model", "site", "offset"])
    q = g["yield"].quantile([0.1, 0.5, 0.9]).unstack().set_axis(["p10", "median", "p90"], axis=1)
    return q.assign(risk=100 * g["poor"].mean(), maturity=g["maturity"].median())


dates = by_date(grid)
best = dates["median"].groupby(["model", "site"]).idxmax().map(lambda k: k[2]).unstack(0)[list(EMU)]


def day(s, offset):
    d = pd.Timestamp(f"2024-{sites.planting[s]}") + pd.Timedelta(days=int(offset))
    return f"{d.day} {d:%b}"


summary = []
for s in sites.index:
    for model, other in (("DSSAT", "AquaCrop"), ("AquaCrop", "DSSAT")):
        x, o = dates.loc[(model, s)], best.loc[s, model]
        summary.append({"site": s, "model": model, "highest median on": day(s, o), "median (t/ha)": x["median"][o],
                        "10-90 % (t/ha)": f"{x.p10[o]:.2f}-{x.p90[o]:.2f}", "gain on the usual date (t/ha)": x["median"][o] - x["median"][0],
                        "risk (% of years)": x.risk[o], "risk on the usual date (%)": x.risk[0],
                        "loss on the date of the other model (t/ha)": x["median"][o] - x["median"][best.loc[s, other]]})
summary = pd.DataFrame(summary).set_index(["site", "model"]).round(2)
summary"""),
code("""def draw_dates(ax, s):
    for model in EMU:
        x = dates.loc[(model, s)]
        ax.fill_between(x.index, x.p10, x.p90, color=COLOR[model], alpha=0.13, lw=0)
        ax.plot(x.index, x["median"], color=COLOR[model], lw=1.8, label=f"{model} emulator")
        o = best.loc[s, model]
        ax.plot(o, x["median"][o], "o", color=COLOR[model], ms=6.5, mec="white", zorder=5)
    ax.set_xticks(OFFSETS[::2], [day(s, o) for o in OFFSETS[::2]]); ax.set_ylim(0, None)


fig, ax = plt.subplots(3, 3, figsize=(11, 8), sharey="row", height_ratios=[1.5, 1, 1])
for j, s in enumerate(sites.index):
    draw_dates(ax[0, j], s); panel(ax[0, j], f"{s}, {sites.country[s]}", "yield, t/ha · median and 10-90 % of 30 years")
    for k, model in enumerate(EMU):
        ax[1, j].bar(OFFSETS + (k - 0.5) * 2.7, dates.loc[(model, s)].risk, width=2.4, color=COLOR[model], label=model)
        ax[2, j].plot(OFFSETS, dates.loc[(model, s)].maturity, color=COLOR[model], lw=1.8)
    panel(ax[1, j], "Risk", "% of years below the 20th percentile of the place"); panel(ax[2, j], "Cycle length", "median days from sowing to maturity")
    for a in ax[1:, j]:
        a.set_xticks(OFFSETS[::2], [day(s, o) for o in OFFSETS[::2]])
ax[0, 0].legend(loc="lower left", ncol=2)
show(fig, "When to sow? (dot: highest median of each model)")"""),
code("""# every season of the choice: one cell per year and date, as in the web app
fig, ax = plt.subplots(1, 3, figsize=(11, 5))
for a, s in zip(ax, sites.index):
    z = grid[(grid.model == "DSSAT") & (grid.site == s)].pivot(index="year", columns="offset", values="yield")
    im = a.pcolormesh(OFFSETS, z.index, z, cmap="Greens", vmin=0, vmax=6.5, edgecolor="white", lw=0.6); a.grid(False)
    a.set_xticks(OFFSETS[::2], [day(s, o) for o in OFFSETS[::2]]); panel(a, f"{s}, {sites.country[s]}", "DSSAT yield, t/ha")
    fig.colorbar(im, ax=a, orientation="horizontal", pad=0.09, aspect=35)
show(fig, "Yield by year and sowing date: is a poor year poor on every date?")"""),
md("""**How to read it.** Look first at whether the two models agree, and whether the highest median is at the edge of the window: then the
optimum may be outside it, and the result says only in which direction the yield rises. Where they point to different dates, the
date depends on the model, and the simulation alone does not decide it: a calibrated model or local trials are
needed. Agreement does not confirm a date either, because both models leave out pests, diseases, nitrogen and
harvest losses, and neither knows the sowing calendar allowed in the region. Then compare the gain with the
range between years: a gain of 0.1 t/ha is small against a range of 2 t/ha.

<a id="5"></a>
## 5. Would the crop models give the same answer?

The emulators replace the crop models only if they lead to the same decision. The file `crop_models.csv` has
the same seasons run with DSSAT and AquaCrop themselves (`benchmark/application_sims.py`). The *loss* is what
the crop model gives up when the date chosen by the emulator is used in place of its own best date."""),
code("""sims = pd.read_csv(f"{DATA}/crop_models.csv")
sim = sims[sims.year < 2024].groupby(["model", "site", "offset"])["yield"].median()
check = []
for (model, s), o in best.stack().swaplevel().items():
    x = sim.loc[(model, s)]
    check.append({"site": s, "model": model, "date of the emulator": day(s, o), "date of the crop model": day(s, x.idxmax()),
                  "attainable gain (t/ha)": x.max() - x[0], "loss with the emulator (t/ha)": x.max() - x[o]})
check = pd.DataFrame(check).set_index(["site", "model"]).sort_index().round(2)
m = grid.merge(sims, on=["model", "site", "offset", "year"], suffixes=("", "_sim")).dropna(subset=["yield", "yield_sim"])
print("yield error of the emulators in these seasons (RMSE, t/ha):",
      m.groupby("model").apply(lambda g: np.sqrt(((g["yield"] - g["yield_sim"]) ** 2).mean()), include_groups=False).round(2).to_dict())
check"""),

md("""<a id="6"></a>
## 6. Following the season

The field was sown in 2024 on the date with the highest DSSAT median (the yield of the AquaCrop emulator has
the level *caution*). From then on, the weather is known up to today and the rest of the cycle is not. The
rest is taken from **each past year** in turn, which gives one scenario per year:

- the **median** of the scenarios is the expected yield;
- the **band** has 80 % of them, widened by the error of the emulator;
- the difference to the yield **without water stress** is what the lack of water costs so far.

Repeating it every week shows how the expectation changes. Only years before 2024 are used, so this is what
could have been known at the time. At the end, the crop models run with the weather that really happened show
whether the forecast was right.

*In the web app: tab **Crop monitoring**, for the season in progress, with the weather up to today and a
16-day forecast.*"""),
code("""from cropemu.features import WeatherSeries, soil_features


def follow(model, s, sowing, step=7):
    \"\"\"Expected yield as the season advances: one row per date on which the season is looked at.\"\"\"
    emu, p, w = EMU[model], sites.loc[s], WEATHER[s]
    col, factor = YIELD[model]
    cult, soil = cultivar(model, s), soil_features(emu.training_soil(SOIL[s], p.lat))
    days = pd.date_range(sowing - pd.Timedelta(days=30), sowing + pd.Timedelta(days=365 if model == "AquaCrop" else emu.weather_days_after))
    maturity = int(simulate(model, s, [sowing]).outputs[MATURITY[model]].iloc[0])
    X, key = [], []
    for k in range(0, maturity + step, step):                      # days after sowing with known weather
        for y in range(1984, sowing.year):
            past = w.reindex(days - (sowing - sowing.replace(year=y)))
            if past[["tmax", "tmin", "srad", "rain"]].isna().any().any():
                continue
            mix = pd.DataFrame(np.where((days <= sowing + pd.Timedelta(days=k))[:, None], w.reindex(days), past), index=days, columns=w.columns)
            series = WeatherSeries(mix, p.lat, p.elev)
            X.append(emu.inputs(series, p.lat, soil, [sowing], cult)); key.append((k, y))
    X, index = pd.concat(X), pd.MultiIndex.from_tuples(key, names=["day", "year"])
    # the input `water` is 1 in a rainfed season and 0 without water stress
    v = pd.DataFrame({irrigated: emu.predict_inputs(X.assign(water=float(not irrigated))).outputs[col].to_numpy() * factor for irrigated in (False, True)}, index=index)
    g = v[False].groupby("day")
    r = pd.DataFrame({"expected": g.median(), "p10": g.quantile(0.1), "p90": g.quantile(0.9), "no_stress": v[True].groupby("day").median(),
                      "gap": (v[True] - v[False]).clip(lower=0).groupby("day").median()})
    e = 1.28 * ERROR[model]                                        # emulator error added to the range of the scenarios
    return r.assign(low=(r.expected - np.hypot(r.expected - r.p10, e)).clip(lower=0), high=r.expected + np.hypot(r.p90 - r.expected, e),
                    date=[sowing + pd.Timedelta(days=d) for d in r.index], scenarios=g.count())


SOWN = {s: pd.Timestamp(f"2024-{sites.planting[s]}") + pd.Timedelta(days=int(best.loc[s, "DSSAT"])) for s in sites.index}
SEASON = {(m, s): follow(m, s, SOWN[s]) for s in sites.index for m in EMU}
FINAL = {(m, s): sims[(sims.model == m) & (sims.site == s) & (sims.year == 2024) & (sims.offset == best.loc[s, "DSSAT"])].iloc[0] for m, s in SEASON}
SOWN"""),
code("""rows = []
for (model, s), r in SEASON.items():
    at = lambda d: r.expected.iloc[np.abs(r.index - d).argmin()]
    f, last = FINAL[(model, s)]["yield"], r.iloc[-1]
    inside = ((r.low <= f) & (f <= r.high)).mean()
    rows.append({"site": s, "model": model, "sown": SOWN[s].strftime("%d %b"), "at sowing": at(0), "day 28": at(28), "day 63": at(63), "day 91": at(91),
                 "at maturity": last.expected, "crop model": f, "water gap at the end": last.gap, "dates with the crop model inside the band (%)": 100 * inside})
follow_up = pd.DataFrame(rows).set_index(["site", "model"]).round(2)
follow_up"""),
code("""import matplotlib.dates as mdates


def months(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))


def draw_season(ax, s):
    for model in EMU:
        r, c = SEASON[(model, s)], COLOR[model]
        ax.fill_between(r.date, r.low, r.high, color=c, alpha=0.13, lw=0)
        ax.plot(r.date, r.expected, color=c, lw=1.8, label=model)
        ax.plot(r.date, r.no_stress, color=c, lw=1, ls=":")
        ax.plot(SOWN[s] + pd.Timedelta(days=int(FINAL[(model, s)].maturity)), FINAL[(model, s)]["yield"], "D", color=c, ms=6.5, mec="white", zorder=5)
    ax.set_ylim(0, None); months(ax)


fig, ax = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
for a, s in zip(ax, sites.index):
    draw_season(a, s); panel(a, f"{s}, sown on {SOWN[s].day} {SOWN[s]:%b %Y}", "expected yield, t/ha · 80 % band")
ax[1].legend(loc="lower right", ncol=2)
show(fig, "The season week by week (dotted: without water stress; diamond: crop model at the end)")"""),
code("""def dashboard(s, model="DSSAT", today=None):
    \"\"\"The season of one place as in the tab Crop monitoring of the web app; `today`: days after sowing (default: maturity).\"\"\"
    r, w, sown, c = SEASON[(model, s)], WEATHER[s], SOWN[s], COLOR[model]
    r = r if today is None else r[r.index <= today]
    now, n = r.iloc[-1], np.arange(0, 131)
    when = sown + pd.to_timedelta(n, "D")
    seen = n <= r.index[-1]
    same_days = lambda col, y: w[col].reindex(sown.replace(year=y) + pd.to_timedelta(n, "D")).to_numpy()
    past = {col: np.array([same_days(col, y) for y in range(1984, sown.year)]) for col in ("rain", "tmax")}
    rain, usual = np.cumsum(same_days("rain", sown.year)), np.cumsum(past["rain"], axis=1)

    fig = plt.figure(figsize=(11, 8.2))
    main = fig.add_gridspec(1, 1, left=0.05, right=0.98, top=0.74, bottom=0.44)
    tiles = fig.add_gridspec(1, 4, left=0.024, right=0.99, top=0.95, bottom=0.845, wspace=0.06)
    small = fig.add_gridspec(1, 2, left=0.05, right=0.98, top=0.30, bottom=0.05, wspace=0.13)
    tile(fig.add_subplot(tiles[0]), "Expected yield", f"{now.expected:.2f} t/ha", f"80 % range {now.low:.2f}-{now.high:.2f}", main=True)
    tile(fig.add_subplot(tiles[1]), "Change since sowing", f"{now.expected - r.expected.iloc[0]:+.2f} t/ha", f"{r.expected.iloc[0]:.2f} expected at sowing")
    tile(fig.add_subplot(tiles[2]), "Yield gap (water)", f"{now.gap:.2f} t/ha", f"of {now.no_stress:.2f} without water stress")
    tile(fig.add_subplot(tiles[3]), "Rain since sowing", f"{rain[seen][-1]:.0f} mm", f"median of the past years: {np.nanmedian(usual, axis=0)[seen][-1]:.0f} mm")

    a = fig.add_subplot(main[0])
    a.fill_between(r.date, r.low, r.high, color=c, alpha=0.14, lw=0, label="80 % range (scenarios + emulator error)")
    a.fill_between(r.date, r.expected, r.no_stress, where=r.no_stress > r.expected, color=RED, alpha=0.16, lw=0, label="yield gap")
    a.plot(r.date, r.no_stress, color=GRAY, ls="--", lw=1.3, label="no water stress")
    a.plot(r.date, r.expected, color=c, lw=2, marker="o", ms=5, mec="white", label="rainfed (median)")
    if today is None:
        a.plot(sown + pd.Timedelta(days=int(FINAL[(model, s)].maturity)), FINAL[(model, s)]["yield"], "D", color=VIOLET, ms=7, mec="white", zorder=5, label="crop model, weather of the season")
    a.set_ylim(0, None); a.set_xlim(sown - pd.Timedelta(days=2), when[-1]); months(a); a.legend(ncol=5, loc="lower left", fontsize=7.5)
    panel(a, "Expected yield along the season", "t/ha · each point: weather known up to that day, then each past year")

    a = fig.add_subplot(small[0])
    a.fill_between(when, *np.nanquantile(usual, [0.1, 0.9], axis=0), color=GRAY, alpha=0.18, lw=0, label="80 % of the past years")
    a.plot(when, np.nanmedian(usual, axis=0), color=GRAY, ls="--", lw=1.3, label="median"); a.plot(when[seen], rain[seen], color=BLUE, lw=2, label="this season")
    a.set_xlim(when[0], when[-1]); months(a); a.legend(loc="upper left"); panel(a, "Rain accumulated since sowing", "mm")
    a = fig.add_subplot(small[1])
    for col, color in (("tmax", ORANGE), ("tmin", BLUE)):
        a.plot(when[seen], same_days(col, sown.year)[seen], color=color, lw=1.4, label=col.capitalize())
    a.plot(when, np.nanmedian(past["tmax"], axis=0), color=GRAY, lw=0.9, label="Tmax, past years")
    a.set_xlim(when[0], when[-1]); months(a); a.set_ylim(a.get_ylim()[0] - 5, None); a.legend(ncol=3, loc="lower left"); panel(a, "Daily temperature", "°C")
    show(fig, f"{s}, sown on {sown.day} {sown:%B %Y}, {model} emulator, day {r.index[-1]}", layout=False)


dashboard("Londrina", today=63)
dashboard("Londrina")"""),
md("""Change the place, the model or `today` to see the season as it was known on another day:
`dashboard("Ames", "AquaCrop", today=42)`.

**How to read it.** At sowing, the expected yield is only the climate of the place. It becomes informative
as the weather of the season is known: in tests on 30 past seasons, from about 30 days after sowing in AquaCrop
and 75 days in DSSAT. An expectation that falls together with a growing distance to the dotted line means that
water is being lost to the crop; if it falls without that distance, the cause is another one, such as
temperature or radiation.

### Figure of the article"""),
code("""with plt.rc_context({"figure.facecolor": "white", "font.size": 8}):
    fig, ax = plt.subplots(2, 3, figsize=(7.4, 5.2), sharey=True)
    for j, s in enumerate(sites.index):
        draw_dates(ax[0, j], s); draw_season(ax[1, j], s)
        for model in EMU:
            x = sim.loc[(model, s)]
            ax[0, j].plot(x.index, x, color=COLOR[model], lw=1.1, ls="--", label=f"{model} crop model")
        ax[0, j].set_title(f"({'abc'[j]}) {s}, {sites.country[s]}", fontsize=8.5, loc="left")
        ax[1, j].set_title(f"({'def'[j]}) {s}, sown on {SOWN[s].day} {SOWN[s]:%b}", fontsize=8.5, loc="left")
        for a in ax[:, j]:
            a.tick_params(labelsize=7.5)
    ax[0, 0].set_ylim(0, max(dates.p90.max(), max(r.high.max() for r in SEASON.values())) * 1.03)
    for a in ax[:, 0]:
        a.set_ylabel("Yield (t ha$^{-1}$)", fontsize=8.5)
    h, l = ax[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=4, fontsize=8)
    fig.tight_layout(rect=(0, 0.045, 1, 0.965), h_pad=3.2)
    left = ax[0, 0].get_tightbbox().transformed(fig.transFigure.inverted()).x0
    for a, title in ((ax[0, 0], "Decision: yield by sowing date, 1994-2023"), (ax[1, 0], "Monitoring: expected yield along the 2024 season")):
        fig.text(left, a.get_position().y1 + 0.052, title, fontsize=9.5, fontweight="bold")
    if os.environ.get("CROPEMU_FIGURE"):
        fig.savefig(os.environ["CROPEMU_FIGURE"], dpi=400)
    plt.show()"""),

md("""# What else can be done

The example used one question. The chapters below are other uses of the same function, `simulate`; each one is
independent of the others and can be adapted to your problem."""),
md("""<a id="7"></a>
## 7. Date and maturity group together

The cultivar changes the best date. Here every date is combined with five maturity groups, from 1.5 groups
earlier to 1.5 groups later than the usual one: 4,050 seasons for one model at the three places.

*In the web app: tab **Cultivars**, for one sowing date at a time.*"""),
code("""SHIFT = [-1.5, -0.75, 0, 0.75, 1.5]
fig, ax = plt.subplots(1, 3, figsize=(11, 3.7))
for a, s in zip(ax, sites.index):
    d = sowing_dates(s, PAST)
    z = np.array([pd.Series(simulate("DSSAT", s, [x[2] for x in d], shift=k).outputs["HWAM"].to_numpy() / 1000).groupby([x[0] for x in d]).median() for k in SHIFT])
    im = a.pcolormesh(range(len(OFFSETS)), range(5), z, cmap="Greens", edgecolor="white", lw=1.2); a.grid(False)
    i, j = np.unravel_index(z.argmax(), z.shape); a.plot(j, i, "*", color=ORANGE, ms=14, mec="white")
    a.set_xticks(range(0, len(OFFSETS), 2), [day(s, o) for o in OFFSETS[::2]]); a.set_yticks(range(5), [f"{sites.maturity_group[s] + k:.1f}" for k in SHIFT])
    panel(a, f"{s}: highest {z.max():.2f} t/ha", "maturity group by sowing date, t/ha"); fig.colorbar(im, ax=a, orientation="horizontal", pad=0.13, aspect=35)
show(fig, "Median DSSAT yield, 1994-2023 (star: highest)")"""),

md("""<a id="8"></a>
## 8. Irrigation and the water gap

`irrigated=True` simulates the season without water stress. The difference to the rainfed yield is the yield gap due to
water: how much irrigation could add at most, and in how many years.

*In the web app: option **No water stress** in the sidebar and tab **Many years**.*"""),
code("""rows = []
for model in EMU:
    col, factor = YIELD[model]
    for s in sites.index:
        d = [x[2] for x in sowing_dates(s, PAST, [0])]
        rf, wet = (simulate(model, s, d, irrigated=i).outputs[col].to_numpy() * factor for i in (False, True))
        rows.append(pd.DataFrame({"model": model, "site": s, "year": list(PAST), "rainfed": rf, "gap": np.clip(wet - rf, 0, None)}))
water = pd.concat(rows, ignore_index=True)

fig, ax = plt.subplots(1, 3, figsize=(11, 3.1), sharey=True)
for a, s in zip(ax, sites.index):
    x = water[(water.model == "DSSAT") & (water.site == s)]
    a.fill_between(x.year, x.rainfed, x.rainfed + x.gap, color=RED, alpha=0.18, lw=0, label="yield gap"); a.plot(x.year, x.rainfed + x.gap, color=GRAY, ls="--", lw=1.2, label="no water stress")
    a.plot(x.year, x.rainfed, color=BLUE, lw=1.8, marker="o", ms=4, mec="white", label="rainfed"); panel(a, s, "DSSAT yield by year, t/ha")
ax[0].set_ylim(0, None); ax[2].legend(ncol=3, loc="lower center", fontsize=7.5)
show(fig, "What the lack of water costs, usual planting day")
g = water.groupby(["site", "model"])["gap"]
pd.DataFrame({"median gap (t/ha)": g.median(), "years with a gap above 1 t/ha (%)": 100 * g.apply(lambda v: (v > 1).mean())}).round(2)"""),

md("""<a id="9"></a>
## 9. Plant population

The population is part of the cultivar dictionary (`population`, plants/m², trained from 15 to 50).

*In the web app: field **Plant population** in the sidebar.*"""),
code("""POPULATION = [15, 20, 25, 30, 35, 40, 45, 50]
SITE_COLOR = dict(zip(sites.index, (AQUA, VIOLET, YELLOW)))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.1), sharey=True)
for a, model in zip(ax, EMU):
    col, factor = YIELD[model]
    for s in sites.index:
        p, d = sites.loc[s], [x[2] for x in sowing_dates(s, PAST, [0])]
        y = [EMU[model].predict(WEATHER[s], lat=p.lat, elev=p.elev, soil=SOIL[s], sowing=d,
                                cultivar={**cultivar(model, s), "population": n}).outputs[col].median() * factor for n in POPULATION]
        a.plot(POPULATION, y, color=SITE_COLOR[s], lw=1.8, marker="o", ms=4, mfc="white", label=s)
    panel(a, model, "median yield, t/ha · by plants/m²")
ax[0].set_ylim(0, None); ax[0].legend(ncol=3, loc="lower right")
show(fig, "Yield by plant population")"""),

md("""<a id="10"></a>
## 10. Climate scenarios

The same 30 years with 2 °C more, 20 % less rain and more CO₂, on the usual date. The scenarios are inside the ranges
used in training (−1 to +4 °C, rain × 0.7 to 1.3, CO₂ from 350 to 800 ppm).

*In the web app: tab **Climate scenarios**.*"""),
code("""CLIMATE = {"observed": {}, "+2 °C": {"dt": 2.0}, "rain −20 %": {"rain_factor": 0.8}, "+2 °C, rain −20 %, 550 ppm": {"dt": 2.0, "rain_factor": 0.8, "co2": 550}}
rows = []
for model in EMU:
    col, factor = YIELD[model]
    for s in sites.index:
        d = [x[2] for x in sowing_dates(s, PAST, [0])]
        for name, o in CLIMATE.items():
            rows.append((model, s, name, simulate(model, s, d, **o).outputs[col].median() * factor))
climate = pd.DataFrame(rows, columns=["model", "site", "scenario", "yield"]).pivot(index=["model", "site"], columns="scenario", values="yield")[list(CLIMATE)]
change = 100 * climate.div(climate["observed"], axis=0) - 100
fig, ax = plt.subplots(1, 2, figsize=(11, 3.3), sharey=True)
for a, model in zip(ax, EMU):
    for k, (name, color) in enumerate(zip(list(CLIMATE)[1:], (ORANGE, RAIN, VIOLET))):
        a.bar(np.arange(3) + (k - 1) * 0.26, change.loc[model].loc[sites.index, name], width=0.23, color=color, label=name)
    a.axhline(0, color=NAVY, lw=0.8); a.set_xticks(range(3), sites.index); panel(a, model, "change in the median yield, %")
ax[0].legend(loc="best", fontsize=7.5); show(fig, "The same 30 years in another climate")
change.round(0)"""),
code("""# warming and CO2 together, DSSAT, against the observed weather and CO2 of each year (red: loss, blue: gain)
WARMING, CO2 = [0, 1, 2, 3, 4], [400, 500, 600, 700, 800]
fig, ax = plt.subplots(1, 3, figsize=(11, 3.7))
for a, s in zip(ax, sites.index):
    d = [x[2] for x in sowing_dates(s, PAST, [0])]
    z = np.array([[simulate("DSSAT", s, d, dt=t, co2=c).outputs["HWAM"].median() for c in CO2] for t in WARMING]) / 1000
    z = 100 * z / climate.loc[("DSSAT", s), "observed"] - 100
    a.pcolormesh(range(5), range(5), z, cmap="RdBu", vmin=-50, vmax=50, edgecolor="white", lw=1.5); a.grid(False)
    for (i, j), v in np.ndenumerate(z):
        a.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=8, color="white" if abs(v) > 32 else NAVY)
    a.set_xticks(range(5), CO2); a.set_yticks(range(5), [f"+{t} °C" for t in WARMING]); a.set_xlabel("CO$_2$ (ppm)"); panel(a, s, "change in the median yield, %")
show(fig, "Warming and CO$_2$ together, DSSAT emulator")"""),

md("""<a id="11"></a>
## 11. Which traits of the cultivar matter

Each DSSAT coefficient is moved 5 % down and up from the default, one at a time (or up to the limit of the training
range, when it is closer). A longer bar means that the yield
depends more on that trait at that place, which helps to choose what to measure or to calibrate first.

*In the web app: tab **Cultivars**, sensitivity.*"""),
code("""TRAITS = {"CSDL": "critical day length", "LFMAX": "max. leaf photosynthesis", "SFDUR": "seed filling duration", "FL-SD": "flowering to first seed",
          "SD-PM": "first seed to maturity", "SDPDV": "seeds per pod", "WTPSD": "max. seed weight"}
DOMAIN = EMU["DSSAT"].card["domain"]
fig, ax = plt.subplots(1, 3, figsize=(11, 3.3), sharey=True)
for a, s in zip(ax, sites.index):
    p, d, c0 = sites.loc[s], [x[2] for x in sowing_dates(s, PAST, [0])], cultivar("DSSAT", s)
    run = lambda c: EMU["DSSAT"].predict(WEATHER[s], lat=p.lat, elev=p.elev, soil=SOIL[s], sowing=d, cultivar=c).outputs["HWAM"].median()
    y0 = run(c0)
    for i, k in enumerate(TRAITS):
        for f, col in ((0.95, ORANGE), (1.05, BLUE)):
            a.barh(i + (0.2 if f > 1 else -0.2), 100 * run({**c0, k: np.clip(c0[k] * f, DOMAIN[k]["min"], DOMAIN[k]["max"])}) / y0 - 100, height=0.38, color=col, label=f"{100 * f - 100:+.0f} %" if i == 0 else None)
    a.set_yticks(range(len(TRAITS)), TRAITS.values()); a.axvline(0, color=NAVY, lw=0.8); a.grid(axis="x"); a.grid(False, axis="y"); panel(a, s, "change in the median yield, %")
ax[0].legend(); show(fig, "What a change of 5 % in each trait does to the yield")"""),

md("""<a id="12"></a>
## 12. Calibration with observed yields

Thousands of candidate cultivars can be tried in seconds. Here the "observations" are **synthetic**: ten seasons at
Londrina of a cultivar with a hidden maturity group and photosynthesis, with noise added. The
search finds the pair that best fits the yield and the maturity date; five other seasons check it. With real data,
replace `yield_obs` and `maturity_obs` with yours; [`your_data.ipynb`](your_data.ipynb) does it from spreadsheets."""),
code("""rng, emu, s = np.random.default_rng(1), EMU["DSSAT"], "Londrina"
d = [x[2] for x in sowing_dates(s, range(2008, 2023), [0])]
p = sites.loc[s]
hidden = emu.cultivar(mg=7.1, LFMAX=1.12)
truth = emu.predict(WEATHER[s], lat=p.lat, elev=p.elev, soil=SOIL[s], sowing=d, cultivar=hidden).outputs
yield_obs = truth["HWAM"].to_numpy() / 1000 + rng.normal(0, 0.25, len(d)); maturity_obs = truth["MDAT_dap"].to_numpy() + rng.normal(0, 2, len(d))

X = emu.inputs(WEATHER[s], p.lat, SOIL[s], d, cultivar("DSSAT", s), elev=p.elev)      # computed once; a candidate only changes the cultivar
candidates = [(mg, lf) for mg in np.arange(5.5, 8.01, 0.1) for lf in np.arange(1.0, 1.181, 0.01)]
fit, test = np.arange(len(d)) < 10, np.arange(len(d)) >= 10
score = []
for mg, lf in candidates:
    o = emu.predict_inputs(X.assign(**emu.cultivar(mg=mg, LFMAX=lf))).outputs
    e = o["HWAM"].to_numpy() / 1000 - yield_obs, o["MDAT_dap"].to_numpy() - maturity_obs
    score.append([np.sqrt((e[0][fit] ** 2).mean()), np.sqrt((e[1][fit] ** 2).mean()), np.sqrt((e[0][test] ** 2).mean()), np.sqrt((e[1][test] ** 2).mean())])
score = pd.DataFrame(score, index=pd.MultiIndex.from_tuples(candidates, names=["mg", "LFMAX"]), columns=["yield, fit", "maturity, fit", "yield, check", "maturity, check"])
chosen = (score["yield, fit"] / 0.25 + score["maturity, fit"] / 2).idxmin()                  # errors divided by the noise of each observation
default = emu.predict_inputs(X).outputs
print(f"{len(candidates) * len(d):,} seasons tried; hidden: MG 7.1, LFMAX 1.12; found: MG {chosen[0]:.1f}, LFMAX {chosen[1]:.2f}")
print(f"yield RMSE in the check seasons: {np.sqrt(((default['HWAM'].to_numpy() / 1000 - yield_obs)[test] ** 2).mean()):.2f} t/ha with the default cultivar, {score.loc[chosen, 'yield, check']:.2f} after calibration")

calibrated = emu.predict_inputs(X.assign(**emu.cultivar(mg=chosen[0], LFMAX=chosen[1]))).outputs
fig, ax = plt.subplots(1, 3, figsize=(11, 3.3), width_ratios=[1.35, 1, 1])
z = (score["yield, fit"] / 0.25 + score["maturity, fit"] / 2).unstack()
im = ax[0].pcolormesh(z.columns, z.index, z, cmap="Greens_r", vmax=float(z.quantile(0.6).median())); ax[0].grid(False); fig.colorbar(im, ax=ax[0])
ax[0].plot(chosen[1], chosen[0], "*", color=ORANGE, ms=14, mec="white", label="found"); ax[0].plot(1.12, 7.1, "o", mfc="none", mec=RED, ms=10, label="hidden"); ax[0].legend()
panel(ax[0], "Error of every candidate", "maturity group by LFMAX · dark: better fit")
for a, col, obs, f, title in ((ax[1], "HWAM", yield_obs, 1000, "Yield"), (ax[2], "MDAT_dap", maturity_obs, 1, "Maturity")):
    for out, color, name in ((default, GRAY, "default cultivar"), (calibrated, BLUE, "calibrated")):
        a.plot(obs[test], out[col].to_numpy()[test] / f, "o", color=color, ms=6, mec="white", label=name)
    lim = [min(a.get_xlim()[0], a.get_ylim()[0]), max(a.get_xlim()[1], a.get_ylim()[1])]; a.plot(lim, lim, color="#cdd5c6", lw=1, zorder=0)
    panel(a, title, ("t/ha" if f > 1 else "days") + " · simulated by observed, check seasons")
ax[1].legend(fontsize=7.5); show(fig, "Calibration with synthetic observations")"""),

md("""<a id="13"></a>
## 13. A map of a region

This is where the emulators gain most: many points in one run. Twenty points in and around Paraná, Brazil, one per degree, with 20 seasons
each and one soil and one weather series per point, also read from the repository. For another region, make the table of points and use
`soilgrids.fetch_many(points)` and `fetch_many(points, start, end)`. A finer map is in chapter 9 of
[`dssat_soybean.ipynb`](dssat_soybean.ipynb).

*Not in the web app, which works with one place at a time.*"""),
code("""map_soil = pd.read_csv(f"{DATA}/map_soil.csv")
map_weather = pd.read_csv(f"{DATA}/map_weather.csv.gz", index_col="date", parse_dates=True)
LOW = 2.5                                                      # t/ha: yield of a poor year in the risk map
rows = []
for point, w in map_weather.groupby("id"):
    lat, lon = map(float, point.split("_"))
    r = EMU["DSSAT"].predict(w.drop(columns=["id", "elev"]), lat=lat, elev=w["elev"].iloc[0], soil=map_soil[map_soil.id == point].drop(columns="id"),
                             sowing=[f"{y}-10-31" for y in range(2004, 2024)], cultivar=EMU["DSSAT"].cultivar(lat=lat))
    y = r.outputs["HWAM"] / 1000
    rows.append((lat, lon, y.median(), 100 * (y < LOW).mean()))
region = pd.DataFrame(rows, columns=["lat", "lon", "yield", "risk"])
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for a, c, cmap, title, unit in ((ax[0], "yield", "Greens", "Median yield", "t/ha"), (ax[1], "risk", "Reds", "Risk", f"% of years below {LOW} t/ha")):
    z = region.pivot(index="lat", columns="lon", values=c)
    im = a.pcolormesh(z.columns, z.index, z, cmap=cmap, edgecolor="white", lw=1.5); a.grid(False); a.set_aspect("equal")
    lim = im.get_clim()
    for lat, lon, v in region[["lat", "lon", c]].to_numpy():
        a.text(lon, lat, f"{v:.1f}" if c == "yield" else f"{v:.0f}", ha="center", va="center", fontsize=8.5, color="white" if v > lim[0] + 0.6 * (lim[1] - lim[0]) else NAVY)
    a.set_xticks(z.columns, [f"{-x:.0f}°W" for x in z.columns]); a.set_yticks(z.index, [f"{-y:.1f}°S" for y in z.index]); panel(a, title, unit)
show(fig, "Paraná, Brazil, and its borders: soybean sown on 31 October, 2004-2023, DSSAT emulator")"""),

md("""<a id="14"></a>
## 14. Your own place and data

Change the coordinates, the usual planting day and the length of the cycle, set `RUN = True` and run the cell:
the weather (NASA POWER) and the soil (SoilGrids) are downloaded, about a minute the first time, and the sowing window is
drawn. This is the only cell that needs these services; if SoilGrids does not answer, save the profile as a CSV with the columns of
`Londrina_soil.csv` and read it in place of `soilgrids.fetch`. Station weather,
measured soils, seasons and observed yields can also be read from spreadsheets (`cropemu.io.read_weather`,
`read_soils`, `read_seasons`) or from DSSAT files: see [`your_data.ipynb`](your_data.ipynb)."""),
code("""RUN = False
NAME, LAT, LON, PLANTING, CYCLE_DAYS = "My place", -12.55, -55.71, "10-15", 110

if RUN:
    %pip install -q "cropemu[soil]"
    from cropemu.soil import soilgrids
    from cropemu.weather import fetch, fill_gaps

    w = fetch(LAT, LON, "1984-01-01", "2025-12-31")
    WEATHER[NAME], SOIL[NAME] = fill_gaps(w), soilgrids.fetch(LAT, LON)
    sites.loc[NAME, ["country", "lat", "lon", "planting", "cycle_days", "elev"]] = ["", LAT, LON, PLANTING, CYCLE_DAYS, w.attrs["elev"]]
    d = sowing_dates(NAME, PAST)
    fig, ax = plt.subplots(figsize=(6, 3))
    for model in EMU:
        col, factor = YIELD[model]
        y = simulate(model, NAME, [x[2] for x in d]).outputs[col].to_numpy() * factor
        q = pd.Series(y).groupby([x[0] for x in d]).quantile([0.1, 0.5, 0.9]).unstack()
        ax.fill_between(q.index, q[0.1], q[0.9], color=COLOR[model], alpha=0.13, lw=0); ax.plot(q.index, q[0.5], color=COLOR[model], label=model)
    ax.set_xticks(OFFSETS[::2], [day(NAME, o) for o in OFFSETS[::2]]); panel(ax, NAME, "yield, t/ha · median and 10-90 %"); ax.legend(); show(fig)"""),

md(f"""<a id="15"></a>
## 15. In the classroom

Suggestions of exercises. They can be done here or, without code, in the [web app]({APP}).

1. **Phenology.** In chapter 3, change the sowing date by one month at each place. How do the days to flowering
   and maturity change in DSSAT and in AquaCrop? Which of the two responds to the day length?
2. **Water.** Run the same season with `irrigated=True`. In which place is the water gap larger? In which years?
3. **Risk.** In chapter 4, choose a date for a farmer who cannot lose more than one year in ten. Is it the date
   with the highest median?
4. **Uncertainty.** Where do the two models disagree about the date? What information would settle it?
5. **Monitoring.** In chapter 6, follow a dry season, for example
   `follow("DSSAT", "Ames", pd.Timestamp("2012-05-03"))` or Londrina sown on 31 October 2023.
   When does the expected yield start to approach the final one?

<a id="16"></a>
## 16. Limits

- The emulators reproduce the crop models, not the field. The models were not calibrated for these places, and
  nitrogen, pests, diseases and harvest losses are not simulated.
- A date also has to respect the official sowing calendar and the climate risk zoning of the region, and to leave
  room for the next crop.
- AquaCrop yields have the level *caution*: use them for comparisons. A yield close to zero may be a crop that did
  not emerge, which the emulator does not identify.
- Look at `out_of_domain` before using a season: outside the training data, the result is an extrapolation.
- Three places and one season illustrate the use; they do not measure the skill. The tests are in the article."""),
]

if __name__ == "__main__":
    out = Path(sys.argv[1]) / "application.ipynb"
    nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
    for i, c in enumerate(nb.cells):
        c["id"] = f"app-{i:02d}"
    nbf.write(nb, out)
    print(out)
