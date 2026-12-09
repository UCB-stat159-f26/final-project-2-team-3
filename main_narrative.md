---
title: Berkeley Police Data Analysis
subtitle: STAT 159 Final Project — Team 3
short_title: Main Narrative
---

# Project Overview

This project examines geographic patterns in Berkeley Police Department (BPD) records from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/). Our goal is to compare different indicators of police activity and public safety rather than examine each dataset separately. Each research question has its own Jupyter notebook containing the data preparation, visualizations, analysis, and interpretation.

[![Launch on Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/__GITHUB_REPOSITORY__/HEAD?urlpath=lab/tree/notebooks/collisions_vs_traffic_stops.ipynb)

## Research Questions

1. **Traffic safety:** Do areas with more reported traffic collisions also experience more traffic-related police stops?
2. **Police activity and use of force:** Does the relationship between police activity volume and use-of-force counts differ across geographic areas?
3. **Additional team research questions:** Add here

## Data and Methodology

Our two analyses use four publicly available BPD datasets: **Collision Data (Traffic Safety)**, **Stop Data**, **Calls for Service**, and **Use of Force**. We focus on **2024–2025** to use a common two-year period. The analyses are descriptive: they compare aggregated incident counts across geographic locations and calculate correlations, but they cannot establish cause-and-effect relationships.

For the traffic analysis, we select Berkeley vehicular stops with a recorded traffic-violation category, remove duplicate stop identifiers, and convert the collision coordinates to latitude and longitude. We group both datasets into approximate geographic areas using latitude and longitude rounded to two decimal places. For the use-of-force analysis, we count **distinct incident numbers** (not individual data rows), standardize numbered street-block addresses, and compare the counts with logged calls for service. The second correlation analysis considers blocks with at least **100 logged calls** over the study period.

## Findings

### 1. Traffic Collisions and Traffic Stops

The geographic comparison shows a **strong positive association** between reported collisions and traffic-related police stops. The correlation coefficient across the approximate geographic areas is **0.912**. The scatterplot has an upward-sloping line of best fit, meaning that areas with higher collision counts generally have higher numbers of recorded stops. A few locations have much greater activity than others, potentially influencing this relationship.

![Collision and traffic-stop concentrations shown with a combined hexagonal density plot.](outputs/figures/berkeley_traffic_geographic_distribution.png)

*Geographic density comparison: yellow represents traffic collisions, cyan-blue represents traffic stops, and greenish areas indicate overlap. Color intensities use separate scales and are not directly comparable counts.*

![Scatterplot of collisions versus traffic stops, with a red line of best fit.](outputs/figures/collisions_vs_traffic_stops.png)

The area definitions are approximate, and differences in traffic volume or enforcement practices could contribute to both counts. This association does **not** show that traffic stops cause collisions, or that collisions cause additional police enforcement.

[Read the full traffic safety analysis](notebooks/collisions_vs_traffic_stops.ipynb).

### 2. Calls for Service and Use of Force

The police activity analysis also finds a positive geographic association. Across street blocks with at least 100 logged calls for service, the correlation between call counts and distinct reported use-of-force incident counts is **0.679**. When the single highest-call block is excluded as a sensitivity check, it increases to **0.715**. The relationship therefore persists without that one high-activity location.

![Yearly logged calls and distinct reported use-of-force incidents.](outputs/figures/calls_and_force_by_year.png)

![Scatterplot of logged calls versus distinct force incidents by street block.](outputs/figures/calls_vs_use_of_force.png)

Although higher-call blocks generally report more force incidents, the force-to-call ratios vary geographically. Among the selected blocks, the **1100 block of Francisco Street** has approximately **26 reported force incidents per 1,000 calls**, and the **2500 block of Channing Way** has approximately **23 per 1,000 calls**. These ratios compare two sets of aggregate records; they do **not** mean that those proportions of calls directly led to force.

![Reported use-of-force incidents per 1,000 calls for selected street blocks.](outputs/figures/force_to_call_ratios_by_block.png)

Calls for service are only an approximate indicator of overall police activity. Several force incidents cannot be assigned to a matching numbered street block because of missing or incompatible address formats. As with the traffic analysis, geographic correlation is not evidence that increased activity causes use of force.

[Read the full police activity and use-of-force analysis](notebooks/police_activity_vs_use_of_force.ipynb).

### 3. Additional Team Analyses

Add here

## Overall Discussion and Limitations

Both analyses find geographic associations between reported public safety events and police activity, but the strength and interpretation differ. The traffic comparison shows a relatively strong positive relationship, whereas the calls-for-service comparison shows a moderate-to-strong positive relationship and varying reported force-to-call ratios. The datasets also cover different kinds of events and use different geographic units, so the two correlation coefficients should not be interpreted as directly comparable measures of police effectiveness or risk.

These findings have important limitations. Reported events may not represent every event that occurred. High-activity locations can have a large influence on correlations; geographic grouping choices affect the calculated counts; and the force analysis excludes some incidents that cannot be matched to numbered street blocks. We cannot determine causal relationships or link an individual call to a specific use-of-force incident from these aggregated results. A fuller interpretation would require information such as traffic exposure, types of police calls, and neighborhood context.

**Add stuff here**

## Reproducibility and Team Contributions

The detailed analyses, code, and saved outputs are available in the [traffic safety notebook](notebooks/collisions_vs_traffic_stops.ipynb) and [police activity notebook](notebooks/police_activity_vs_use_of_force.ipynb). See the [README](README.md) for instructions on using the Conda environment, executing notebooks, running unit tests, and reproducing the results. The [team contributions and reflections notebook](notebooks/team_contributions_reflections.ipynb) documents each member's role and experience.

**Data source:** [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/).
