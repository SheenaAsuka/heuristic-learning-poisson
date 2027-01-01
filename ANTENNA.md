# Heuristic Learning for 5 GHz patch antenna radiation

[Both studies](README.md) · [中文说明](ANTENNA.zh-CN.md) · [Interactive comparison](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#lab) · [Film · 01:56](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#video) · [Downloads](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v2.0.0)

**What changes when a direct solve is allowed?** H9 approximates propagation from paths, symmetry and resonance. H10 computes propagation on the metal footprint and learns the loading needed at its exposed edges. On the same 128 geometries the mean power RMSE falls from **0.11592 to 0.02490**. Both programs predict complex fields. Neither takes a reference field as input.

[![Paired power RMSE for all 128 patches](media/antenna.svg)](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/#results)

## Problem and conventions

- A 64 × 64 mm PEC patch mask, a 1.524 mm RO4003C substrate (relative permittivity 3.55, loss tangent 0.0027) and an equal finite PEC ground. The source is a centered 50 Ω vertical lumped Ez port. No vias, vertical PEC or ground cutouts.
- `mask[y,x]` is binary, 1 mm per pixel, with a solid central 4 × 4 pad. At least one exact grid symmetry must preserve the feed. Horizontal, vertical and diagonal mirror axes, quarter turns and half turns qualify. The [geometric filter](src/antenna/eligibility.py) also limits narrow detail, edges and islands. Run `eligible(mask)` before extrapolating to a new shape. The predictors themselves check only the mask, pad and symmetry.
- The origin is the ground center. Columns and rows increase along +x and +y. The polar angle θ runs from 0° to 180° in 10° steps from +z. The azimuth φ runs from +x toward +y in 15° steps through 345°. Each polarization has shape (19, 24) under the reference convention $r\exp(+\mathrm{i}kr)E/V_{\mathrm{open}}$.

$$
P(\theta,\phi)=\frac{|E_\theta|^2+|E_\phi|^2}{\max_{\theta,\phi}(|E_\theta|^2+|E_\phi|^2)}.
$$

## Stage 1 · H9 · Two surface-current branches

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

### 4. What the short program retains

The snippet below is the actual entry point from [x1.py](docs/patch/engine/x1.py), inspired by [Jiayi Weng’s short program](https://x.com/Trinkle23897/status/2137789994047852852). The complete file contains the Base85 payload and every helper. The entry point alone needs those definitions. [Expand or copy the complete file](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?stage=1#source).

```python
V=_p[:993]
power=lambda X,Y:(X,Y,(lambda p:p/maximum(p.max(),1e-30))(abs(X)**2+abs(Y)**2))
field=lambda m,s:synthesize(m,s,predict_r(m),F(m,s,0),F(m,s,1))
predict=lambda m:power(*field(*check(m)))
```

- `check` finds the actual symmetry group. Calling `F` twice returns the port response and moments of the full and selected mode groups. It skips materializing the two current arrays unless explicitly requested.
- `predict_r` bilinearly samples 44 radii along 64 rays. Let $m$ denote the interpolated mask and $\bar m$ the mean of its two angular neighbors at offsets ±2. The effective index in metal is $1.8+0.14(\bar m-1)$. Propagation integrates the mixed index $m[1.8+0.14(\bar m-1)]+1-m$. A radial attenuation of 0.014 per pixel, an accumulated gap penalty of 0.85 and a paired opposite-ray reflection term provide complementary phase features.
- `synthesize` combines these features. The [ordered sequence](results/antenna/stage1.csv) uses indices 0–19 for the branches, 20–91 for poles, 92–787 for complex field weights, 788–975 for power and angular shaping, 976–992 for gain and scale, and 993–999 for rays and the envelope. The 1,000-entry budget includes fixed choices and reserved slots. H9 uses no online factorization, linear solve or iteration.

## Stage 2 · H10 · Interior propagation and learned boundary loading

### 1. Reduce the footprint to its contour

The reference mesh has one cell through the substrate. This motivates a scalar voltage on a 65 × 65 vertex grid. A metal pixel contributes one half of an edge admittance per side and one quarter of a complex mass per corner. A node with four adjacent metal pixels belongs to the interior $I$. The remaining covered nodes form the contour $\Gamma$, including inward corners and slot edges. The code merges symmetry-equivalent vertices **before** assembly.

At an unfed interior vertex $a$ with four neighbors, the discrete equation and the frequency correction used in [schur](src/antenna/stage2.py#L48-L118) are

$$
(4-\mu)V_a-\sum_{q\sim a}V_q=0,\qquad
\hat k=\frac{2\sin(kd/2)}{d},\qquad
\mu=3.55\,\hat k^2\left(1-0.0027\,\mathrm{i}\frac{k}{\hat k}\cos(kd/2)\right).
$$

Here $k=2\pi\cdot5/299.792458$ in inverse millimeters and $d=0.965/\sqrt{2+1.524^{-2}}$ in grid units. The feed adds a center admittance and source, so the external forcing is entirely in $I$. For contour voltage $v$, eliminate the interior voltages by solving all right-hand sides with one banded factorization.

$$
K_{II}[X,u]=[K_{I\Gamma},f_I],\qquad V_I=u-Xv.
$$

$$
Z=K_{\Gamma\Gamma}-K_{\Gamma I}X,\qquad b=-K_{\Gamma I}u.
$$

Both $Z$ and $b$ change with every mask. The interior represents propagation around slots and resonance. The remaining question is how much voltage a loaded, radiating edge supports.

### 2. Choose the boundary terms

On oriented edge $e=(l,r)$, $(Pv)_e=(v_l+v_r)/2$ samples the edge voltage, and $(Dv)_e=v_r-v_l$ measures tangential variation. The 26 matrices in [terms](src/antenna/stage2.py#L138-L182) act on vertices through these maps. With a complex coefficient $c_j$ for each matrix, the contour system is

$$
Av=b,\qquad A=Z+\sum_{j=1}^{26}c_jR_j,\qquad
R_1=-\mathrm{Re}(\mu)P^TP,\quad R_2=D^TD.
$$

The first three fitted coefficients are approximately $0.81938-0.17748\mathrm{i}$, $0.70623+0.23008\mathrm{i}$ and $1.05085+0.03724\mathrm{i}$. The third term couples distinct edges. For midpoint distance $r_{ef}$ in mm, outward unit normals $n_e$ and thickness $h=1.524$ mm, define

$$
s_{ef}=\sqrt{r_{ef}^2+0.19},\quad
G_{ef}=\frac{h\exp(-\mathrm{i}ks_{ef})}{2\pi s_{ef}},\quad
N_{ef}=n_e\cdot n_f.
$$

$$
R_3=D^TGD-k^2P^T(G\odot N)P.
$$

The symbol $\odot$ denotes entrywise multiplication. An opposing-edge kernel $B$ can instead enter as a difference operator $-\mathrm{Re}(\mu)P^T[\mathrm{diag}(B\mathbf{1})-B]P$. Equal voltages cancel in that term. Gap width, convex and concave corners, thin strips and delayed interactions distinguish the remaining candidates. All use ordinary transpose for a complex symmetric system. The maximum measured relative solve residual is $6.67\times10^{-14}$ or less. It measures the accuracy of the algebraic solve only.

[Try the U-shaped patch](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?stage=2#method). Its 732 metal pixels give 653 interior vertices and 160 boundary vertices. Reflection reduces the latter to 81 unknowns. With the same far-field weights, retaining zero, two or all 26 boundary terms gives power RMSE **0.14766 → 0.06553 → 0.01351**. This single-patch intervention differs from the refitted validation study below. The internal voltage plots reconstruct $V_I$ for illustration. Normal inference requires only $v$.

### 3. Project edge moments onto angular functions

Write an edge midpoint in mm as $x+\mathrm{i}y$, and its outward normal as $n=n_x+\mathrm{i}n_y$. Shift the midpoint outward, then scale by the 32 mm half width. [moments](src/antenna/stage2.py#L186-L208) builds weights $F$ from a family polynomial $H$, an angular order and radial index $q=0,1,2$.

$$
z=(x+\mathrm{i}y+\delta n)/32,\qquad
F=\exp(-d_r|z|^2)|z|^{2q} H(z,n).
$$

For example, family N at angular order one uses $H=n$. For an ordinary voltage moment with mixing coefficient $a$, the two channels are

$$
Q_c=\mathrm{Re}(F)^TPv+a\,\mathrm{Im}(F)^TDv,\qquad
Q_s=\mathrm{Im}(F)^TPv-a\,\mathrm{Re}(F)^TDv.
$$

For the N and T families with $q<2$, $a$ equals $\alpha$ and $-\alpha$ respectively. Other voltage moments use zero. Gradient families use $Dv$ as their primary signal. Taking real and imaginary parts of the spatial weight separately keeps the complex voltage phase intact.

The angular functions combine sine and cosine harmonics of φ with polar basis functions, a shared envelope $\exp(t\cos\theta+c\cos^2\theta)$ and a factor $1+s\sin^2\theta$ on the φ component for nonzero azimuthal orders. They are orthogonalized once on import. The selected connections respect square-grid angular compatibility and parity. With $p$ the output polarization and $a$ the cosine or sine channel,

$$
E_p(\theta,\phi)=\sum_{k=1}^{144}W_k\sum_{a=1}^{2}Q_{L_k,a}\Psi_{k,a,p}(\theta,\phi).
$$

**Why 144 connection IDs?** They select 64 distinct moment pairs, often sending one pair to several angular functions. [unpack](src/antenna/stage2.py#L245-L272) reads the parity bit first, then takes remainders modulo 7, 3, 9 and 12 to recover angular order, radial power, family and column. The final quotient is the output group. Example ID 168 selects the G family with radial power 0, angular order 0, group 0, column 0 and positive sign. [Inspect every connection](results/antenna/parameters.json).

### 4. A compact, executable representation

The entry point of [x2.py](docs/patch/engine/x2.py) keeps the two tensor contractions visible. The first combines 26 boundary matrices. The second sums over selected links and moment channels, returning the two complex fields. The helper `assemble` includes the interior solve. [Expand the entire encoded program](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?stage=2#source) or read the [unpacked solver](src/antenna/stage2.py).

```python
DELTA,DECAY,ALPHA,TILT,CURVE,STRETCH=_p[:6]
C,W,ids=_p[6:58].view('<c16'),_p[58:346].view('<c16'),_p[346:].astype(int)
power=lambda X,Y:(X,Y,(lambda p:p/p.max())(abs(X)**2+abs(Y)**2))
edge=lambda Z,b,e,R:moments(e,solve(Z+np.einsum('k,kij->ij',C,R),b))[LINK]
predict=lambda m:power(*np.einsum('k,ks,kspij->pij',W,edge(*assemble(m)),PSI))
```

| [Sequence](results/antenna/stage2.csv) | Stored information | Count |
|---|---|---:|
| 0–5 | δ, radial decay, gradient mixing, tilt, curvature, stretch | 6 |
| 6–57 | 26 complex boundary coefficients | 52 |
| 58–345 | 144 complex radiation weights | 288 |
| 346–489 | Selected connection IDs | 144 |

The first six numbers are **1.0168, 0.7749, −0.4456, 0.2051, 1.0476, 0.1287**. The learned budget is 346 real scalars and 144 integer IDs. Counting nine additional fixed kernel scales and thresholds and one optional damping gives **500 entries**. Geometry, materials, numerical algorithms, angular grid and physical constants are fixed inputs or conventions. Boundary voltages are computed for each board.

In both short programs, `_p` restores the ordered CSV sequence from a Base85 string, zlib decompression and a reversible byte transpose. The stored numbers retain binary64 precision. IDs are converted back to integers. With LF line endings the complete [Stage 1](docs/patch/engine/x1.py) and [Stage 2](docs/patch/engine/x2.py) files are **16,347 B** and **11,347 B** respectively, including weights and helper functions. CSV files are inspection copies. Editing one will not change the predictor.

## How the heuristic search was run

Following [Weng’s approach](https://trinkle23897.github.io/beating-neural-nets/), numerical feedback changes the executable expression as well as its coefficients. The first stage explores current paths, mode families and coupling to the feed. The second moves the propagation calculation into a reduced wave equation. This changes the search space to boundary kernels and sparse radiation formulas.

1. Reconstruct substrate voltages for 160 training patches with equivalent current records. Compare kernel choices and regularization in a complex residual fit.
2. Search radiation formulas on 271 training patches, evaluating 156 configurations in four rounds including local mutations. Test four link-selection schemes on the 16 shortlisted configurations. Forward addition, deletion and swaps choose the sparse connections. Regularized complex least squares fits their weights.
3. Use 64 validation patches for model selection. The score is power RMSE + 0.026 × raw complex relative error + 0.018 × aligned relative error + 0.00009 × phase error in degrees. The [freeze record](results/antenna/freeze.json) documents the selected program. Neither test split supplied labels for fitting.

| [Validation experiment](results/antenna/ablation.json) | Power RMSE | Complex relative error |
|---|---:|---:|
| 3 fixed boundary coefficients | 0.09207 | 56.50% |
| 3 fitted terms · 96 boards | 0.05314 | 31.96% |
| 11 fitted terms · 96 boards | 0.04755 | 24.65% |
| 26 fitted terms · 96 boards | 0.02798 | 13.97% |
| 26 terms · 160 boards · forward selection | 0.02602 | 13.39% |
| 26 terms · 160 boards · allow swaps | **0.02508** | **13.21%** |

Each row reselects the 144 links and refits the radiation coefficients. Some rows also vary training size or regularization, so the entire gain cannot be attributed to term count.

**Two solves, zero residual iterations.** The [timed H10 program](src/antenna/stage2_fast.py) uses a banded interior solve and a complex symmetric contour solve. The [optional comparison](results/antenna/iterations.json) starts at zero and replaces the latter with at most five updates using one factorization of $A+0.003\,\mathrm{i}W_d$. Here $W_d$ is diagonal with half the contour degree per folded vertex.

$$
(A+0.003\,\mathrm{i}W_d)\Delta v_k=b-Av_k,\qquad v_{k+1}=v_k+\Delta v_k.
$$

Validation RMSE changed from 0.025076 to 0.025059 after five steps, below the preselected improvement threshold of 0.0001. The pooled test RMSE was 0.02493 with five steps. The direct solve remains the default.

## Evaluation and limitations

The two 64-patch test sets each contain four examples from each of 16 families. The first set had published H9 results. The fresh set tests previously unseen geometries within those same families. Across the 335 development and 128 test masks, all 463 geometries are distinct after removing rotations and reflections. The study does not hold out entire shape families.

| [Test set](results/antenna/results.json) | Model | Power RMSE | Below 0.1 | Complex relative error | Phase MAE | Symmetry-adjusted peak error |
|---|---|---:|---:|---:|---:|---:|
| Original 64 | H9 | 0.11215 | 31 | 77.82% | 38.43° | 21.83° |
| Original 64 | H10 | 0.02711 | 63 | 12.86% | 4.02° | 4.67° |
| Fresh 64 | H9 | 0.11969 | 27 | 80.95% | 42.06° | 18.01° |
| Fresh 64 | H10 | 0.02268 | 64 | 11.83% | 3.62° | 3.27° |
| 128 | H9 | 0.11592 | 58 | 79.38% | 40.24° | 19.92° |
| 128 | H10 | **0.02490** | **127** | **12.35%** | **3.82°** | **3.97°** |

Power RMSE uses linear peak-normalized power and solid-angle weights. The complex relative error uses both polarizations without amplitude or phase alignment. Each board has equal weight in the averages. The phase MAE uses absolute wrapped phase differences weighted by reference energy.

$$
\epsilon_P=\sqrt{\frac{\sum_{\theta,\phi}\sin\theta\,(P-P_{\mathrm{ref}})^2}{\sum_{\theta,\phi}\sin\theta}},\qquad
\epsilon_E=\sqrt{\frac{\sum_{p,\theta,\phi}\sin\theta\,|E_p-E_{p,\mathrm{ref}}|^2}{\sum_{p,\theta,\phi}\sin\theta\,|E_{p,\mathrm{ref}}|^2}}.
$$

The adjusted peak error takes the smallest angle over symmetry-equivalent reference peaks. The H10 mean becomes 45.84° if only the first array maximum is used. Grid spacing limits the interpretation of both values. The raw [per-board metrics](results/antenna/scores.csv) expose three instructive failures.

- [E patch #148](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?board=148&view=0#lab) has power RMSE 0.11655, the only H10 case above 0.1.
- [Parasitic patch #156](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?board=156&view=4#lab) has power RMSE 0.05313 but complex error 79.81%.
- [Split ring #185](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?board=185&view=1#lab) has competing peaks 80° apart. The reference power at the predicted peak is just 0.525 dB below its maximum.

These errors measure agreement with the project’s discrete FDTD simulator. A single cell spans the substrate thickness. Fine grids, measurements, other substrates, other frequencies, absolute gain and S-parameters remain unvalidated. The models support screening within the stated design space.

## Timing

**Paired FDTD comparison.** The film uses the first 16 historical test patches, one per family. The table uses a single thread on an i7-13700K, Python 3.14.1 and NumPy 2.3.5. Per board, run FDTD once and the two warmed predictors 11 times each in interleaved order. Take the median for each board, then the median across boards. Speed ratios use unrounded times.

| [Mask to complex fields and power](results/antenna/serial16.json) | Median | FDTD time / predictor time |
|---|---:|---:|
| 3D Yee FDTD | 8.562 s | 1× |
| H9 | 11.50 ms | 744× |
| H10 | 2.885 ms | 2,968× |

The grid is 96 × 96 × 32 with cells of 1 × 1 × 1.524 mm, 16 cells of lateral padding per side, a 15-cell vertical gap above and below, eight absorbing layers, 8,000 time steps and sampling every eight steps. FDTD timing includes process launch, pipe transfer, time marching, spectral extraction and far-field projection. Model import, offline search and disk I/O are excluded. One FDTD run can return many frequencies, while this comparison requests 5 GHz only.

A [separate 128-board benchmark](results/antenna/timings.json) with five shuffled rounds measured 23.51 ms for H9, 7.75 ms for optimized H10 and 7.79 ms for its five-step variant. These times are reported separately from the paired speed ratios.

## Reproduce the results

From the repository root, the example checks all 128 cases against the archived metrics, checks both CSV sequences and compares the compact, readable and optimized programs.

```bash
python -m pip install -r requirements.txt
python -B examples/antenna_demo.py
```

```python
import numpy as np
from src.antenna import stage1, stage2_fast

with np.load("results/antenna/testsets.npz") as data:
    mask = data["m"][3]
Et1, Ep1, P1 = stage1.predict(mask)
Et2, Ep2, P2 = stage2_fast.predict(mask)
Et5, Ep5, P5 = stage2_fast.predict(mask, steps=5)
```

- [Film and companion code](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v2.0.0) include a stand-alone two-stage example. [H10_5GHz.zip](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/download/v2.0.0/H10_5GHz.zip) includes predictions, checks and benchmark scripts. Extract into a new folder and run `python -B verify.py`, `python -B audit.py` and optionally `python -B benchmark.py`.
- [H10_search.zip](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/download/v2.0.0/H10_search.zip) contains development fields and training currents. Extract into a separate empty folder and run `python -B feed5_07/replay.py`. This reruns selection from archived training data. The archives omit the platform-specific FDTD executable.
- [Original H9 study](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/h9.html) · [Earlier wideband experiments](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/wideband.html) · [Poisson companion study](POISSON.md)
