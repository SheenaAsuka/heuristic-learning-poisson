# H9 · 5 GHz 贴片天线

[交互研究页](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/) · [早期宽带实验](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/wideband.html)

## 用一块板运行预测

安装 NumPy，在本目录执行 Python。只做预测时仅需 `h9_source.py`。研究环境为小端 Python 3.14.1、NumPy 2.3.5。双精度内嵌权重按小端存储。

```python
import numpy as np
from h9_source import predict, current

m = np.zeros((64,64), np.uint8)
m[16:48,12:52] = 1
Et, Ep, P = predict(m)
Jx, Jy = current(m, branch=0)
print(Et.shape, Ep.shape, P.max())
```

固定 64 × 64 mm 的有限地、厚 1.524 mm 的 RO4003C 和 50 Ω 中心集总馈电。无过孔。1 表示顶层金属，m[y,x] 每像素 1 mm。中心 4 × 4 必须为金属。贴片整体关于过馈点的水平、竖直或对角线镜像对称，或绕馈点旋转 90°、180° 重合。采用训练时的形状筛选，避免细碎的金属图案。源码只检查基础尺寸、二值、馈点与对称性。具体筛选阈值见研究页。

Et、Ep 为复场，P 为功率除以整球峰值，均为 19 × 24。θ 为 0° 至 180°，步长 10°。φ 为 0° 至 345°，步长 15°。约定 exp(+jωt)，原点在地板中心，去掉远场传播项后按开路源电压归一。plain=True 跳过方向功率校准。电流代理量有 branch=0 和 1 两路，未标定 A/m。

## 复算已冻结模型

```text
python -B verify_h9.py
```

- `audit_labels.npz` 保存 64 块盲测板的 m 和 FDTD 复场 reference。行号加 128 即样本编号。复场数组按样本、极化、θ、φ 排列。
- `test.csv` 为逐板结果，包含 H4、H5R、H7、H8、去功率修正的 H9（no_power）和最终 H9。脚本重新计算 H9 的功率 RMSE、未对齐复场相对 L2 和加权相位误差，按样本核对。
- `parameter_index.csv` 含 V 的 993 个值和 7 个公式常量，索引从零开始。编号 998 对应的 0.75 与 0.5 相乘后写成 0.375。索引 7、9、17、19 是已经代入固定公式的配置。修改 CSV 不会修改模型。
- `validation.csv` 来自冻结前的 444 条验证评分记录，同一候选名可以有多个校准版本。rank 是记录序号，越靠前综合损失越小。训练与验证分别为 271 和 64 块。综合损失按功率 RMSE + 0.00027 × 等价角误差 + 0.012 × (1 − 3 dB 命中率) + 0.015 × (原始复场相对 L2 + 单复增益对齐后误差) + 0.000062 × 加权相位误差计算，角度用度。等价角误差以保持馈点和掩膜不变的对称群为准。
- `h9_source.py` 是 15,286 字节的可编辑推理文件。8 位压缩表示仅用于无损存储权重。计算为 float64 和 complex128。在线没有迭代求解或矩阵分解，仍使用矩阵乘法、累计和与固定阶数的求和。

64 块板的平均归一化功率 RMSE 为 0.11214512，31 块低于 0.1。复场相对 L2 为 0.77822888，参考功率与立体角加权的相位误差为 38.42635°。基板厚度方向的 FDTD 仅使用一个网格，尚缺少独立细网格验证和实测对照。该包供复算预测和误差，未包含全波求解器或训练程序。
