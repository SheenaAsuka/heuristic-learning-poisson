# Heuristic Learning in Electromagnetics

[Explore the website](https://sheenaasuka.github.io/heuristic-learning-poisson/) · [中文说明](README.zh-CN.md) · [中文网站](https://sheenaasuka.github.io/heuristic-learning-poisson/?lang=zh)

Can a small program predict a field directly from geometry and material properties? These two studies use **Heuristic Learning** to search for explicit numerical expressions, fit their coefficients offline and test the resulting programs on held-out simulations.

| | [01 · 2D Poisson equation](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html) | [02 · Patch antenna radiation](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/) |
|---|---|---|
| | [![Dielectric and potential](docs/electro.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html) | [![Patch and power pattern](docs/radiation.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/) |
| Input | 64 × 64 dielectric map and point source | 64 × 64 symmetric metal mask at 5 GHz |
| Output | Potential and electric field | Complex Eθ, Eφ and normalized total power |
| Parameters | 7 in Stage 1, 49 in Stage 2 | 1,000 real scalars in H9 |
| Test | 10,000 cases | 64 patches from 16 shape families |
| Result | Mean relative field error of 0.00139% and 1.73728% | Mean normalized power RMSE of 0.11215 |
| Explore | [Video](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html) · [Study and reproduction](POISSON.md) | [Interactive plots](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/) · [Parameters](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#params) · [Reproduction package](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/H9-5GHz.zip) |

The two error metrics measure different physical quantities. Both programs avoid iterative refinement. Stage 1 uses banded factorization. Stage 2 and H9 require no matrix factorization at inference. H9 covers feed-symmetric patches on a fixed substrate and has not been validated against measurements.

## Run the examples

With Python and NumPy installed, run these commands from the repository root.

```bash
python examples/demo.py
python docs/patch/model/verify_h9.py
```

Inspect the [7-parameter solver](src/p403.py), [49-parameter solver](src/explicit49.py) and [editable H9 program](docs/patch/model/h9_source.py). The Poisson study includes the [research references](POISSON.md#references), including Jiayi Weng’s work on Heuristic Learning.

## Acknowledgments

We thank Tao Shan and co-authors for their work on fast Poisson solvers.
