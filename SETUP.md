# STAT 159: Research Question 1 refactor

This bundle contains a **replacement notebook** for the first research question,
plus reusable Python functions and tests. It does **not** change the second
research-question notebook.

## Copy into JupyterHub

Place these files in your existing repository, keeping the folders:

```text
final-project-2-team-3/
├── data/raw/collisions.csv        # already in your repository
├── data/raw/stops.csv             # already in your repository
├── notebooks/yukai_collisions_vs_traffic_stops.ipynb
├── src/__init__.py
├── src/yukai_utils.py
└── tests/test_yukai_utils.py
```

**Important:** Back up your current notebook before replacing it. The latest
version of your notebook was not included in the uploaded repository ZIP, so this
is a reconstructed replacement based on the analysis we developed together.

## Usage

1. Open `notebooks/yukai_collisions_vs_traffic_stops.ipynb` and run cells in order.
2. Required Python packages: `pandas`, `numpy`, `matplotlib`, `folium`, `pyproj`.
   Install missing ones in your JupyterHub environment if necessary.
3. From the repository root, run the tests:

   ```bash
   python -m unittest discover -s tests -v
   ```

4. Generated plots and interactive map HTML are saved to `outputs/figures/`.

## Imported functions

- `filter_years`: date parsing and year filtering
- `clean_collisions`: retain needed columns, remove missing coordinates and duplicate events
- `clean_traffic_stops`: retain Berkeley vehicle traffic-violation stops and unique IDs
- `add_collision_coordinates`: Web Mercator to latitude/longitude conversion
- `summarize_areas`: count both types of incidents in rounded-coordinate areas

Each function is documented with a full docstring and has a standalone unit test.
The notebook keeps its explanatory Markdown, yearly bar charts, interactive
heatmaps, scatterplot, correlation, and conclusion.
