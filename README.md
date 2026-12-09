# Project file structure

Use this layout when adding or merging analysis files. Some directories will appear as team branches are merged.

```text
data/
  raw/                          Source CSVs
  processed/                    Cleaned data and intermediate tables
notebooks/                      Research question notebooks
src/                            Reusable Python functions imported by notebooks
tests/                          Tests for functions in src/
outputs/
  figures/                      Saved plots and interactive maps
team_contributions_reflections.ipynb
                                Team contributions and individual reflections
environment.yml                 Shared project dependencies
instructions.md                 Course project specification
```

Keep the source CSVs in `data/raw/`. Save derived tables in `data/processed/` and figures in `outputs/figures/` so the main report can reuse them. Name new notebooks and outputs after the research question and give each test module a name that matches its source module, such as `src/yukai_force_utils.py` and `tests/test_yukai_force_utils.py`.
