# 用 Heuristic Learning 求解二维 Poisson 方程

[English](POISSON.md) · [在线播放 · 01:56](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) · [下载视频](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0) · [Stage 1](src/p403.py) · [Stage 2](src/explicit49.py) · [实验数据](results/results.csv) · [5 GHz 贴片天线 · 交互研究页](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/)

**物理方程已经确定，程序还需要学习什么？** 本项目用 Heuristic Learning（启发式学习）探索两种静电场正向求解方法。给定介质分布和一个点源，两版程序都直接输出电势及电场，推理时均无迭代。

[![两阶段视频节选，展示边界压缩、固定格林算子和电场对照](media/overview.gif)](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh)

在同一批 **10,000 个独立测试样本**上，第一版用 403 字节 Python 代码将平均电场相对误差控制在 **0.00139%**。第二版禁止逐样本矩阵分解，改用 49 个拟合系数预测等效源并修正电势，单例耗时中位数减少 **20.4%**，平均电场误差为 **1.737%**。

| 程序 | 拟合参数 | 平均电势误差 | 平均电场误差 | 电场误差 P95 | 单例耗时中位数 |
|---|---:|---:|---:|---:|---:|
| Stage 1 · [P403](src/p403.py) | 7 | 0.00255% | 0.00139% | 0.00171% | 0.9114 ms |
| Stage 2 · [Explicit49](src/explicit49.py) | 49 | 0.53184% | 1.73728% | 4.43292% | 0.7253 ms |
| [完整有限差分参考解](src/environment.py) | 0 | — | — | — | 1.2657 ms |

上述速度比较限于本机的两个 Python 实现。误差基准为同一网格上的完整离散解。实验没有复现原论文的卷积神经网络，也没有测量连续方程的离散化误差。

## 快速复现

建议在独立 Python 环境下运行。原实验使用 Python 3.14.1、NumPy 2.3.5 和 SciPy 1.16.3。

```bash
git clone https://github.com/SheenaAsuka/heuristic-learning-poisson.git
cd heuristic-learning-poisson
python -m pip install -r requirements.txt
python -B examples/demo.py
```

[示例程序](examples/demo.py)读取视频中的混合四椭圆样本 **0257**，两版电场误差分别约为 `0.00132367%` 和 `1.36606177%`。在仓库根目录也可以构造自己的介质分布。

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

## Heuristic Learning 体现在哪里

沿用 Jiayi Weng [1] 对 Heuristic Learning 的描述，本项目把**可执行程序本身**作为改进对象。GPT-6.3 Astra 参与提出数学表达式和候选程序。根据数值反馈，调整物理表示、筛选特征并重新分配参数预算。随后通过离线最小二乘和离散搜索确定系数。部署后无需调用大模型、神经网络或预存的场解。

本项目用 **HL-2** 简称上述流程。两个阶段分别是独立的求解器，Stage 2 无需读取 Stage 1 的结果。仓库支持从给定候选公式出发复现数值拟合、选型和盲测，无法逐步重放最初的大模型探索过程。

### Stage 1 · 学习均匀外层的响应

介质变化集中在中央。保留 36 × 36 个节点，用每侧 3 个等效层近似 13 个均匀外层，未知量从 3,844 个降至 1,764 个。四条边共用 4 个法向电阻和 3 个切向权重。

[结构搜索](src/search.py)使用 50 个训练样本和 150 个验证样本，比较候选公式及等效层数。量化前，三层是同时满足两项验证精度要求的最少层数。再用[可打印字节搜索](src/quantize.py)把 7 个系数编码为 `Xfuxslr`，解码时保持法向电阻之和为 14 个网格单位。

```python
a = 1 + np.arange(1, 8)**3 * [*b'Xfuxslr'] / 5672.4
```

每例按输入介质分布组装带状矩阵，调用一次 `solveh_banded` 完成 Cholesky 分解与回代。**403 字节**指含参数串的[整个源文件](src/p403.py)大小，不包括依赖库和运行时内存。

[层数与公式搜索记录](results/search_log.json) · [量化记录](results/quantized.json) · [7 个参数](results/parameters7.csv)

### Stage 2 · 学习等效极化源

去掉逐样本矩阵分解后，所有输入共用同一均匀背景格林算子。程序分三步表示介质的影响。

1. **38 个系数预测极化源。** 用介电常数反差、源与网格面的相对位移、多尺度几何矩构造特征。每个面给相邻节点加入等量异号的源项。
2. **一次固定格林作用。** 将一个 36 × 36 的等效源映射为初始电势。$V$ 取 62 阶归一化正弦基的第 14 至 49 行，行号从 1 开始。保留整个接地区域的全部频率。
3. **11 个系数修正电势。** 窗口内介质发生跳变的相邻节点对少于 630 时用 4 项，否则用 7 项。所有项均读取同一份初始电势。最后以负中心差分计算电场。

```python
def green(r):
    return V @ ((V.T @ r @ V) * H) @ V.T
```

其中 $H_{mn}=1/(d_m+d_n)$，$d_m=4\sin^2(\pi m/126)$。正弦基和频域权重均可解析预计算。推理时只需普通矩阵乘法和逐点运算，无需数值矩阵分解。49 个标量包含两组分支的权重，不包括固定滤波尺度、网格和分支阈值。

