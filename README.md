# Accurately diagnosing mixed layer tracer budgets in ACCESS-OM2/MOM5

This repository contains methodology and analysis routines for accurately diagnosing mixed layer tracer budgets in the ACCESS-OM2 global numerical ocean model. The methods make use of new online diagnostics added to the MOM5 source code, as described in the following paper,

Holmes and Malan, Accurately diagnosing mixed layer tracer budgets and marine heatwave drivers in ocean models. Currently in review at JAMES.

- The latest version of the paper (updated in response to reviewer comments) is included in this repository: [`Docs/Holmes_and_Malan_2026_MHW_Budgets_JAMES_in_review_November2026.pdf`](Docs/Holmes_and_Malan_2026_MHW_Budgets_JAMES_in_review_November2026.pdf).
- An earlier version (the original submission) is available as a preprint: https://doi.org/10.22541/essoar.15005159/v1

The new online mixed layer budget diagnostics in ACCESS-OM2/MOM5 were developed in the [rmholmes/MOM5](https://github.com/rmholmes/MOM5) repository, specifically the [`ml_budget_hat_average`](https://github.com/rmholmes/MOM5/tree/ml_budget_hat_average) branch. They have since been included in the main ACCESS-NRI managed MOM5 code repository, see [ACCESS-NRI/MOM5#79](https://github.com/ACCESS-NRI/MOM5/pull/79).

## Repository contents

```
*.ipynb             analysis notebooks
Docs/               latest version of the paper (PDF) and an overview of the theory and diagnostics
processing/         PBS (NCI) scripts for pre-computing budget terms - see processing/README.md
  online/           budgets from the online MOM5 diagnostics (temperature, salinity, hat-averaged)
  offline/          budgets from offline 3D heat budget output (daily, monthly, fixed depth, surface fluxes)
England_NA_MHW/     notebooks and figures for the 2023 North Atlantic / England MHW analysis
archive/            old or one-off notebooks kept for reference
```

### Theory
[`Docs/Theory_and_Diagnostics.md`](Docs/Theory_and_Diagnostics.md) gives a short overview of the theory and diagnostics. See the paper (above) for more details.

### Jupyter notebooks
- `Mixed_Layer_Temperature_Budget.ipynb` - contains code to load in pre-computed budget diagnostics and analyse an event/time period of interest (start here if you are new).
- `MHW_example_analysis.ipynb` - a more detailed and complete notebook for the analysis of MHW events (including actual MHW threshold exceedance plots) used to generate the analysis of the 2017/2018 Tasman Sea and 2011 WA events in the paper.
- `Offline_Online_Budget_Comparison.ipynb` - contains code to compare online with offline methods.
- `Hourly_analysis.ipynb` - contains code to analyse a short simulation performed with hourly budget output to examine subdaily variability.
- `Mixed_Layer_Salinity_Budget.ipynb` - as for `Mixed_Layer_Temperature_Budget.ipynb` but for salinity (minimal work done on this so far, beyond checking that it works).

Note that the notebooks call `os.chdir('access-om2-analysis/access-om2-sst-budget/Figures...')` to set the output folder for figures; adjust this to wherever you keep the repository.

Archived notebooks (`archive/`):
- `Testing_and_Checks.ipynb` - contains code to perform a range of checks used during development of the methods (e.g. budget closure checks, diagnostic checks etc.).
- `Process_Online_Budget.ipynb` - contains code to pre-compute grouped budget terms from raw mixed-layer-binned MOM5 diagnostics. Only for testing; use `processing/online/spawn_process_online_budget.py` for production runs. Also contains a few other bits of processing code (e.g. code to compute climatologies of standard variables).
- `Mixed_Layer_Temperature_Budget_offline.ipynb` - old code used to compute offline budgets before the online diagnostics were available.
- `Plot_all_terms_budget_Nov2019_review_response.ipynb` - spatial plots of all individual online budget terms for November 2019 (review response).
- `JAMES_Cutdown_Data_Publishing.ipynb` - prepares data for publication at JAMES submission stage.
- `Testing_implementation_in_ACCESS-NRI_codebase.ipynb` - compares the online budget diagnostics across configurations to test their implementation in the ACCESS-NRI codebase.

`England_NA_MHW/` contains data preparation/publishing notebooks (`Data_Publishing.ipynb`, `Data_For_Zhi.ipynb`) and figures for the 2023 North Atlantic marine heatwave.

### Processing scripts
The PBS/NCI scripts that pre-compute grouped budget terms (online and offline, temperature and salinity) live in [`processing/`](processing/README.md), which describes each spawn script and its `.sub` template and how to run them.

## Suggestions for new users

Start by looking through `Docs/Theory_and_Diagnostics.md` to get a feel for how things work. Then have a look at the `Mixed_Layer_Temperature_Budget.ipynb` and modify it for your event (spatial region and time period) of interest. Also see `MHW_example_analysis.ipynb` for a more in-depth analysis of several MHW events.
