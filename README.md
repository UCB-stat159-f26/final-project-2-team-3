# Berkeley Police Data Analysis

**Team 3** · Oscar Cheng, Daniel Lin, Yukai Qiu, and Arthur Sanchez

This STAT 159 team project uses public Berkeley Police Department (BPD) records to study how reported incidents and police activity vary by place, time, and call type. The project addresses eight research questions. The analyses compare collisions with traffic stops by area and with traffic-related calls by hour, examine how calls for service relate to use of force by street block, and summarize police cases by ZIP code, occurrence weekday, and their links to calls for service. The results describe patterns in recorded events.

## Project Links

[![Launch on Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-2-team-3/HEAD?urlpath=lab/tree/notebooks/combined/traffic_safety.ipynb)

- [Main report](main.ipynb) — Research questions, findings, and links to the analyses.
- [Project website](https://ucb-stat159-f26.github.io/final-project-2-team-3/) — Browse the report, notebooks, and reproducibility instructions.

## Datasets

The City of Berkeley Police Department (BPD) publishes all six source datasets through the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search). Five support the analyses, and the original arrest log is included for comparison in the exploratory data analysis. The official CSV downloads can change over time. Use the repository snapshots in `data/raw/` to reproduce the published results.

| Dataset | Description | Links |
| --- | --- | --- |
| Calls for service | Logged incidents with call type, creation time, source, and disposition. | [BPD CSV download](https://hub.arcgis.com/api/download/v1/items/3be134af40954e19a3d308779a65f175/csv?layers=0) · [Repository snapshot](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/data/raw/calls_for_service.csv) |
| Traffic collisions | Reported collisions with local date and time, location, involved parties, and injury severity. | [BPD CSV download](https://hub.arcgis.com/api/download/v1/items/fcb1720b81844fed9d2212ffe2f35c74/csv?layers=0) · [Repository snapshot](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/data/raw/collisions.csv) |
| Police stops | Stop records with location, time, reason, and recorded stop outcomes. | [BPD CSV download](https://www.arcgis.com/sharing/rest/content/items/078f7d987228453ca30cf7a99311d8de/data) · [Repository snapshot](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/data/raw/stops.csv) |
| Use of force | Reported force records with incident identifiers, dates, locations, and force types. | [BPD CSV download](https://www.arcgis.com/sharing/rest/content/items/589c81d7e33f49748525c9c9df751ab7/data) · [Repository snapshot](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/data/raw/use_of_force.csv) |
| Police cases | Case numbers, occurrence times, incident types, statutes, and ZIP codes. A case may have several statute rows. The file is named `arrests.csv` and has no arrest outcome field. | [BPD CSV download](https://hub.arcgis.com/api/download/v1/items/4f77ec668f354c24aeabc101cfc23e35/csv?layers=0) · [Repository snapshot](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/data/raw/arrests.csv) |
| Original arrest log | Arrest records used in the EDA to assess historical coverage and case-ID overlap. | [BPD CSV download](https://hub.arcgis.com/api/download/v1/items/1c7ee9682ff84bf08bc833e43ab6286b/csv?layers=0) · [Repository snapshot](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/data/raw/arrests_log_original.csv) |

## Repository Structure

```text
final-project-2-team-3/
│
├── data/
│   ├── raw/                         # Original BPD datasets
│   └── processed/                   # Cleaned data and summary tables
│
├── notebooks/
│   ├── eda.ipynb                    # Exploratory data analysis
│   ├── original/                    # Individual research notebooks
│   └── combined/                    # Topic notebooks published on the website
│
├── src/                             # Reusable Python functions
├── tests/                           # Unit tests for helper functions
│
├── outputs/
│   └── figures/                     # Generated plots and visualizations
│
├── main.ipynb                       # Main research report
├── team_contributions_reflections.ipynb
│                                     # Team contributions and reflections
│
├── myst.yml                         # MyST website configuration
├── environment.yml                  # Conda environment and dependencies
├── Makefile                         # Environment setup and notebook execution
├── .github/
│   └── workflows/
│       └── deploy.yml               # GitHub Pages deployment workflow
│
├── LICENSE                         # Project licensing information
└── instructions.md                  # Course project requirements
```

## Reproduce the analysis

With GNU Make and Conda available, run these commands from the repository root:

```sh
make env
make all
```

`make env` creates or updates the `stat159-final` environment from `environment.yml`. `make all` runs every notebook in that environment, with the main report last. The analyses regenerate their tables and figures, and the executed notebooks are saved to `_build/executed/`.

## Testing

From the repository root, create and activate the shared Conda environment, then run the full test suite.

```sh
conda env create -f environment.yml
conda activate stat159-final
python -m pytest -q
```

If the environment already exists, run `conda env update -f environment.yml` to update it. To reproduce an analysis, start JupyterLab with `jupyter lab` from the repository root and run the corresponding notebook from top to bottom.

## License

This project follows the principles of reproducible research.

Original project code is licensed under the BSD 3-Clause License, while original written research materials and figures are licensed under Creative Commons Attribution 4.0 (CC BY 4.0).

The Berkeley Police Department datasets and third-party materials retain their original licensing and usage conditions.

See the [LICENSE](https://github.com/UCB-stat159-f26/final-project-2-team-3/blob/main/LICENSE) file for details.
