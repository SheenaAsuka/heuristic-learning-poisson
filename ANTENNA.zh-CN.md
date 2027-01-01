# 启发式学习与 5 GHz 贴片天线辐射预测

[双案例首页](README.zh-CN.md) · [English](ANTENNA.md) · [交互比较](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#lab) · [演示视频 · 01:56](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#video) · [发布包](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v2.0.0)

**允许直接求解后，哪一部分值得交给方程？** H9 用路径、对称性与共振近似传播。H10 在金属覆盖区内求解传播，把开放轮廓的等效负载交给学习。在同一批 128 个几何上，平均功率 RMSE 从 **0.11592 降至 0.02490**。两套程序都预测复场，输入只需金属掩膜。

[![全部 128 块贴片的配对功率误差](media/antenna.zh-CN.svg)](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#results)

## 问题与坐标约定

- 64 × 64 mm 区域内的 PEC 贴片，1.524 mm 厚 RO4003C 基板（相对介电常数 3.55，损耗角正切 0.0027），等大的有限 PEC 地。中心为 50 Ω 竖直集总 Ez 端口。无过孔、竖直 PEC 或地板开孔。
- `mask[y,x]` 为二值金属掩膜，每像素 1 mm，中心 4 × 4 像素须覆盖金属。至少有一种保持馈点不动的精确网格对称，包括水平、竖直或对角线镜像以及 90° 或 180° 旋转。[几何筛选器](src/antenna/eligibility.py)还约束细条、边缘密度与孤岛。新形状可先调用 `eligible(mask)`，推理函数自身只检查掩膜、中心焊盘与对称性。
- 原点在地板中心，列和行分别沿 +x、+y 增长。θ 从 +z 量起，0° 到 180° 每隔 10°。φ 从 +x 向 +y，0° 到 345° 每隔 15°。两路极化各为 (19, 24) 复数组，沿用参考约定 $r\exp(+\mathrm{i}kr)E/V_{\mathrm{open}}$。

$$
P(\theta,\phi)=\frac{|E_\theta|^2+|E_\phi|^2}{\max_{\theta,\phi}(|E_\theta|^2+|E_\phi|^2)}.
$$

## Stage 1 · H9 · 两路面电流近似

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

### 4. 紧凑程序保留了哪些计算

下面直接摘自 [x1.py](docs/patch/engine/x1.py) 的入口，借用 [Jiayi Weng 原帖](https://x.com/Trinkle23897/status/2137789994047852852)的紧凑表达方式。单独运行这几行还需要文件中的 Base85 参数串和辅助函数。[展开或复制完整文件](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&stage=1#source)。

```python
V=_p[:993]
power=lambda X,Y:(X,Y,(lambda p:p/maximum(p.max(),1e-30))(abs(X)**2+abs(Y)**2))
field=lambda m,s:synthesize(m,s,predict_r(m),F(m,s,0),F(m,s,1))
predict=lambda m:power(*field(*check(m)))
```

- `check` 识别实际对称群。两次 `F` 分别计算各路端口响应、全部模态矩与子组模态矩。仅在显式请求时才展开两组电流数组。
- `predict_r` 在 64 条射线上对 44 个半径做双线性插值。令 $m$ 为插值后的金属覆盖率，$\bar m$ 为角向偏移 ±2 个采样的均值。金属有效折射率取 $1.8+0.14(\bar m-1)$，沿射线累加混合折射率 $m[1.8+0.14(\bar m-1)]+1-m$。径向衰减每像素 0.014，累计跨隙惩罚为 0.85，再加入反向射线间的反射项，共同提供相位特征。
- `synthesize` 组合这些特征。[顺序参数表](results/antenna/stage1.csv)的 0–19 对应分支参数，20–91 对应共振极点，92–787 为复场权重，788–975 修正功率和角向形状，976–992 控制增益与尺度，993–999 控制行波与包络。1,000 项预算含固定选择和保留位。H9 在线不分解矩阵、不解线性方程、不迭代。

## Stage 2 · H10 · 内部传播与学习边界负载

### 1. 将覆盖区约化到轮廓

参考网格在基板厚度方向只有一格，由此在 65 × 65 个顶点上引入标量电压。每个金属像素向每条边贡献一半导纳，向每个角点贡献四分之一复质量项。四周全为金属的顶点属于内部 $I$。其他有效顶点构成轮廓 $\Gamma$，包括凹角与槽边。在**装配之前**合并对称等价的顶点。

对无源内部顶点 $a$，四邻域离散方程及 [schur](src/antenna/stage2.py#L48-L118) 的频率修正为

$$
(4-\mu)V_a-\sum_{q\sim a}V_q=0,\qquad
\hat k=\frac{2\sin(kd/2)}{d},\qquad
\mu=3.55\,\hat k^2\left(1-0.0027\,\mathrm{i}\frac{k}{\hat k}\cos(kd/2)\right).
$$

其中 $k=2\pi\cdot5/299.792458$，单位为每毫米，$d=0.965/\sqrt{2+1.524^{-2}}$ 采用网格单位。馈点在中心增加导纳与源项，激励全部位于 $I$。记轮廓电压为 $v$，共用一次带状分解处理全部右端项，消去内部电压。

$$
K_{II}[X,u]=[K_{I\Gamma},f_I],\qquad V_I=u-Xv.
$$

$$
Z=K_{\Gamma\Gamma}-K_{\Gamma I}X,\qquad b=-K_{\Gamma I}u.
$$

$Z$ 和 $b$ 逐板计算。内部传播已经包含绕槽与共振效应。剩下的问题是开放边缘受负载和辐射影响后，应当产生怎样的电压。

### 2. 构造与学习边界项

沿有向边 $e=(l,r)$，$(Pv)_e=(v_l+v_r)/2$ 表示边缘电压，$(Dv)_e=v_r-v_l$ 表示沿边变化。通过这两个映射，[terms](src/antenna/stage2.py#L138-L182) 中 26 个矩阵作用在轮廓顶点上。每个矩阵配一个复系数 $c_j$，轮廓方程为

$$
Av=b,\qquad A=Z+\sum_{j=1}^{26}c_jR_j,\qquad
R_1=-\mathrm{Re}(\mu)P^TP,\quad R_2=D^TD.
$$

前三个拟合系数约为 $0.81938-0.17748\mathrm{i}$、$0.70623+0.23008\mathrm{i}$、$1.05085+0.03724\mathrm{i}$。第三项耦合不同边缘。两边中点距离 $r_{ef}$ 以毫米计，$n_e$ 为外法向单位向量，$h=1.524$ mm，定义

$$
s_{ef}=\sqrt{r_{ef}^2+0.19},\quad
G_{ef}=\frac{h\exp(-\mathrm{i}ks_{ef})}{2\pi s_{ef}},\quad
N_{ef}=n_e\cdot n_f.
$$

$$
R_3=D^TGD-k^2P^T(G\odot N)P.
$$

$\odot$ 表示逐元素相乘。对于相向边，还可以让核 $B$ 通过差分算子 $-\mathrm{Re}(\mu)P^T[\mathrm{diag}(B\mathbf{1})-B]P$ 进入方程，等电压时该项抵消。其他候选项区分槽宽、凸角、凹角、细条与延迟互耦。复对称系统使用普通转置。实测最大相对求解残差低于 $6.67\times10^{-14}$，它仅反映代数方程求解精度。

[交互查看 U 形贴片](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&stage=2#method)。732 个金属像素对应 653 个内部点和 160 个轮廓点，镜像折叠后保留 81 个边界未知量。固定远场权重，依次保留 0、2、26 个边界项，功率 RMSE 为 **0.14766 → 0.06553 → 0.01351**。这是单板干预。下文的验证集实验则会重新拟合远场权重。内部电压图为绘图回代 $V_I$，实际推理只需要 $v$。

### 3. 将轮廓矩投影到双极化角向基

边中点记作 $x+\mathrm{i}y$，单位为毫米，外法向写为 $n=n_x+\mathrm{i}n_y$。先将中点向外平移，再按半板宽 32 mm 缩放。[moments](src/antenna/stage2.py#L186-L208) 根据矩族多项式 $H$、角阶与径向幂次 $q=0,1,2$ 构造权重 $F$。

$$
z=(x+\mathrm{i}y+\delta n)/32,\qquad
F=\exp(-d_r|z|^2)|z|^{2q} H(z,n).
$$

例如角阶为 1 的 N 族使用 $H=n$。混合系数为 $a$ 的电压矩有两路分量

$$
Q_c=\mathrm{Re}(F)^TPv+a\,\mathrm{Im}(F)^TDv,\qquad
Q_s=\mathrm{Im}(F)^TPv-a\,\mathrm{Re}(F)^TDv.
$$

当 $q<2$ 时，N 与 T 族的 $a$ 分别取 $\alpha$ 和 $-\alpha$。其他电压矩取零。梯度族直接以 $Dv$ 为主信号。只对空间权重取实部与虚部，可以保留电压本身的复相位。

角向基将 φ 的正余弦谐波与极角基相乘，并引入公共包络 $\exp(t\cos\theta+c\cos^2\theta)$。非零方位角阶的 φ 极化再乘 $1+s\sin^2\theta$。导入时统一正交化一次。选出的连接保持方格网的角阶相容性与奇偶关系。记 $p$ 为输出极化，$a$ 为正弦或余弦通道，则

$$
E_p(\theta,\phi)=\sum_{k=1}^{144}W_k\sum_{a=1}^{2}Q_{L_k,a}\Psi_{k,a,p}(\theta,\phi).
$$

**为何需要 144 个连接编号？** 这些连接复用 64 个不同的空间矩对，一个矩对可通向多个角向函数。[unpack](src/antenna/stage2.py#L245-L272) 先取奇偶位，再依次对 7、3、9、12 取余，恢复角阶、径向幂次、矩族和列，最后的商为输出组。例如编号 168 对应 G 族、径向幂次 0、角阶 0、第 0 组第 0 列、正号。[查看每条连接](results/antenna/parameters.json)。

### 4. 紧凑程序与参数表示

[x2.py](docs/patch/engine/x2.py) 的入口保留两次张量收缩。第一次组合 26 个边界矩阵，第二次沿连接和矩通道求和，返回两路复场。`assemble` 包含内部求解。[展开全部编码与函数](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&stage=2#source)，或阅读[显式展开的求解器](src/antenna/stage2.py)。

```python
DELTA,DECAY,ALPHA,TILT,CURVE,STRETCH=_p[:6]
C,W,ids=_p[6:58].view('<c16'),_p[58:346].view('<c16'),_p[346:].astype(int)
power=lambda X,Y:(X,Y,(lambda p:p/p.max())(abs(X)**2+abs(Y)**2))
edge=lambda Z,b,e,R:moments(e,solve(Z+np.einsum('k,kij->ij',C,R),b))[LINK]
predict=lambda m:power(*np.einsum('k,ks,kspij->pij',W,edge(*assemble(m)),PSI))
```

| [参数顺序](results/antenna/stage2.csv) | 存储内容 | 数量 |
|---|---|---:|
| 0–5 | 轮廓偏移、径向衰减、梯度混合、极角倾斜、曲率、极化伸缩 | 6 |
| 6–57 | 26 个复边界系数 | 52 |
| 58–345 | 144 个复辐射权重 | 288 |
| 346–489 | 选中的连接编号 | 144 |

前六个值依次为 **1.0168、0.7749、−0.4456、0.2051、1.0476、0.1287**。学习项为 346 个实数和 144 个整数编号。再计入 9 个固定核尺度与阈值、1 个可选阻尼，总计 **500 项**。几何、材料、数值算法、角网格与物理常数属于已给输入或约定。各板边界电压逐板计算。

两个紧凑程序都用 Base85 解码、zlib 解压和可逆字节转置恢复 `_p`，顺序与 CSV 一致，保留双精度，编号还原为整数。按 LF 换行统计，[Stage 1](docs/patch/engine/x1.py) 与 [Stage 2](docs/patch/engine/x2.py) 完整程序分别为 **16,347 字节**和 **11,347 字节**，含权重及辅助函数。CSV 供核对，单独修改它不会改变推理结果。

## 启发式搜索过程

沿用 [Weng 的方法](https://trinkle23897.github.io/beating-neural-nets/)，数值反馈同时改变可执行表达式和系数。第一阶段探索电流路径、模态族及馈点耦合。第二阶段将内部传播交给约化波动方程，把搜索空间集中到边界核与稀疏辐射公式上。

1. 从 160 块有等效电流记录的训练板重建基板电压，在复残差拟合中比较边界核与正则强度。
2. 使用 271 块训练板搜索辐射公式。四轮含局部变异共评估 156 组配置，筛出 16 组分别试 4 种连接选择方式，采用前向添加、回删与交换选择稀疏连接，再由正则化复最小二乘拟合权重。
3. 另用 64 块验证板选型。分数为功率 RMSE + 0.026 × 未对齐复场相对误差 + 0.018 × 对齐后误差 + 0.00009 × 相位误差度数。[冻结记录](results/antenna/freeze.json)记载选定程序。拟合不使用两批测试场标签。

| [验证集实验](results/antenna/ablation.json) | 功率 RMSE | 复场相对误差 |
|---|---:|---:|
| 3 项边界系数固定 | 0.09207 | 56.50% |
| 拟合 3 项 · 96 块 | 0.05314 | 31.96% |
| 拟合 11 项 · 96 块 | 0.04755 | 24.65% |
| 拟合 26 项 · 96 块 | 0.02798 | 13.97% |
| 26 项 · 160 块 · 前向选连接 | 0.02602 | 13.39% |
| 26 项 · 160 块 · 允许交换 | **0.02508** | **13.21%** |

各行均重新选择 144 条连接并重新拟合辐射系数。部分行还改变了训练量或正则化，全部收益不能简单归因于项数。

**两次直接求解，零次残差迭代。** [H10 计时版](src/antenna/stage2_fast.py) 使用内部带状求解与复对称轮廓求解。[可选对照实验](results/antenna/iterations.json)从零开始，把后者改为最多五次更新，复用 $A+0.003\,\mathrm{i}W_d$ 的一次分解。对角矩阵 $W_d$ 取折叠顶点所连轮廓边数的一半。

$$
(A+0.003\,\mathrm{i}W_d)\Delta v_k=b-Av_k,\qquad v_{k+1}=v_k+\Delta v_k.
$$

验证集 RMSE 经五步后从 0.025076 变为 0.025059，降幅未达到预设的 0.0001。五步版合并测试 RMSE 为 0.02493，默认仍用直接解。

## 评测与适用边界

两组各 64 块测试板，每组均含 16 个形状族，每族 4 块。原集已有 H9 公开结果，新增集检验相同形状族中的新几何。335 块开发板和 128 块测试板在消除旋转与反射等价后，463 个几何均互异。尚未验证完全留出的形状族。

| [测试集](results/antenna/results.json) | 模型 | 功率 RMSE | 低于 0.1 | 复场相对误差 | 相位误差 | 对称折算主瓣角差 |
|---|---|---:|---:|---:|---:|---:|
| 原 64 块 | H9 | 0.11215 | 31 | 77.82% | 38.43° | 21.83° |
| 原 64 块 | H10 | 0.02711 | 63 | 12.86% | 4.02° | 4.67° |
| 新 64 块 | H9 | 0.11969 | 27 | 80.95% | 42.06° | 18.01° |
| 新 64 块 | H10 | 0.02268 | 64 | 11.83% | 3.62° | 3.27° |
| 128 | H9 | 0.11592 | 58 | 79.38% | 40.24° | 19.92° |
| 128 | H10 | **0.02490** | **127** | **12.35%** | **3.82°** | **3.97°** |

功率 RMSE 基于线性峰值归一化功率并按立体角加权。复场相对误差合并两路极化，不校正幅度或相位。跨板平均时每块板等权。相位误差按参考能量加权，计算包裹相位差的绝对值。

$$
\epsilon_P=\sqrt{\frac{\sum_{\theta,\phi}\sin\theta\,(P-P_{\mathrm{ref}})^2}{\sum_{\theta,\phi}\sin\theta}},\qquad
\epsilon_E=\sqrt{\frac{\sum_{p,\theta,\phi}\sin\theta\,|E_p-E_{p,\mathrm{ref}}|^2}{\sum_{p,\theta,\phi}\sin\theta\,|E_{p,\mathrm{ref}}|^2}}.
$$

主瓣角差在实际几何的对称等价峰中取最小夹角。如果只选数组第一个最大值，H10 的平均角差为 45.84°。两项结果都受角网格分辨率限制。[逐板数据](results/antenna/scores.csv)里有三种值得注意的失败情形。

- [E 形 #148](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&board=148&view=0#lab) 的功率 RMSE 为 0.11655，是 H10 唯一超过 0.1 的样本。
- [寄生贴片 #156](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&board=156&view=4#lab) 功率 RMSE 为 0.05313，复场相对误差却有 79.81%。
- [开口环 #185](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&board=185&view=1#lab) 有相距 80° 的竞争峰。参考场在预测峰处只比真实峰低 0.525 dB。

误差表示对项目离散 FDTD 仿真的拟合程度，厚度方向仅一格。细网格、实测、其他基板、其他频率、绝对增益及 S 参数尚未验证。适用场景为给定设计空间内的快速筛选。

## Timing

**FDTD 配对计时。** 视频采用原测试集前 16 块，每个形状族一块。i7-13700K 单线程，Python 3.14.1、NumPy 2.3.5。每板 FDTD 运行 1 次，两预测器预热后交错运行，各 11 次。先取单板中位数，再取跨板中位数。加速比使用未舍入的时间。

| [从掩膜到复场与功率](results/antenna/serial16.json) | 中位耗时 | FDTD 耗时 / 预测耗时 |
|---|---:|---:|
| 3D Yee FDTD | 8.562 s | 1× |
| H9 | 11.50 ms | 744× |
| H10 | 2.885 ms | 2,968× |

网格 96 × 96 × 32，单元尺寸 1 × 1 × 1.524 mm。横向每侧留 16 格，上下各留 15 格，8 层吸收边界，推进 8,000 时间步，每 8 步采样。FDTD 计时含进程启动、管道传输、时域推进、频谱提取与远场投影。排除模型导入、离线搜索和磁盘读写。一次 FDTD 可提取多个频率，本次只比较 5 GHz 输出。

[另一轮 128 块计时](results/antenna/timings.json)随机交错测试 5 轮，H9、优化 H10 与五步版的中位数分别为 23.51、7.75 和 7.79 ms。这组耗时与视频的 16 块配对加速比分开报告。

## 复现实验

在仓库根目录运行以下命令，逐板对照 128 块的归档指标，核对两套 CSV 序列，并比较紧凑版、可读版与优化版。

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

- [影片与配套程序](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v2.0.0)包含可独立复算的双阶段示例。[H10_5GHz.zip](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/download/v2.0.0/H10_5GHz.zip) 包括归档预测、检查与计时脚本。解压到新目录，运行 `python -B verify.py`、`python -B audit.py`，可选 `python -B benchmark.py`。
- [H10_search.zip](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/download/v2.0.0/H10_search.zip) 包含开发场与训练电流。解压至另一个空目录，运行 `python -B feed5_07/replay.py`。该脚本从归档训练数据开始重做搜索，发布包未包含平台专用的 FDTD 可执行程序。
- [原 H9 研究页](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/h9.html?lang=zh) · [早期宽带实验](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/wideband.html?lang=zh) · [Poisson 并列案例](POISSON.zh-CN.md)
