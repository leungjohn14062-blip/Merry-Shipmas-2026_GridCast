---
title: GridCast Xmas
emoji: 🎄
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12"
app_file: app.py
pinned: false
---

# GridCast Xmas

A campus energy manager is planning for a holiday closure. Should they lower tomorrow's electricity forecast for both buildings, or does one forecast already reflect the quieter day?

Replay the day after Thanksgiving with Chronos-3 Mini. At 50%, the adjustment brought Fox closer to its meter readings but pushed Bull further away. This historical comparison illustrates why a manager should review each building separately before changing the plan. Built for Merry Shipmas 2026 (Open build).

![Two campus buildings respond differently to a 50% reduction](preview.png)

## Browser replay

**[Open GridCast Xmas](https://johnleung2811-gridcast-xmas.static.hf.space/)** · [Hugging Face Space](https://huggingface.co/spaces/JohnLeung2811/GridCast-Xmas)

Download [index.html](index.html) and open it locally for all three case studies, the scenario slider and CSV downloads. This standalone edition uses precomputed results. Run `python build_static.py` to rebuild it from `replay.html` and the cached forecasts. For live inference and custom uploads, use the Python app below.

## Try it

1. In **Campus closures**, move from 0% to 50%. Compare the green forecast, orange adjustment and black meter readings on the day after Thanksgiving.
2. In **July holiday**, compare a normal Tuesday with the previous week's July 4 holiday. In **Winter grid**, explore a 48-hour cold spell in PJM East.
3. For a live forecast, use a **Recalculate** button or upload an [hourly CSV](DATA_FORMAT.md) under **Your CSV**. The [sample](data/example.csv) includes held-out readings. Download hourly P10, P50 and P90 values.

## What changed on campus?

| November 24, 2017 | Measured hours | Original MAE | With 50% scenario |
|---|---:|---:|---:|
| Fox | 24 | 224.8 kWh | 79.8 kWh |
| Bull | 17 | 38.9 kWh | 59.3 kWh |

In the original experiment we compared 0%, 20%, 35% and 50% after seeing the outcome. The 50% scenario worked best for Fox among those four (79.7 kWh in that run). The table shows this CPU replay. Bull already had a low forecast. The same adjustment increased its error. Seven missing Bull readings are excluded.

The slider selects independent Chronos-3 Mini forecasts at 5 percentage point intervals. A structured statement describes a temporary drop for 24 hours. The model decides how to respond. The observed load is reserved for scoring. The band describes the unadjusted forecast.

## Earlier experiments

In 365 PJM day-ahead forecasts in 2025–26 with archived weather forecasts, Mini averaged 2.40% MAPE versus 3.50% for PJM's published forecast. PJM had smaller daily peak errors. These figures cover a separate study from the 2017 cold-spell demo.

Across 40 BDG2 buildings in 2017, median WAPE was 5.6% for Mini and 10.3% for a weekly baseline. Mini improved on the baseline in all 40. The building study used observed weather. A warm Mini forecast with 1,344 history points took about 0.45 seconds on two CPU cores in earlier testing. Startup, network transfers and scenario encoding add time. These historical study summaries are not reproduced by the small demo extracts.

## Run locally

Use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python app.py
```

Cached charts work without downloading weights. Live runs download the public model and, for nonzero campus scenarios, its Qwen embedding component. No credentials are required. Set GRIDCAST_MODEL to a local model directory if needed. Run `python -m unittest -v` to check the cache, CSV validation and isolation of future readings. Run `python engine.py` to rebuild the cache.

## Scope and attribution

- [Chronos-3 Mini](https://huggingface.co/amazon/chronos-3-mini) (Apache-2.0), with [Qwen3 Embedding](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) for scenario encoding. Interface informed by the [forecasting example](https://huggingface.co/spaces/hugging-apps/chronos-3-mini-forecasting).
- [Building Data Genome Project 2](https://github.com/buds-lab/building-data-genome-project-2), Miller et al. (2020), [DOI](https://doi.org/10.1038/s41597-020-00712-x). Fox, Bull, Peacock, the example and corresponding adapted data are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We extracted hourly windows, interpolated weather gaps and added US holiday flags. Missing meter values remain blank.
- [PJM East historical demand](https://github.com/panambY/Hourly_Energy_Consumption) with [Open-Meteo](https://open-meteo.com/) historical temperature ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Local timestamps were regularised for daylight saving. Earlier grid experiments used [EIA](https://www.eia.gov/electricity/gridmonitor/).
- Demo windows use observed temperature as a perfect-weather assumption. Real forecasts depend on the quality of information available at prediction time. Cross-learning is off. This educational prototype should not be used for dispatch decisions.
- **Build disclosure.** Experiments and design drafts predate the sprint. Claude helped with experiments and design. Duet prepared a separate showcase and artwork using Nano Banana 3. During the sprint, the builder used ChatGPT Codex (Alice) to integrate the demos, implement the Gradio interface and CSV workflow, rerun the model and test the app. The screenshot is from the running application.
