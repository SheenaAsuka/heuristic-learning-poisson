# Heuristic Learning 在电磁场中的应用

[中文网站](https://sheenaasuka.github.io/heuristic-learning-poisson/?lang=zh) · [English README](README.md) · [English website](https://sheenaasuka.github.io/heuristic-learning-poisson/?lang=en)

一段短程序能描述多少电磁场计算过程？两个案例都用**启发式学习（Heuristic Learning）**搜索方程、算子和系数，最后得到可逐行检查、从几何直接计算场量的 Python 程序。

| | [01 · 二维 Poisson 方程](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) | [02 · 贴片天线辐射方向图](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh) |
|---|---|---|
| | [![介质与电势](docs/electro.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) | [![U 形贴片与 Stage 2 方向图](docs/patch/engine/cover.png)](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#lab) |
| 问题 | 介质分布与点源 → 电势、电场 | 金属掩膜 → 5 GHz 双极化复场 Eθ、Eφ 与归一化总功率 |
| 评测 | 10,000 例 · 平均相对电场误差 | 16 个形状族共 128 块 · 平均归一化功率 RMSE |
| **Stage 1** | [带状矩阵分解](src/p403.py) · 7 个参数 · **0.00139%** | [两路电流近似](src/antenna/stage1.py) · 1,000 个实数 · **0.11592** |
| **Stage 2** | [一次固定格林算子](src/explicit49.py) · 49 个参数 · **1.73728%** | [学习边界算子](src/antenna/stage2.py) · 346 个实数与 144 个编号 · **0.02490** |
| 观看 | [Poisson 视频 · 1:56](https://sheenaasuka.github.io/heuristic-learning-poisson/poisson.html?lang=zh) | [天线视频 · 1:56](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#video) |
| 研究 | [理论与实验](POISSON.zh-CN.md) · [参数](src/parameters.json) · [复现](examples/demo.py) | [理论与实验](ANTENNA.zh-CN.md) · [交互比较](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#lab) · [紧凑源码](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#source) · [参数](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh#params) |

两列的物理量与误差单位不同，**请在同一列内比较两个阶段**。Poisson 的 Stage 2 用部分精度换取免矩阵分解。天线的 Stage 2 允许两次直接求解，默认零次残差迭代。

## 启发式学习找到了什么？

- **静电场**。少量局部规则可以修正带状求解结果，也可在一次固定格林算子作用前后修正源和场。[查看两套公式与消融实验](POISSON.zh-CN.md)。
- **天线辐射**。Stage 1 把绕行与跨隙转化为两路经过对称投影的面电流近似。Stage 2 求解金属下方的波传播，学习轮廓对内部的负载，再以 144 条选定连接将空间矩映射到远场。128 块贴片中，Stage 2 有 127 块功率 RMSE 小于 0.1。[查看两阶段推导](ANTENNA.zh-CN.md)，或[检查误差最大的 E 形贴片](https://sheenaasuka.github.io/heuristic-learning-poisson/patch/?lang=zh&board=148&view=0#lab)。

天线结果衡量对固定堆叠、中心馈电、对称贴片的离散 FDTD 参考解的拟合。基板厚度方向仅一格。在单独的 [16 块同板计时](results/antenna/serial16.json)中，FDTD、H9 和优化 H10 的中位耗时分别为 8.562 秒、11.50 毫秒和 2.885 毫秒。[计时条件与局限](ANTENNA.zh-CN.md#timing)

## 复现

```bash
python -m pip install -r requirements.txt
python -B examples/demo.py
python -B examples/antenna_demo.py
```

[Poisson 发布包](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v1.0.0) · [天线视频、源码、评测与搜索复现包](https://github.com/SheenaAsuka/heuristic-learning-poisson/releases/tag/v2.0.0)

本工作参考 Jiayi Weng 的[紧凑程序演示](https://x.com/Trinkle23897/status/2137789994047852852)与[方法说明](https://trinkle23897.github.io/beating-neural-nets/)，通过数值反馈修改可执行程序，筛选表达式并离线拟合。发布的预测器推理时无需语言模型。

## 致谢

感谢 Tao Shan 等人关于 Poisson 方程快速求解的相关工作。
