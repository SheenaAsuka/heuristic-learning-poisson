# Heuristic Learning for the 2D Poisson Equation

[中文说明](README.zh-CN.md) · [Full video · 1 min 56 s](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0) · [Stage 1](src/p403.py) · [Stage 2](src/explicit49.py) · [Measurements](results/results.csv)

**What should a small program learn when the governing equation is already known?** This study uses Heuristic Learning to build two programs that predict electrostatic potential and electric field from a dielectric map and a point source. Both operate on the same fixed grid and perform zero iterative refinement steps.

[![Animated excerpts showing the boundary model, the fixed Green operator and a paired field comparison](media/overview.gif)](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0)

On **10,000 held-out cases**, the 403-byte program achieved **0.00139%** mean relative field error. Removing per-input matrix factorization changed what the program had to learn. With 49 fitted coefficients, the second program reduced median latency by **20.4%** and incurred **1.737%** mean field error.

| Frozen implementation | Fitted scalars | Mean potential error | Mean field error | Field error P95 | Median time per case |
|---|---:|---:|---:|---:|---:|
| Stage 1 · [P403](src/p403.py) | 7 | 0.00255% | 0.00139% | 0.00171% | 0.9114 ms |
| Stage 2 · [Explicit49](src/explicit49.py) | 49 | 0.53184% | 1.73728% | 4.43292% | 0.7253 ms |
| [Full finite-difference reference](src/environment.py) | 0 | — | — | — | 1.2657 ms |

These measurements compare specific Python implementations on one CPU. The accuracy target is the full discrete solution on the same grid. No comparison with the runtime or accuracy of a trained ConvNet is implied.

## Run the example

Use a fresh Python environment. The recorded environment used Python 3.14.1, NumPy 2.3.5 and SciPy 1.16.3.

```bash
git clone https://github.com/SheenaAsuka/heuristic-learning-poisson.git
cd heuristic-learning-poisson
python -m pip install -r requirements.txt
python -B examples/demo.py
```

The [example](examples/demo.py) loads the mixed-ellipse case **0257** shown in the video. Expected relative field errors are `0.00132367%` and `1.36606177%`. For a new input, run the following from the repository root.

```python
import sys
sys.path.insert(0, "src")
import numpy as np
import p403, explicit49

eps = np.full((64, 64), 10.0)
eps[24:40, 24:40] = 80.0
b = np.zeros_like(eps)
b[14, 31] = 100.0

for predict in (p403.f, explicit49.solve):
    phi, Ex, Ey = predict(eps, b)
    print(phi.shape, np.hypot(Ex, Ey).max())
```

## What Heuristic Learning changes

Following Weng [1], the object being revised is **executable code**. In this project, GPT-6.3 Astra helped propose candidate formulas and programs. Numerical feedback guided changes to the representation, term selection and parameter budget. Least-squares routines and discrete searches calibrated the resulting candidates offline. Both deployed programs run without a language model, neural network or stored field solutions.

The project uses **HL-2** as shorthand for this workflow. The two stages below are independent solvers. Stage 2 never receives Stage 1 predictions. The repository reproduces numerical fitting, model selection and evaluation from the candidate families. Regenerating the original language-model exploration is outside that scope.

### Stage 1 · Learn the response of the exterior

The center contains all material variation. Retain a 36 × 36 window and replace 13 uniform interior layers on each side with three equivalent layers. This reduces the system from 3,844 to 1,764 unknowns. Four normal resistances and three tangential weights are shared across the four sides.

[Search](src/search.py) compares exterior approximations and layer counts using 50 training cases and 150 validation cases. Three layers were the smallest choice meeting both validation targets before quantization. A [printable-byte search](src/quantize.py) then encodes the weights as `Xfuxslr`. The decoder preserves a total normal resistance of 14 in grid units.

```python
a = 1 + np.arange(1, 8)**3 * [*b'Xfuxslr'] / 5672.4
```

For each input the program assembles a dielectric-dependent banded system and calls `solveh_banded` once for Cholesky factorization and back substitution. The **403 bytes** count the complete [source file](src/p403.py), including its parameter string. Library code and working memory are excluded.

[Layer search](results/search_log.json) · [Quantization trials](results/quantized.json) · [Decoded coefficients](results/parameters7.csv)

### Stage 2 · Learn an effective source

Removing the factorization leaves the same background Green operator for every sample. The learned program moves the effect of the variable dielectric into an effective source and a local correction.

1. **38 coefficients** combine permittivity contrast, source displacement and multiscale geometric moments. Each face adds equal and opposite increments to the neighboring source entries.
2. **One fixed Green application** maps a single 36 × 36 source to potential. The matrix $V$ contains rows 14 through 49 of the normalized 62-mode sine basis, using one-based indexing. All frequencies of the grounded domain are retained.
3. **11 coefficients** form two local corrections. The program selects four coefficients for fewer than 630 unequal neighboring pairs in the window and seven otherwise. Each term reads the same intermediate potential. A centered negative gradient gives the electric field.

```python
def green(r):
    return V @ ((V.T @ r @ V) * H) @ V.T
```

Here $H_{mn}=1/(d_m+d_n)$ with $d_m=4\sin^2(\pi m/126)$. The analytic basis and weights are precomputed. Inference uses ordinary matrix products and pointwise operations without numerical matrix factorization. The count of 49 includes both branches and excludes fixed filter scales, the grid and the branching rule.

