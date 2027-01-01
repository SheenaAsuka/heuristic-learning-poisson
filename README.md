# Heuristic Learning in Electromagnetics

[Research website](https://sheenaasuka.github.io/heuristic-learning-poisson/) · [中文说明](README.zh-CN.md) · [中文网站](https://sheenaasuka.github.io/heuristic-learning-poisson/?lang=zh)

How much of an electromagnetic solver can fit in a short program? These two studies apply **Heuristic Learning** to the choice of equations, operators and coefficients. The result in each case is inspectable Python that maps an input geometry to fields.

| | [01 · 2D Poisson equation](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html) | [02 · Patch antenna radiation](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/) |
|---|---|---|
| | [![Dielectric map and potential](docs/electro.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html) | [![U-shaped patch and its Stage 2 pattern](docs/patch/engine/cover.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#lab) |
| Problem | Dielectric map + point source → potential and electric field | Metal mask → complex Eθ, Eφ and normalized total power at 5 GHz |
| Evaluation | 10,000 cases · mean relative field error | 128 patches in 16 families · mean normalized power RMSE |
| **Stage 1** | [Banded factorization](src/p403.py) · 7 parameters · **0.00139%** | [Two current branches](src/antenna/stage1.py) · 1,000 scalars · **0.11592** |
| **Stage 2** | [One fixed Green operator](src/explicit49.py) · 49 parameters · **1.73728%** | [Learned boundary operator](src/antenna/stage2.py) · 346 scalars + 144 IDs · **0.02490** |
| Watch | [Poisson film · 1:56](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html) | [Antenna film · 1:56](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#video) |
| Study | [Theory and experiments](POISSON.md) · [Parameters](src/parameters.json) · [Reproduce](examples/demo.py) | [Theory and experiments](ANTENNA.md) · [Interactive lab](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#lab) · [Compact code](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#source) · [Parameters](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#params) |

Compare stages **within each column**. The two errors use different quantities and units. For Poisson, Stage 2 trades accuracy for a factorization-free calculation. For antennas, Stage 2 allows two direct solves and uses zero residual iterations by default.

## What did the search find?

- **Electrostatics.** A small set of local rules can correct a banded solve or shape the source and field around one application of a fixed Green operator. [Inspect the two programs and their ablations.](POISSON.md)
- **Antenna radiation.** Stage 1 turns detours and gap crossings into two symmetry-projected current estimates. Stage 2 solves propagation under the metal, learns how the contour loads the interior and combines 144 selected moment-to-field connections. On the same 128 masks, 127 reach power RMSE below 0.1 in Stage 2. [See both derivations](ANTENNA.md) or [inspect a difficult E-shaped patch](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?board=148&view=0#lab).

The antenna comparison uses a fixed stack, centered feed, symmetric masks and a discrete FDTD reference with one cell through the substrate. The results describe agreement with that simulator. In a separate [16-patch timing run](results/antenna/serial16.json), the medians were 8.562 s for FDTD, 11.50 ms for H9 and 2.885 ms for optimized H10. [Protocol and limitations](ANTENNA.md#timing)

## Reproduce

```bash
python -m pip install -r requirements.txt
python -B examples/demo.py
python -B examples/antenna_demo.py
```

[Poisson artifacts](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0) · [Antenna film, code, evaluation and search archives](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v2.0.0)

Following Jiayi Weng’s [Heuristic Learning demonstration](https://x.com/Trinkle23897/status/2137789994047852852) and [method](https://trinkle23897.github.io/beating-neural-nets/), the search revises executable programs. Numerical feedback guides the choice of expressions and offline fitting. The released predictors run without a language model.

## Acknowledgments

We thank Tao Shan and co-authors for their work on fast Poisson solvers.
