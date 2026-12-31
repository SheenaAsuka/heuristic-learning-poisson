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

## H9 theory | Two surface-current branches

**What did the search find?** Two points equally far from the feed can have different electrical paths if a slot separates them. H9 models this with two parallel approximations of the same top-metal current. Each branch produces **both** complex components $J_x,J_y$. The branches use different propagation and resonance parameters. They do not represent two conductors or two polarizations.

### 1. From metal geometry to electrical distance

Let $M$ be the binary mask. For paths from the feed with up to four alternating horizontal and vertical segments, the cost is length plus 256 per unit length outside metal, in pixel units. Prefix sums and running minima evaluate both starting orientations. Split the excess over Manhattan distance by quotient and remainder, exactly as in [the path code](docs/patch/model/h9_source.py#L12-L36).

$$
A=C_{\min}-|x|-|y|,\quad G=\lfloor A/256\rfloor,\quad D=A-256G,
$$

$$
w_b=M\exp(-\beta_b G-\eta_b D).
$$

| [Parameter](docs/patch/model/parameter_index.csv) | Branch 0 | Branch 1 |
|---|---:|---:|
| Gap penalty $\beta$ / detour penalty $\eta$ | 3 / 0.002 | 2 / 0.010 |
| Smoothing width / barrier coefficient | 3.5 / 4.1 | 4.0 / 5.0 |
| Width exponent / edge weight / slot weight | 0.45 / 0.25 / 0.16 | 0.65 / 0.30 / 0.158 |
| Symmetry exponent $p_b$ | 0.55 | 0.95 |

For one additional gap unit the weight falls to 0.050 or 0.135 of its previous value. For 20 extra detour pixels the factors are 0.961 and 0.819. Thus branch 0 favors continuous metal paths more strongly, while branch 1 penalizes long detours more. These factors describe $w_b$ alone. No conduction link crosses a gap.

### 2. Symmetry and complex surface currents

Each branch generates ten trial potentials in each of five orientations. Local strip width stretches the coordinates. Barrier-weighted smoothing and mean removal give $\psi_{bn}$. Average over the grid symmetries $S$ preserving both mask and feed. For a link from pixel $i$ to its neighbor $j$ in the positive $x$ or $y$ direction, use the forward difference.

$$
u_{bn}(r)=\frac{1}{|S|}\sum_{g\in S}\psi_{bn}(g^{-1}r),\qquad
j_{bn,ij}=\min(w_{b,i},w_{b,j})[u_{bn}(j)-u_{bn}(i)].
$$

Reflection reverses the normal component and preserves the tangential component. A half-turn reverses both in-plane components without conjugating the phasors. Let $\rho$ be the ratio of edge-weighted modal energy after and before projection. The feed coupling is $h=\langle u\rangle_{2\times2}\rho^{p_b}$ at the central four pixels, set to zero for $\rho\le10^{-8}$.

$$
\ell_{bn}=\frac{y_{bn}}{t_{bn}-1+\mathrm{i}z_{bn}},\qquad
Q_b=\left(1+25\,\lambda_b\sum_n\ell_{bn}\frac{h_{bn}^2}{E_{bn}}\right)^{-1}
$$

$$
\boxed{J^{(b)}_{ij}=Q_b\sum_{n=1}^{50}\ell_{bn}\frac{h_{bn}}{E_{bn}}j_{bn,ij}},\qquad b=0,1.
$$

$E$ includes projected energy, a one-pixel slot jump term and a numerical floor. The 36 resonance parameters per branch control detuning $t-1$, loss $z$, excitation $y$ and complex loading $\lambda$. The resonant denominator and common feed factor $Q_b$ determine phase. See [the exact mode and loading equations](docs/patch/model/h9_source.py#L39-L93).

### 3. From currents to the far field

Run from the repository root.

```python
import numpy as np
from docs.patch.model.h9_source import current, predict

with np.load("docs/patch/model/audit_labels.npz") as data:
    mask = data["m"][3]  # U-shaped patch 131
Jx0, Jy0 = current(mask, branch=0)
Jx1, Jy1 = current(mask, branch=1)
Et, Ep, P = predict(mask)
```

$J_x$ has shape $64\times63$ and $J_y$ has shape $63\times64$. These link currents are uncalibrated proxies. The [far-field calculation](docs/patch/model/h9_source.py#L116-L164) projects modes onto 17 spatial moments, combines branch and mode-group features with radial waves, and uses 348 complex coefficients to synthesize angular harmonics. It never needs to materialize both current maps or average them with a fixed mixing ratio.

After symmetry projection, directional power correction and common complex gain, normalize $|E_\theta|^2+|E_\phi|^2$ by its full-sphere maximum. For patch 131 the power RMSE is 0.03804 but the weighted phase error is 66.64°. A close power pattern alone cannot validate phase or local surface current in A/m.

## Run the examples

With Python and NumPy installed, run these commands from the repository root.

```bash
python examples/demo.py
python docs/patch/model/verify_h9.py
```

Inspect the [7-parameter solver](src/p403.py), [49-parameter solver](src/explicit49.py) and [editable H9 program](docs/patch/model/h9_source.py). The Poisson study includes the [research references](POISSON.md#references), including Jiayi Weng’s work on Heuristic Learning.

## Acknowledgments

We thank Tao Shan and co-authors for their work on fast Poisson solvers.