The [joint fit](src/blend_fit.py) prunes features and alternates between source and correction fits for three rounds. It compares allocations of 33 + 6 + 10 and 38 + 4 + 7 on 650 training and 500 validation cases. The validation score is mean field error plus 0.25 times mean potential error. Earlier feature exploration used up to 1,200 samples from the training stream. Offline fitting and reference generation use linear solvers.

[Selected terms and coefficients](results/parameters49.csv) · [Candidate scores](src/blend_results.json) · [Inference checks](tests/check_forward.py)

## Physical setup and evaluation

$$
-\nabla\cdot(\varepsilon_r\nabla\phi)=b,\qquad
b=\rho/\varepsilon_0,\qquad
\phi|_{\partial\Omega}=0,\qquad
\mathbf E=-\nabla\phi .
$$

The [generator and reference solver](src/environment.py) implement a paper-inspired variant of the two-dimensional problem in Shan et al. [2]. All examples are generated locally. The authors' data, trained networks and implementation are not used.

- The grounded 64 × 64 grid has spacing 0.1 m. Relative permittivity is 10 outside `[16:48,16:48]`. The finite-difference stencil uses arithmetic face averages.
- A single positive source of strength 100 in $b$ occupies row 14 and column $16+3j$ for $j=0,\ldots,10$, with zero-based indices.
- Outputs are three 32 × 32 arrays in V and V/m. Positive $x$ follows columns and positive $y$ follows rows. Inputs are float64. The compact programs assume these conditions without checking them.
- Each of five families contributes 2,000 cases. The families are a centered ellipse, four ellipses of one material, four independently assigned ellipses, a displaced ellipse and random 2 × 2 blocks. Ellipse permittivities come from 1.25, 2.5, 5, 20, 40 and 80. Block values are uniform on [2.5, 80].

For each case we average absolute pointwise relative potential errors over 1,024 nodes. The field error is $100\|\widehat{\mathbf E}-\mathbf E\|_2/\|\mathbf E\|_2$ in percent, with both components stacked. We average these per-case scores. P95 is the 95th percentile across cases.

A fixed single CPU thread on an Intel Core i7-13700K ran the warmed implementations in random order per input. Times include input-dependent setup, potential prediction and field computation. Imports and grid-only precomputation are excluded. Hardware, libraries and code layout affect latency.

### Ablation and limits

| Stage 2 computation | Mean field error |
|---|---:|
| Background Green operator on the original source | 37.83188% |
| Predicted effective source, local correction disabled | 2.80123% |
| Full prediction | 1.73728% |

The largest limitation is sensitivity to fine material interfaces. Stage 2 averaged **3.94%** on the random blocks. On 200 additional cases with independent pixel values of 1.25 or 80, it reached **24.10%**, compared with **0.00138%** for Stage 1. A separate 200-case test shifted the point source one column right and gave **1.68%** for Stage 2. Neither stress set enters the main table. Other boundaries, grids, multiple sources and continuous-domain accuracy remain untested.

## Reproduce the study

```bash
python -B tests/verify_results.py
python -B src/bench.py --seed 2162928929100473372 --out runs/replay
python -B tests/verify_results.py runs/replay
python -B tests/check_forward.py runs/forward.json
```

The first check recomputes all 88 aggregate rows from the [paired measurements](results/paired.csv.gz). The replay uses the [frozen protocol](results/freeze.json) and [exclusion fingerprints](00_inputs/earlier_hashes.bin) to regenerate the same 10,400 distinct inputs. The comparison checks ordered input hashes and both error metrics, allowing floating-point roundoff. Timings vary. The frozen manifest also records exploratory files from the original study. This distribution retains the benchmark implementations and the training code required for both stages.

To repeat the offline searches, run the following after the replay. Choose fresh output paths for each run. The quantizer reads the frozen continuous fit in [parameters.json](src/parameters.json). The new fit is written separately for comparison.

```bash
python -B src/search.py runs/exterior
python -B src/quantize.py runs/quantized.json
python -B src/blend_fit.py runs/blend.json
```

For research use, cite the [versioned software release](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0) and identify the solver, test split and commit used. The results are an independent computational study.

## References

1. J. Weng, “[Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/),” Dec. 24, 2026. Blog post. See also the [compact program demonstration](https://x.com/Trinkle23897/status/2137789994047852852).
2. T. Shan, W. Tang, X. Dang, M. Li, F. Yang, S. Xu, and J. Wu, “[Study on a Fast Solver for Poisson’s Equation Based on Deep Learning Technique](https://doi.org/10.1109/TAP.2020.2985172),” *IEEE Transactions on Antennas and Propagation*, vol. 68, no. 9, pp. 6725–6733, Sept. 2020. DOI [10.1109/TAP.2020.2985172](https://ieeexplore.ieee.org/document/9062556).

## Acknowledgments

We thank Jiayi Weng for describing Heuristic Learning and demonstrating how compact programs can encode learned behavior. We especially thank **Tao Shan and his co-authors** for their work on fast Poisson solvers. Their study of potential prediction under varying dielectric distributions and excitations motivated the electrostatic problem examined here.