[联合拟合](src/blend_fit.py)逐项删减候选特征，再交替拟合极化源与局部修正公式，共三轮。用 650 个训练样本和 500 个验证样本比较 33 + 6 + 10 与 38 + 4 + 7 两种分配，按平均电场误差加 0.25 倍平均电势误差选型。前期特征探索曾使用同一训练流中最多 1,200 个样本。离线拟合和参考解生成仍使用线性求解器。

[49 个系数与对应特征](results/parameters49.csv) · [候选公式验证分数](src/blend_results.json) · [推理核验](tests/check_forward.py)

## 物理问题与评测方法

$$
-\nabla\cdot(\varepsilon_r\nabla\phi)=b,\qquad
b=\rho/\varepsilon_0,\qquad
\phi|_{\partial\Omega}=0,\qquad
\mathbf E=-\nabla\phi .
$$

[算例生成器与参考求解器](src/environment.py)受 Shan 等人 [2] 的二维问题启发。全部样本在本项目内生成，未使用论文作者的数据、网络权重或实现。

- 64 × 64 网格，间距 0.1 m，四周接地。`[16:48,16:48]` 外相对介电常数为 10，网格面取相邻节点算术平均。
- 输入为双精度数组。单个正点源满足 `b[14,16+3*j]=100`，$j=0,\ldots,10$，下标从 0 开始。
- 输出为中央 32 × 32 区域的电势和两个电场分量，单位分别为 V 和 V/m。正 $x$ 沿列号递增方向，正 $y$ 沿行号递增方向。短程序未内置输入条件检查。
- 中心椭圆、同材质四椭圆、混合四椭圆、偏心椭圆和 2 × 2 随机块各 2,000 例。椭圆介电常数取自 1.25、2.5、5、20、40 和 80，随机块在 [2.5, 80] 上均匀取值。

电势误差为每例 1,024 个节点的平均绝对百分比误差。电场误差为 $100\|\widehat{\mathbf E}-\mathbf E\|_2/\|\mathbf E\|_2$，以百分数计，两个分量拼接后取范数。表中均值按样本等权平均，P95 为第 95 百分位。

计时使用 Intel Core i7-13700K，固定单线程，预热后每例随机打乱各方法的调用顺序。包含与输入有关的准备、求势和求场，排除导入及只依赖网格的预计算。机器、数值库和实现方式均影响耗时。

### 消融与局限

| Stage 2 的计算步骤 | 平均电场相对误差 |
|---|---:|
| 固定格林算子直接作用于原始点源 | 37.83188% |
| 加入预测的等效极化源，关闭局部修正 | 2.80123% |
| 完整公式 | 1.73728% |

Stage 2 对密集介质界面较敏感。在 2 × 2 随机块上，平均电场误差为 **3.94%**。额外 200 例逐点随机取 1.25 或 80 的介质中，Stage 2 误差达到 **24.10%**，Stage 1 为 **0.00138%**。另外 200 例将点源右移一列，Stage 2 误差为 **1.68%**。主表不含这两组压力测试。其他边界条件、不同网格及多源问题尚未验证。

## 重现实验

```bash
python -B tests/verify_results.py
python -B src/bench.py --seed 2162928929100473372 --out runs/replay
python -B tests/verify_results.py runs/replay
python -B tests/check_forward.py runs/forward.json
```

第一条命令根据[逐例数据](results/paired.csv.gz)重算全部 88 行汇总指标。重跑时使用[冻结记录](results/freeze.json)和[历史输入指纹](00_inputs/earlier_hashes.bin)生成相同的 10,400 个不同输入，按顺序比对输入指纹和两版误差。数值比较允许浮点舍入偏差，计时随环境变化。原始冻结记录还列出了前期探索文件，本仓库选取了基准程序和复现两阶段数值拟合所需的文件。

完整评测后，可运行以下命令复现离线搜索。每次指定新输出路径。量化程序默认读取[冻结的连续系数](src/parameters.json)，新拟合的系数另存以便比较。

```bash
python -B src/search.py runs/exterior
python -B src/quantize.py runs/quantized.json
python -B src/blend_fit.py runs/blend.json
```

研究中引用本项目时，请注明[软件版本](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0)、提交号、使用的求解器及测试集。

## 参考文献

1. J. Weng, “[Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/),” Dec. 24, 2026. Blog post. See also the [compact program demonstration](https://x.com/Trinkle23897/status/2137789994047852852).
2. T. Shan, W. Tang, X. Dang, M. Li, F. Yang, S. Xu, and J. Wu, “[Study on a Fast Solver for Poisson’s Equation Based on Deep Learning Technique](https://doi.org/10.1109/TAP.2020.2985172),” *IEEE Transactions on Antennas and Propagation*, vol. 68, no. 9, pp. 6725–6733, Sept. 2020. DOI [10.1109/TAP.2020.2985172](https://ieeexplore.ieee.org/document/9062556).

## 致谢

感谢 **Tao Shan 等人**关于 Poisson 方程快速求解的研究为本项目提供了算例设计参考。
