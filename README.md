# Vienna Urban Explorer

A local research prototype for comparing hypothetical play-space closures and additions using a snapshot of Vienna's open geodata.

## Run

Python 3.9+ is sufficient. No package installation is required.

```bash
python3 app.py
```

Open http://127.0.0.1:8765. Choose a scenario, adjust the distance threshold, inspect cells and export the result as JSON. Use zoom, drag and reset to navigate the schematic district map. The first startup builds the grid and may take a few seconds.

## Method and limitations

The 500 m grid is clipped by testing cell centres against district polygons. Distances use a local equirectangular projection and are approximate straight-line distances to mapped point locations. The closest two play-space points are precomputed so a single closure can be simulated. A proposed point can be added anywhere inside Vienna.

The result counts grid centres, not residents. The map omits streets, entrances, barriers, opening hours, seasonality, capacity and population. It is not a walking-route or accessibility certification. Some mapped play spaces are sports cages. Water points are filtered to specified drinking-water types, including mobile types. Transit points may represent overlapping stops.

## Data

Datenquelle: Stadt Wien – data.wien.gv.at. The source datasets are available under CC BY 4.0 as described in the [City of Vienna terms](https://digitales.wien.gv.at/ogd-nutzungsbedingungen/). Data is normalized, projected and aggregated in this prototype. Verify the terms of each dataset before commercial deployment.

- [District boundaries](https://www.data.gv.at/katalog/datasets/2ee6b8bf-6292-413c-bb8b-bd22dbb2ad4b)
- [Play spaces](https://www.data.gv.at/katalog/datasets/bd8b518b-d812-46f9-b367-4c1b660cfc99)
- [Drinking fountains](https://www.data.gv.at/datasets/2ed52078-7e55-40ea-8036-0d89118a06f4)
- [Wiener Linien open data](https://tramwm.wienerlinien.at/de/web/guest/open-data)

Snapshot metadata includes request URLs, counts and raw response hashes. Refresh explicitly with `python3 scripts/refresh_data.py`. A failed refresh leaves the existing snapshot unchanged. Source data is not covered by the code license.

## Verify

```bash
python3 -m unittest discover -v
```

See [PRODUCT_PLAN.md](PRODUCT_PLAN.md) for the product hypothesis, competitors and commercial validation steps. Similar accessibility products exist. Novelty and commercial demand remain unproven.

## Licensing

No license has been selected for the application code. Source data retains its own attribution terms.
