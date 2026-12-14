# Wakes in the Wild - Challenge

Code and notes from WeDoWind's contribution to **Wakes in the Wild**, a wake steering challenge on the open
Hill of Towie wind farm [dataset][3]. The challenge runs on
[Kaggle][2] until June 2027.

This repository is an archive: it keeps our notebooks, including the steps that led to them. The maintained
challenge code and examples are in the [RES Hill of Towie repository][1].

## The challenge in short

At Hill of Towie, some turbines can deliberately yaw out of the wind to steer their wake away from a turbine
downstream. Participants predict, per minute and for given scoring periods:

- the **power of the downstream turbine** for four turbine pairs (T03 → T07, T11 → T14, T07 → T08, T07 → T04);
- for T03 → T07, the **line-of-sight wind speeds** of the ZXTM nacelle lidar on T07 (126 m range, hub height,
  Left and Right beam).

Only the upstream turbine's data is given for the scoring periods. Whether wake steering is active in them is not
stated. The public dataset (January to April 2026) serves as training data.

**Scoring**:

(Lower is better) per scored minute, the power error is:
```math
\frac{\text{predicted}-\text{measured downstream power}}{\text{measured upstream power}}
```

Its RMSE is divided by 0.4. The lidar term compares
the predicted and measured Left−Right asymmetry on 10-minute blocks, divided by 20 percentage points. The score is
0.25 × the sum of the three power terms and the lidar term. The normalisers are about the error of a model that
ignores steering, so a score of about 1 is no better than that. Full details are on the
[Kaggle evaluation page](https://www.kaggle.com/competitions/wakes-in-the-wild/overview/evaluation).

## Contents

| Folder | What it holds |
|---|---|
| [`examples/`](examples) | PyWake worked examples as submitted to the RES repository ([PR #121](https://github.com/resgroup/hill-of-towie-open-source-analysis/pull/121), November 2026): T03 → T07 with the ZXTM lidar, and T03 → T04 (power only). |
| [`development/`](development) | The earlier notebooks that led to the examples: wake steering time series, lidar geometry, calibration on lidar and on power. Partly in German. They use an earlier scoring draft (rotor-equivalent wind speed) that the challenge no longer uses. |

The notebooks were written before the challenge helpers moved into the `hot-open` package (version 0.5) and before
the final scoring rules, so their numbers differ from the challenge's.

To run them: `pip install hot-open py-wake ipykernel` (Python 3.10–3.13). The data is downloaded from Zenodo on
first use.


### Links
- [Hill of Towie Repo][1]: Challenge code, instructions and examples (RES)
- [Kaggle][2]: Challenge implementation, leaderboards
- [Zenodo][3]: Hill of Towie open dataset
- [`hot-open`][4]: Python library for data loaders and other libraries used for FLORIS/PyWake (can be installed via `pip`or `uv`)
- [`PyWake`][5]: Python library used for wake simulations, alternative to FLORIS

[1]: https://github.com/resgroup/hill-of-towie-open-source-analysis/tree/main "Hill of Towie RES Github"
[2]: https://www.kaggle.com/competitions/wakes-in-the-wild "Kaggle"
[3]: https://zenodo.org/records/22662930 "Zenodo Dataset"
[4]: https://pypi.org/project/hot-open/ "hot-open python library"
[5]: https://pypi.org/project/py-wake/


### Contributors
- Ryan Feusi (OST Eastern Switzerland University of Applied Sciences), September to December 2026.
