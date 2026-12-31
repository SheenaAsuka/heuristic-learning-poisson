# Heuristic Learning 在电磁场中的应用

[中文网站](https://sheenaasuka.github.io/heuristic-learning-poisson/?lang=zh) · [English](README.md) · [English website](https://sheenaasuka.github.io/heuristic-learning-poisson/?lang=en)

能否用一段很短的程序，从材料和几何形状直接预测电磁场？这两个案例用**启发式学习**搜索显式数值表达式，离线拟合系数，再用独立仿真样本检验冻结后的程序。

| | [01 · 二维 Poisson 方程](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) | [02 · 贴片天线辐射方向图](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh) |
|---|---|---|
| | [![介质与电势](docs/electro.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) | [![贴片与方向图](docs/radiation.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh) |
| 输入 | 64 × 64 介质分布与点源 | 5 GHz，64 × 64 对称金属掩膜 |
| 输出 | 电势与电场 | 复数 Eθ、Eφ 与归一化总功率 |
| 参数 | 第一阶段 7 个，第二阶段 49 个 | H9 共 1,000 个实参数 |
| 独立测试 | 10,000 个算例 | 16 类形状，共 64 块贴片 |
| 结果 | 平均相对场误差分别为 0.00139% 和 1.73728% | 平均归一化功率 RMSE 为 0.11215 |
| 深入了解 | [视频演示](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) · [研究与复现](POISSON.zh-CN.md) | [交互图](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh) · [参数](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#params) · [复算包](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/H9-5GHz.zip) |

两项误差衡量不同物理量，数值不可直接比较。两例在线均无迭代修正。第一阶段使用带状矩阵分解，第二阶段和 H9 在线无需矩阵分解。H9 仅针对固定基板且保持馈点对称的贴片，尚无实测验证。

## H9 理论解释与两路面电流计算

**启发式搜索找到了什么？** 两点到馈点的直线距离相同，槽口却可能让电流到达它们的路径完全不同。H9 并行构造同一顶层金属面电流的两种近似。每路都输出 $J_x,J_y$ 两个复分量。分支编号只区分传播和共振参数，与导体层数、极化方向无关。

### 1. 从金属几何到电距离

$M$ 为二值金属掩膜。从馈点出发，候选路径至多由四段横竖交替的线段组成。长度按像素计，金属外每单位长度额外罚 256。前缀和与累计最小值同时考虑先横后竖和先竖后横。按[路径代码](docs/patch/model/h9_source.py#L12-L36)，将最低代价超出曼哈顿距离的部分取商和余数。

$$
A=C_{\min}-|x|-|y|,\quad G=\lfloor A/256\rfloor,\quad D=A-256G,
$$

$$
w_b=M\exp(-\beta_b G-\eta_b D).
$$

| [参数](docs/patch/model/parameter_index.csv) | 分支 0 | 分支 1 |
|---|---:|---:|
| 跨隙衰减 $\beta$ / 绕行衰减 $\eta$ | 3 / 0.002 | 2 / 0.010 |
| 平滑宽度 / 阻挡系数 | 3.5 / 4.1 | 4.0 / 5.0 |
| 通道宽度指数 / 边缘权重 / 槽口权重 | 0.45 / 0.25 / 0.16 | 0.65 / 0.30 / 0.158 |
| 对称参与指数 $p_b$ | 0.55 | 0.95 |

跨隙量 $G$ 增加 1 时，两路权重分别降至原值的 0.050 和 0.135。绕行量 $D$ 增加 20 时，分别降至 0.961 和 0.819。因此在 $w_b$ 这一项上，分支 0 更偏好连续金属路径，分支 1 对绕行更敏感。跨隙权重描述远端金属的参与程度，空隙中没有导电链路。

### 2. 对称性与复面电流

每路沿五个方向各构造十个试探电势，用局部金属宽度伸缩坐标，再按阻挡程度平滑、去除加权均值，得到 $\psi_{bn}$。对同时保持贴片和馈点不变的网格对称群 $S$ 取平均。沿正 $x$ 或正 $y$ 方向，从像素 $i$ 到相邻像素 $j$ 取前向差分。

$$
u_{bn}(r)=\frac{1}{|S|}\sum_{g\in S}\psi_{bn}(g^{-1}r),\qquad
j_{bn,ij}=\min(w_{b,i},w_{b,j})[u_{bn}(j)-u_{bn}(i)].
$$

镜像使法向电流反号、切向电流同相。绕馈点旋转 180° 使两个面内分量都反号，复相量不取共轭。令 $\rho$ 为投影后与投影前的边缘加权模态能量比。在中心四个像素取平均得到馈电耦合 $h=\langle u\rangle_{2\times2}\rho^{p_b}$，当 $\rho\le10^{-8}$ 时令其为零。

$$
\ell_{bn}=\frac{y_{bn}}{t_{bn}-1+\mathrm{i}z_{bn}},\qquad
Q_b=\left(1+25\,\lambda_b\sum_n\ell_{bn}\frac{h_{bn}^2}{E_{bn}}\right)^{-1}
$$

$$
\boxed{J^{(b)}_{ij}=Q_b\sum_{n=1}^{50}\ell_{bn}\frac{h_{bn}}{E_{bn}}j_{bn,ij}},\qquad b=0,1.
$$

$E$ 包含投影后的能量、单像素槽两侧的电势跳变项及数值保护项。每路 36 个共振参数控制失谐 $t-1$、损耗 $z$、激励 $y$ 和复加载 $\lambda$。共振分母和分支共用的馈电因子 $Q_b$ 共同决定相位。详见[模态与加载计算](docs/patch/model/h9_source.py#L39-L93)。

### 3. 从两路电流到远场

在仓库根目录执行以下示例。

```python
import numpy as np
from docs.patch.model.h9_source import current, predict

with np.load("docs/patch/model/audit_labels.npz") as data:
    mask = data["m"][3]  # U-shaped patch 131
Jx0, Jy0 = current(mask, branch=0)
Jx1, Jy1 = current(mask, branch=1)
Et, Ep, P = predict(mask)
```

$J_x$ 尺寸为 $64\times63$，$J_y$ 为 $63\times64$。这些链路电流是未标定的代理量。[远场计算](docs/patch/model/h9_source.py#L116-L164)先把模态投影到 17 个空间矩，再将两路及其模态子集的特征与径向行波组合，用 348 个复系数合成角向谐波。该过程无需显式生成两张完整电流图，也没有按固定比例平均两路电流。

最后施加对称投影、方向功率修正和共用复增益，将 $|E_\theta|^2+|E_\phi|^2$ 除以整球峰值。以 131 号贴片为例，功率 RMSE 仅为 0.03804，加权相位误差却为 66.64°。功率图吻合不足以验证相位或以 A/m 表示的局部面电流。

## 运行示例

安装 Python 和 NumPy 后，在仓库根目录执行以下命令。

```bash
python examples/demo.py
python docs/patch/model/verify_h9.py
```

可直接阅读 [7 参数版本](src/p403.py)、[49 参数版本](src/explicit49.py) 和 [H9 可编辑源码](docs/patch/model/h9_source.py)。[Poisson 研究说明](POISSON.zh-CN.md) 收录了 Jiayi Weng 的启发式学习工作和相关参考文献。

## 致谢

感谢 Tao Shan 等人关于 Poisson 方程快速求解的相关工作。
