"""Weather and soil of the regional map of examples/application.ipynb (20 points of Parana, Brazil, one per degree).

    python benchmark/application_map.py

Saves NASA POWER and SoilGrids to examples/data/application/map_weather.csv.gz and map_soil.csv, so that the notebook
does not depend on the download services. Needs cropemu[soil].
"""
from pathlib import Path

import numpy as np
import pandas as pd

from cropemu.soil import soilgrids
from cropemu.weather import fetch_many, fill_gaps

OUT = Path(__file__).resolve().parents[1] / "examples" / "data" / "application"

if __name__ == "__main__":
    points = pd.DataFrame([(f"{a}_{o}", a, o) for a in np.arange(-25.5, -22.4, 1.0) for o in np.arange(-54, -49.9, 1.0)],
                          columns=["id", "lat", "lon"])
    soil = soilgrids.fetch_many(points)
    pd.concat([v.assign(id=k) for k, v in soil.items()]).to_csv(OUT / "map_soil.csv", index=False)
    weather = fetch_many(points, "2003-01-01", "2025-06-30")
    rows = [fill_gaps(w).round(2).rename_axis("date").reset_index().assign(id=k, elev=round(w.attrs["elev"])) for k, w in weather.items()]
    pd.concat(rows).to_csv(OUT / "map_weather.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
