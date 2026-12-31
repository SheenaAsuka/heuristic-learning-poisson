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

## 运行示例

安装 Python 和 NumPy 后，在仓库根目录执行以下命令。

```bash
python examples/demo.py
python docs/patch/model/verify_h9.py
```

可直接阅读 [7 参数版本](src/p403.py)、[49 参数版本](src/explicit49.py) 和 [H9 可编辑源码](docs/patch/model/h9_source.py)。[Poisson 研究说明](POISSON.zh-CN.md) 收录了 Jiayi Weng 的启发式学习工作和相关参考文献。

## 致谢

感谢 Tao Shan 等人关于 Poisson 方程快速求解的相关工作。
