# Processing scripts (PBS, NCI)

Scripts for pre-computing grouped mixed layer budget terms from raw ACCESS-OM2/MOM5 output, used by the analysis notebooks in the repository root.

## How the scripts work

Each `spawn_*.py` script loops over model outputs (years, or months for the daily offline budget), and for each one:

1. copies its template `process_*.sub` PBS script into a `tmp_qsub_scripts/` folder next to the spawn script (created automatically and git-ignored),
2. replaces the `XX...XX` placeholders (e.g. `XXOUTPUTXX`) with the output number, and
3. submits the job with `qsub` (unless `dry = True` at the top of the spawn script).

The spawn scripts can be run from any directory, e.g. `python3 processing/online/spawn_process_online_budget.py`. Edit the settings at the top of a spawn script (`outputs`, `months`, `sleep_time`, `dry`) before running. The PBS project, storage and module settings in the `.sub` files are specific to the original user and will need updating.

## `online/` - budgets from the online MOM5 diagnostics

| Spawn script | Template(s) | Purpose |
|---|---|---|
| `spawn_process_online_budget.py` | `process_online_budget_year.sub` | Grouped mixed layer **temperature** budget, one year per job. |
| | `process_online_budget_year_salinity.sub` | Same for **salinity**. |
| | `process_online_hatavg_budget_year.sub` | Same for hat-averaged temperature budgets. |

`spawn_process_online_budget.py` uses the temperature template by default; uncomment the relevant lines in the script to use the salinity or hat-averaged template.

## `offline/` - budgets from offline (3D heat budget) output

| Spawn script | Template | Purpose |
|---|---|---|
| `spawn_process_offline_daily_budget.py` | `process_offline_daily_budget_month.sub` | Daily offline temperature budget, one month per job. |
| `spawn_process_offline_monthly_budget.py` | `process_offline_monthly_budget_year.sub` | Monthly offline temperature budget, one year per job. |
| `spawn_process_offline_monthly_budget_fixed_depth.py` | `process_offline_monthly_budget_year_fixed_depth.sub` | As above but integrated over a fixed depth (`target_depth`). |
| `spawn_process_offline_daily_surfaceflux_sw_pen.py` | `process_offline_daily_surfaceflux_sw_pen_year.sub` | Daily offline surface flux / penetrative shortwave terms, one year per job. |
| `spawn_process_offline_daily_surfaceflux_sw_pen_monthly_mean.py` | `process_offline_daily_surfaceflux_sw_pen_monthly_mean.sub` | Monthly means of the daily surface flux / penetrative shortwave terms. |

## Other

- `hourly_subsetter.scr` - uses `ncks` to subset hourly output to a regional box (edit the hard-coded path and index bounds); used for `Hourly_analysis.ipynb`.
