"""Crop model runs and input data of the application example (examples/application.ipynb).

    python benchmark/application_sims.py [--work data/application] [--jobs 3]

Three of the independent sites (none in the training data), nine sowing dates (the GGCMI planting day and
every 7 days up to 28 days before and after), rainfed seasons sown in 1994-2024, typical maturity group of the
latitude with the default coefficients, 30 plants/m², observed CO2. AquaCrop: middle of the range of its
parameters and the thermal time of the local calendar, computed by the library as in the notebook.
Writes to examples/data/application the yields of DSSAT and AquaCrop, and the weather and soil of the sites,
so that the notebook gives the numbers of the article whatever NASA POWER or SoilGrids change later.
"""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

import cropemu
from cropemu.soil import soilgrids
from cropemu.weather import fetch, fill_gaps
from cropemu_bench import pipeline, pipeline_aquacrop
from cropemu_bench.dataset import build
from cropemu_bench.design import aquacrop as aq_design
from cropemu_bench.design.cultivars import cultivar_from_mg, mg_center
from cropemu_bench.models.aquacrop import AquaCrop

ROOT = Path(__file__).resolve().parents[1]
CROP_DIR = ROOT / "packages" / "cropemu-bench" / "tests" / "data" / "aquacrop"
OUT = ROOT / "examples" / "data" / "application"
# planting day and days to maturity of the GGCMI Phase 3 rainfed calendar
SITES = pd.DataFrame([("Londrina", "Brazil", -23.19, -51.18, "10-31", 100), ("Ames", "United States", 42.03, -93.62, "05-03", 126),
                      ("Harbin", "China", 46.20, 126.50, "05-02", 130)],
                     columns=["id", "country", "lat", "lon", "planting", "cycle_days"])
SITES["block"], SITES["koppen"], SITES["kind"] = "new", "", "new_site"
OFFSETS = range(-28, 29, 7)
YEARS = range(1994, 2025)


def seasons(points, calendar, table, design):
    rows, cultivars = [], []
    for p in points.itertuples():
        m, d = map(int, SITES.set_index("id").loc[p.id, "planting"].split("-"))
        mg = float(mg_center(p.lat))
        cid = f"H{len(cultivars):05d}"
        cul = cultivar_from_mg(table, cid, mg)
        cultivars.append(cul)
        for o in OFFSETS:
            for y in YEARS:
                rows.append({"sample": len(rows), "point": p.id, "year": y, "sowing": date(y, m, d) + timedelta(days=o),
                             "sowing_offset": o, "mg": mg, "cultivar": cid, "ecotype": cul.ecotype, "water": True,
                             "perturbed": False, "dt": 0.0, "rain_factor": 1.0, "co2": np.nan, **cul.coefficients})
    return pd.DataFrame(rows), cultivars


_original = aq_design.aquacrop_design


def middle_parameters(dssat_design, points, gdd_clim, seed=0):
    d = _original(dssat_design, points, gdd_clim)
    for n, (kind, lo, hi) in aq_design.AQ_PERTURBATIONS.items():
        d[n] = (lo + hi) / 2
    emu = cropemu.load("aquacrop-soybean-v3")
    for p in SITES.itertuples():
        w = pd.read_csv(OUT / f"{p.id}_weather.csv.gz", index_col=0, parse_dates=True)
        g = emu.cultivar(weather=w, sowing=f"2001-{p.planting}", cycle_days=p.cycle_days)["gdd_maturity"]
        print(p.id, "gdd_maturity: calendar", d.loc[d["point"] == p.id, "gdd_maturity"].unique().round(0), "library", round(g))
        d.loc[d["point"] == p.id, "gdd_maturity"] = g
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", type=Path, default=ROOT / "data" / "application")
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    elev = []
    for p in SITES.itertuples():
        w = fetch(p.lat, p.lon, pipeline.WEATHER_START, pipeline.WEATHER_END)
        elev.append(w.attrs["elev"])
        fill_gaps(w).round(3).to_csv(OUT / f"{p.id}_weather.csv.gz")
        soilgrids.fetch(p.lat, p.lon).round(4).to_csv(OUT / f"{p.id}_soil.csv", index=False)
    SITES[["id", "country", "lat", "lon", "planting", "cycle_days"]].assign(elev=elev).to_csv(OUT / "sites.csv", index=False)

    pipeline.design_seasons = seasons
    pipeline_aquacrop.aquacrop_design = middle_parameters
    d = pipeline.generate(SITES, args.work / "dssat", n_jobs=args.jobs, points_per_batch=1)
    a = pipeline_aquacrop.generate(d, args.work / "aquacrop", model=AquaCrop(crop_dir=CROP_DIR), n_jobs=args.jobs, points_per_batch=1)
    out = []
    for name, folder, ycol, scale, mcol in (("DSSAT", d, "HWAM", 1e-3, "MDAT_dap"), ("AquaCrop", a, "Y(dry)", 1.0, "MAT_dap")):
        design = pd.read_parquet(folder / "design.parquet").set_index("sample")
        _, Y, _ = build(folder, derived=True)
        z = design.loc[Y.index]
        out.append(pd.DataFrame({"site": z["point"], "model": name, "offset": z["sowing_offset"], "year": z["year"],
                                 "yield": (Y[ycol] * scale).round(3), "maturity": Y[mcol]}))
    s = pd.concat(out)
    s.to_csv(OUT / "crop_models.csv", index=False)
    print(s.groupby(["site", "model"])["yield"].describe().round(2).to_string())


if __name__ == "__main__":
    main()
