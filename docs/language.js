(() => {
const query=new URLSearchParams(location.search);
let lang=query.get('lang');
try {
 if(!['zh','en'].includes(lang)) lang=sessionStorage.getItem('hl-language');
 sessionStorage.setItem('hl-language',lang==='zh'?'zh':'en');
} catch {}
const zh=lang==='zh';
const home=document.getElementById('languages');
const patch=!!document.querySelector('.bar .out');
document.documentElement.lang=zh?'zh-CN':'en';
const style=document.createElement('style');
style.textContent=' .hl-switch{display:inline-flex;align-items:center;background:#eaf1f3;border-radius:7px;padding:3px;gap:1px}.hl-switch a{display:block;font:600 13px/1.4 system-ui;color:#244253!important;padding:5px 9px;border-radius:5px;white-space:nowrap}.hl-switch a[aria-current]{background:white;box-shadow:0 1px 4px #18374420;color:#066f65!important}.hl-tools{display:flex;align-items:center;justify-content:space-between;padding:7px 4%;font:600 14px system-ui;background:white;border-bottom:1px solid #dde6e8}.hl-tools>a{color:#076c64}.bar{flex-wrap:wrap;height:auto;min-height:70px;padding-block:9px}.bar nav{flex-wrap:wrap;gap:12px}.bar .out{gap:8px}.bar .out a{font-size:13px}.plots .stats{padding-left:14px}html[lang=en] .selection label{flex-wrap:wrap}html[lang=en] .selection select{max-width:160px}html[lang=en] .toolbar{flex-wrap:wrap}html[lang=en] .switch button{padding-inline:10px}html[lang=en] .chapter{height:auto;min-height:46px}html[lang=en] .pages{flex-wrap:wrap} @media(max-width:760px){.bar nav{gap:6px;font-size:12px}.hl-switch a{padding-inline:6px}.plots .stats{padding:10px 0}.plots .stats dl{grid-template-columns:1.6fr 1fr}html[lang=en] .selection select{max-width:132px}html[lang=en] .switch button{font-size:12px;padding-inline:3px}.bar .out{flex-wrap:wrap}.bar .brand{font-size:15px}}';
document.head.append(style);
const sw=home||document.createElement('div');
sw.className='hl-switch';
for (const [code,name] of [['en','EN'],['zh','中文']]){
 const a=document.createElement('a');a.textContent=name;a.lang=code;
 function update(){const u=new URL(location.href);u.searchParams.set('lang',code);a.href=u}
 update();a.addEventListener('click',update);
 if((code==='zh')===zh)a.setAttribute('aria-current','true');
 sw.append(a)
}
if(home){
 if(zh){
  document.title='Heuristic Learning 在电磁场中的应用';
  for(const el of document.querySelectorAll('[data-zh]'))el.textContent=el.dataset.zh;
  const paper=document.querySelector('[data-paper]');paper.href=paper.href.replace('POISSON.md','POISSON.zh-CN.md');
  for(const [i,v] of ['介质与参考电势','U 形贴片与功率方向图'].entries())document.images[i].alt=v
 }
} else {
 const tools=document.createElement('div');tools.className='hl-tools';
 const link=document.createElement('a');link.href=patch?'../':'./';link.textContent=zh?'← 两个应用案例':'← Both case studies';
 tools.append(link,sw);document.querySelector('header').before(tools);
 if(!zh){
  const study=document.querySelector('a[href*="POISSON.zh-CN.md"]');if(study)study.href=study.href.replace('POISSON.zh-CN.md','POISSON.md');
  const map={
  '字符，已折叠':'characters hidden',
  "5 GHz 贴片天线 · Heuristic Learning": "5 GHz patch antennas · Heuristic Learning",
  "对照 64 块贴片的 FDTD 与 H9 预测，查看复场、切面、对称电流、1,000 个参数与 NumPy 源码。": "Compare H9 and FDTD on 64 patches and inspect the parameters and code.",
  "Heuristic Learning 贴片天线首页": "Patch antenna study",
  "方向图": "Patterns",
  "计算方法": "Method",
  "参数": "Parameters",
  "源码": "Code",
  "盲测": "Tests",
  "从贴片形状到辐射方向图": "From patch geometry to radiation",
  "用 1,000 个实参数预测双极化复电场。选择一块贴片，对照 H9 与 FDTD 的结果。": "Predict both polarizations with 1,000 real parameters. Pick a patch to compare H9 and FDTD.",
  "查看源码": "View code",
  "下载复算包 ↓": "Download study ↓",
  "形状": "Shape",
  "样本": "Sample",
  "极坐标切面": "Polar cut",
  "三维方向图": "3D patterns",
  "电流分布": "Currents",
  "顶层金属": "Top metal",
  "贴片俯视图，中心馈点与切面线": "Patch, center feed and cut",
  "FDTD 参考": "FDTD",
  "H9 预测": "H9",
  "方位切面功率比较": "Power on the selected plane",
  "参考方向图或第一路电流": "Reference pattern or first current branch",
  "预测方向图或第二路电流": "Predicted pattern or second current branch",
  "全空间功率 RMSE": "Full-sphere power RMSE",
  "等价主瓣角误差": "Peak error¹",
  "复场相对 L2": "Relative field L2",
  "加权相位误差": "Phase error",
  "比较全部 64 块 →": "Compare 64 patches →",
  "切面 φ": "Cut φ",
  "−30 至 0 dB": "−30 to 0 dB",
  "方位": "Azimuth",
  "仰角": "Elevation",
  "链路电流代理量": "Link current proxy",
  "弱 → 强　·　各分支单独归一化，未标定 A/m": "Low → high · Each branch normalized separately, no A/m calibration",
  "图中展示离线计算的样本。滑动 φ 改变切面，整球误差保持不变。": "Change the cut without changing the full-sphere metrics.",
  "请启用 JavaScript 使用交互图。也可以直接下载复算包。": "Enable JavaScript or download the study.",
  "电流如何绕过贴片上的槽口？": "How does current travel around a slot?",
  "直线距离相同的两点，通往馈点的金属路径可能完全不同。H9 同时计算跨过缝隙与沿金属绕行的代价，再把满足馈点对称性的电流投影到远场。点击每一步可查看对应的 Python 代码。": "Two points equally far from the feed can have very different paths through metal. H9 weighs gap crossings and detours, then projects symmetry-compatible currents into the far field. Select a step to see its Python implementation.",
  "01　路径代价 ↘": "01　Path cost ↘",
  "从板心沿横、竖方向交替走至多四段。每经过 1 mm 非金属区域多计 256。用前缀和与前缀最小值求最低代价，扣除曼哈顿距离，再以 256 为除数拆出跨隙量 G 和绕行量 D。两路分别选用不同的衰减率。": "Alternate horizontal and vertical segments from the center, using at most four legs. Each millimeter outside metal adds 256 to the cost. Prefix sums and running minima find the cheapest route. Subtract Manhattan distance, then divide by 256 to separate gap cost G from detour D. Each branch uses its own attenuation rates.",
  "02　对称投影 ↘": "02　Symmetry projection ↘",
  "每路取 5 个方向，每个方向构造 10 个试探电势。S 包含所有保持贴片与馈点不变的网格对称操作。投影前后的能量比 ρ 决定各模态的耦合权重。沿镜轴反射时电流法向分量反号、切向保持，不取复共轭。": "Each branch uses ten trial potentials in each of five orientations. S contains the grid symmetries that preserve both feed and patch. The ratio of projected to original energy controls coupling. Reflection reverses the normal current component and preserves the tangential one, without complex conjugation.",
  "03　复共振与电流 ↘": "03　Resonance and current ↘",
  "振型差分乘相邻两点中较小的 w，得到链路上的电流形状。用电长度、损耗和馈电加载构造复响应 Lₙ。将模态电流按响应与馈电耦合加权求和。电流图显示两路各自的相对强度。": "Multiply a mode difference across a link by the smaller endpoint weight. Electrical length, loss and feed loading determine its complex response. Sum the mode currents weighted by response and coupling. The current maps show relative strength for each branch.",
  "04　合成双极化远场 ↘": "04　Far-field synthesis ↘",
  "用电流矩和径向行波构造特征，以 348 个复系数合成角向谐波，再做对称投影、方向功率修正和共用复增益校准。总功率除以整球峰值。共用增益会改变复场，但在峰值归一化后抵消。": "Current moments and radial traveling waves feed 348 complex coefficients that combine angular harmonics. Project the field onto its symmetries, correct directional power and apply a common complex gain. Normalizing total power by its peak cancels this gain.",
  "Astra 与启发式学习如何参与公式搜索？": "How did Astra and Heuristic Learning inform the search?",
  "沿用本项目中 Astra 参与的 Heuristic Learning 思路，先提出可执行的路径、相位和共振表达式，再用验证集比较替换一项公式后的效果。早期宽带候选来自 Carbon，后续实验收窄到 5 GHz 并加入馈点对称投影。现有实验记录可追溯候选与得分，无法逐式确认模型作者。": "Following the project’s Astra-assisted workflow, the search proposed executable expressions for paths, phases and resonances and compared variants on validation data. Carbon contributed early broadband candidates. Later experiments focused on 5 GHz and feed symmetry. The records track candidates and scores but cannot attribute every formula to a specific model.",
  "离线用 FDTD 作参考，以 L-BFGS-B 调参。271 块训练、64 块验证，验证排序共 444 条记录，含同一表达式的微调。排序综合考虑功率 RMSE、等价主瓣角误差、漏检率、复场误差和相位误差。冻结参数后另测 64 块。在线使用固定次求和与矩阵乘法，无矩阵分解、线性方程求解或迭代修正。": "Offline fitting used FDTD references and L-BFGS-B with 271 training and 64 validation patches. The 444 scored entries include calibration variants. After freezing the parameters, we tested 64 separate patches. Inference uses finite sums and matrix products without factorization, linear solves or iterative refinement.",
  "以验证集为例，只看功率会选中第 33 条记录 mix2_1，RMSE 为 0.110155，等价主瓣误差为 22.00°。最终采用的 mix0_1 得到 0.110187 和 19.57°，−3 dB 命中率也从 87.50% 提高至 89.06%。搜索时将两组候选参数按 0.67 和 0.33 混合，随后微调，推理只运行一套模型。": "The lowest validation power RMSE was 0.110155 for mix2_1 at rank 33, with 22.00° peak error. The selected mix0_1 scored 0.110187 and 19.57° and increased the −3 dB hit rate from 87.50% to 89.06%. The search mixed two sets of parameters with weights 0.67 and 0.33 before fine-tuning. Only one model runs at inference.",
  "综合损失 = 功率 RMSE + 0.00027 × 等价角误差 + 0.012 × 漏检率 + 0.015 ×（原始与对齐后的两项复场相对误差之和）+ 0.000062 × 相位误差。角度以度计。预测峰值落入参考方向图的 −3 dB 区域即为命中。": "Score = power RMSE + 0.00027 × symmetry-adjusted peak error + 0.012 × miss rate + 0.015 × (raw + aligned relative field errors) + 0.000062 × phase error. Angles are in degrees. A hit means the predicted peak lies in the reference −3 dB region.",
  "下载 444 条验证评分 ↓": "Download 444 scores ↓",
  "查看早期 1–9 GHz 交互实验 · Carbon 474 与边缘行波 495 ↗": "Early 1–9 GHz study · Carbon 474 and Edge 495 ↗",
  "1,000 个实参数在哪里？": "Where are the 1,000 real parameters?",
  "下载全部参数 CSV ↓": "Download parameter CSV ↓",
  "993 个双精度实数存入数组 V，另外 7 个直接写进公式。按原研究口径计入显式配置，复数的实部与虚部分别计数。点选分组查看用途，输入名称或编号可跨组检索。": "V stores 993 doubles. Seven constants appear directly in formulas. The count includes explicit configurations and counts the real and imaginary parts separately. Choose a group or search across groups by name or index.",
  "参数组": "Parameter group",
  "查找名称或编号，如 beta、975": "Name or index, e.g. beta or 975",
  "检索全部参数": "Search all parameters",
  "编号": "Index",
  "参数名": "Parameter",
  "数值 · float64": "Value · float64",
  "用途": "Role",
  "上一页": "Previous",
  "下一页": "Next",
  "可编辑的单文件推理程序": "Editable single-file inference",
  "下载 h9_source.py ↓": "Download h9_source.py ↓",
  "15,286 字节，含全部参数。安装 NumPy 后，在下拉框中选择「调用示例」，将示例与源码放在同一目录运行。参数表供查阅，编辑 CSV 不会改变内嵌权重。": "15,286 bytes including weights. Install NumPy, select the example and run it next to the source file. Editing the CSV does not change the embedded weights.",
  "代码位置": "Code section",
  "调用示例": "Example",
  "完整源码 · 164 行": "Full source · 164 lines",
  "路径代价": "Path cost",
  "电流与共振": "Current and resonance",
  "径向行波": "Radial waves",
  "双极化合成": "Field synthesis",
  "展开权重": "Show weights",
  "复制示例": "Copy example",
  "Python 源码": "Python source",
  "输入筛选、坐标与输出约定": "Geometry, coordinates and outputs",
  "使用 64 × 64 mm 有限 PEC 地板、厚 1.524 mm 的 RO4003C（εᵣ = 3.55，tanδ = 0.0027）及顶层 PEC。中心采用 50 Ω 集总竖直电场源，无实体同轴、过孔或地板开口。每个像素 1 mm，输入 m[y,x]，1 表示金属。中心 4 × 4 全为金属，完整图形关于过馈点的水平、竖直、对角轴镜像对称，或绕馈点旋转 90°、180° 后重合。": "The 64 × 64 mm stack has a finite PEC ground, 1.524 mm RO4003C substrate (εᵣ = 3.55, tanδ = 0.0027) and PEC patch. A centered 50 Ω lumped vertical source drives it without a coaxial structure, vias or ground slots. Each pixel in m[y,x] spans 1 mm. The central 4 × 4 pixels must be metal. The entire pattern must preserve a horizontal, vertical or diagonal mirror through the feed, or a 90° or 180° rotation.",
  "数据集限制金属四连通区域最多 6 个，非馈电且面积不超过 16 mm² 的小岛最多 3 个。排除周长面积比超过 0.70 mm⁻¹，或超过 0.55 mm⁻¹ 且经 3 × 3 开运算后损失面积超过 20% 的图形。单文件只检查尺寸、二值、中心金属和对称性，使用前请自行筛除细碎形状。": "The dataset allows up to six four-connected metal regions and three unfed islands of at most 16 mm² each. Exclude perimeter-to-area ratios above 0.70 mm⁻¹, or above 0.55 mm⁻¹ if a 3 × 3 opening removes more than 20% of the area. The standalone file checks only shape, binary values, center metal and symmetry.",
  "输出 Eθ、Eφ、P 均为 19 × 24。θ 从正 z 轴起，0° 至 180°，步长 10°。φ 从正 x 轴起，0° 至 345°，步长 15°。远场取地板中心为原点，时间因子 exp(+jωt)，去除传播项并按开路源电压归一。归一化功率不提供绝对增益、效率或阻抗。": "Each of Eθ, Eφ and P has shape 19 × 24. θ runs from +z through 0° to 180° in 10° steps. φ starts at +x and runs from 0° to 345° in 15° steps. The field uses the ground center, exp(+jωt), propagation removed and open-circuit source voltage normalization. Power does not give absolute gain, efficiency or impedance.",
  "64 块盲测贴片": "64 held-out patches",
  "下载逐板结果 CSV ↓": "Download test CSV ↓",
  "16 类形状，每类 4 块。每块板分别对参考与预测总功率做峰值归一化，以 sin θ 加权计算整球 RMSE，再对 64 块板取均值。下图按误差从小到大排列，点击任一柱查看对应贴片。": "Four patches in each of 16 families. Normalize each predicted and reference pattern by its own peak, compute the sin θ weighted RMSE over the sphere, then average across patches. Select any bar to inspect its patch.",
  "平均功率 RMSE": "Mean power RMSE",
  "RMSE 低于 0.1": "RMSE below 0.1",
  "按误差排序的盲测样本": "Test patches sorted by error",
  "虚线为 0.1": "Dashed line at 0.1",
  "等价角误差取预测主瓣与参考主瓣各对称等价方向的最小夹角。仅比较数组中第一个峰值时为 50.50°。功率修正将平均 RMSE 从 0.12298 降到 0.11215，仍高于 0.1。未对齐的复场相对 L2 为 0.77823，不能仅凭功率曲线接近就判断相位准确。": "¹ Peak error uses the nearest symmetry-equivalent reference peak. Comparing only the first maxima gives 50.50°. Power correction reduces mean RMSE from 0.12298 to 0.11215, still above 0.1. Unaligned relative field L2 is 0.77823. Close power curves can hide substantial phase error.",
  "参考来自本项目的 FDTD，基板厚度方向仅一个网格，尚无独立细网格或实测验证。网页使用离线结果，绘图做了量化与插值，统计使用原始精度。复算包提供独立参考场、掩膜、逐项参数、预测代码与验证脚本。": "The FDTD reference has one cell through the substrate and lacks independent fine-grid or measurement validation. Plots interpolate and quantize offline results. Metrics use full precision. The download contains reference fields, masks, parameters, inference code and verification.",
  "核验脚本 ↗": "Verification script ↗",
  "早期宽带实验 ↗": "Broadband archive ↗",
  "回到顶部 ↑": "Back to top ↑",
  "早期宽带实验 · Heuristic Learning": "Broadband archive · Heuristic Learning",
  "对照 Carbon 474 与边缘行波 495 在 1–9 GHz 的功率方向图。": "Compare Carbon 474 and Edge 495 from 1 to 9 GHz.",
  "早期宽带方向图实验": "Broadband radiation patterns",
  "对照早期 32 块贴片的 FDTD、Carbon 474 和边缘行波 495。两种模型分别有 474 和 495 个实参数。这组样本、模型与频率范围均独立于 H9 单频盲测，误差不能直接横向比较。": "Explore 32 earlier patches with FDTD and two models using 474 and 495 real parameters. The samples, models and frequencies differ from the single-frequency H9 test. Their errors are not directly comparable.",
  "返回 H9 单频实验 →": "Back to H9 →",
  "顶层金属掩膜，正 y 轴朝上": "Top metal, +y up",
  "全空间总功率方向图": "Full-sphere power",
  "逐频峰值归一化 · 半径按 −20 至 0 dB 映射": "Peak normalized at each frequency · Radius from −20 to 0 dB",
  "贴片与样本编号": "Patch and sample",
  "频率": "Frequency",
  "离线全波仿真方向图": "Offline full-wave pattern",
  "θ 步长 10° · φ 步长 15°": "10° θ steps · 15° φ steps",
  "Carbon 谐振模型方向图": "Carbon resonance model",
  "边缘行波 · 495": "Edge wave · 495",
  "边缘行波模型方向图": "Edge traveling-wave model",
  "视角方位": "Azimuth",
  "视角仰角": "Elevation",
  "← H9 贴片天线": "← H9 antennas",
  "Poisson 演示": "Poisson demo",
  "Heuristic Learning · 二维 Poisson 方程": "Heuristic Learning · 2D Poisson equation",
  "64 × 64 静电场实验。观看 7 参数与 49 参数两种 Heuristic Learning 求解方法及 10,000 例对照测试。": "Two electrostatic solvers tested on 10,000 cases.",
  "下载": "Download",
  "视频": " video",
  "二维 Poisson 方程的两种启发式解法": "Two heuristic solvers for the 2D Poisson equation",
  "64 × 64　/　1080p　/　中文字幕　/　01:56": "64 × 64　/　1080p　/　Chinese captions　/　01:56",
  "Heuristic Learning 视频播放器": "Heuristic Learning video player",
  "播放视频": "Play video",
  "暂时无法播放。": "Video unavailable. ",
  "下载原版 MP4": "Download original MP4",
  "播放进度": "Seek",
  "播放 (K)": "Play (K)",
  "播放": "Play",
  "静音 (M)": "Mute (M)",
  "静音": "Mute",
  "音量": "Volume",
  "播放速度": "Playback speed",
  "倍速": "Speed",
  "下载视频": "Download video",
  "下载 MP4": "Download MP4",
  "全屏": "Full screen",
  "全屏 (F)": "Full screen (F)",
  "章节导航": "Chapter navigation",
  "视频章节": "Chapters",
  "问题与输入": "Problem and inputs",
  "7 参数与带状矩阵分解": "7 parameters with banded factorization",
  "49 参数与固定格林算子": "49 parameters with a fixed Green operator",
  "参数与核心代码": "Parameters and core code",
  "消融实验": "Ablation studies",
  "电场误差与速度对比": "Field error and speed",
  "高反差介质压力测试": "High-contrast stress test",
  "实验说明": "Study notes",
  "配套源码": "Source code",
  "5 GHz 贴片天线": "5 GHz patch antennas",
  "10,000 个测试样本　·　单线程 CPU": "10,000 test cases · Single-thread CPU",
  "下载原版 MP4（40.7 MB）": "Download MP4 (40.7 MB)",
  "虚线箭头表示切面方位。极图右半侧取 φ，左半侧取反方向。旋转切面不改变整球指标。": "The arrow marks the cut. The right half uses φ and the left half uses the opposite azimuth. Rotating the cut leaves full-sphere metrics unchanged.",
  "电流分支 ": "Branch ",
  "两图共用观察角。半径与颜色随功率从 −20 dB 到 0 dB 增大。每个方向图各自按整球峰值归一化。": "Both patterns share a viewing angle. Radius and color encode −20 to 0 dB, normalized to each pattern’s own peak.",
  "每个像素取相邻链路复电流模平方之和的平方根。颜色表示相对强度，两个分支的颜色不能直接比较绝对大小。": "Each pixel shows the root sum of squared adjacent link magnitudes. Branches have separate scales.",
  "路径与通道": "Paths",
  "每路 10 项。β 控制跨隙衰减，η 控制绕行代价。路径段数 4 和额外变形 0 已固定到实现，保留原始配置计数。": "Ten entries per branch. β penalizes gaps and η penalizes detours. The four legs and zero extra warp are fixed in the code.",
  "复共振": "Resonance",
  "每路 36 项，用形状描述量修正模态失谐、阻尼、耦合和加载相位。": "36 entries per branch adjust modal detuning, damping, coupling and load phase.",
  "复场合成": "Field synthesis",
  "按特征块、输入和角向基排列。相邻两项构成复系数的实部与虚部，共 348 对。": "Feature block, input and angular basis. Adjacent real and imaginary parts form 348 complex pairs.",
  "功率校准": "Power correction",
  "6 个余弦阶次乘 31 个方向与形状特征，修正相对功率。特征次序见源码的 broadcast_arrays。": "Six cosine orders and 31 features. See broadcast_arrays for their order.",
  "倾斜与平滑": "Tilt and smoothing",
  "倾斜项改变极角包络，平滑常数保护低功率方向的校正分母。": "Tilt changes the angular envelope. Smoothing protects the low-power denominator.",
  "复增益": "Complex gain",
  "8 个复数权重把板形、端口响应及电平映射到双极化共用的幅度和相位。": "Eight complex weights map geometry, port response and level to a shared magnitude and phase.",
  "电平": "Level",
  "将复场的均方根电平转为加载特征。": "Converts RMS field level to a loading feature.",
  "沿 64 个方位采样。归一化指数 0.75 与平方根指数合并成源码里的 0.375。": "64 azimuths. The exponent 0.75 combines with 0.5 to give 0.375.",
  "角向包络": "Angular envelope",
  "谐波基乘以 exp[0.77(cos θ − 0.6)]。": "Harmonic basis scaled by exp[0.77(cos θ − 0.6)].",
  "通道积分宽度": "Integration width",
  "直线路径阻挡": "Line barrier",
  "跨隙衰减": "Gap attenuation",
  "绕行衰减": "Detour attenuation",
  "通道宽度指数": "Width exponent",
  "边缘权重": "Edge weight",
  "槽口权重": "Slot weight",
  "固定路径段数": "Fixed legs",
  "对称参与指数": "Symmetry exponent",
  "额外变形关闭": "Warp disabled",
  "等效折射率": "Effective index",
  "邻角修正": "Neighbor correction",
  "行波衰减": "Wave attenuation",
  "射线跨隙衰减": "Ray gap loss",
  "反向波耦合": "Reverse coupling",
  "归一化指数": "Normalization exponent",
  "极角倾斜": "Polar tilt",
  "低功率平滑": "Power smoothing",
  "电平尺度": "Level scale",
  "波数斜率": "Wavenumber slope",
  "几何密度斜率": "Density slope",
  "加载幅度对数": "Log load",
  "加载相位": "Load phase",
  "共振频率修正": "Frequency correction",
  "损耗修正": "Loss correction",
  "耦合修正": "Coupling correction",
  "余弦阶次 × 特征": "Order × feature",
  "场系数": "Field weight",
  "实部": " · real",
  "虚部": " · imaginary",
  " 项": " entries",
  "跨组搜索 · 清空搜索框即可回到分组。": "All groups · Clear search to return.",
  "公式常数": "Formula constants",
  "对应代码 ↘": "See code ↘",
  "未找到匹配参数": "No matches",
  "收起权重": "Hide weights",
  "复制完整源码": "Copy full source",
  "… 8,802 字符，已折叠 …": "… 8,802 characters hidden …",
  "已复制": "Copied",
  "请下载源码或手动复制": "Download or copy manually",
  "部分数据未能加载，请刷新页面或下载复算包。": "Some data could not load. Reload or download the study.",
  "矩形": "Rectangle",
  "椭圆": "Ellipse",
  "三角形": "Triangle",
  "U 形": "U shape",
  "E 形": "E shape",
  "H 形": "H shape",
  "十字形": "Cross",
  "双槽": "Double slot",
  "Z 形": "Z shape",
  "开口环": "Split ring",
  "四臂旋转": "Four-arm",
  "蝶形": "Bow tie",
  "寄生阵列": "Parasitic array",
  "切角矩形": "Clipped corners",
  "镜像拼块": "Mirror blocks",
  "旋转拼块": "Rotated blocks",
  "锥形与三角": "Taper and triangle",
  "E 形及交指槽": "E and interdigitated slots",
  "弯折慢波线": "Meander line",
  "螺旋": "Spiral",
  "多尺度开孔": "Multiscale slots",
  "非凸轮廓": "Nonconvex",
  "功率 RMSE": "Power RMSE",
  "暂停": "Pause",
  "取消静音": "Unmute",
  "退出全屏": "Exit full screen"
};
  const tokens=Object.keys(map).sort((a,b)=>b.length-a.length);
  function convert(s){
   if(!/[一-鿿]/.test(s))return s;
   if(map[s.trim()])return s.replace(s.trim(),map[s.trim()]);
   for(const key of tokens)if(s.includes(key))s=s.replaceAll(key,map[key]);
   return s
  }
  const attrs=['title','aria-label','placeholder','content','aria-valuetext'];
  function translate(node){
   if(node.nodeType===3){
    const text=convert(node.data);if(text!==node.data)node.data=text;
   }else if(node.nodeType===1&&!node.matches('script,style,.hl-tools')){
    for(const att of attrs)if(node.hasAttribute(att)){
     const old=node.getAttribute(att),v=convert(old);if(v!==old)node.setAttribute(att,v)
    }
    for(const c of node.childNodes)translate(c)
   }
  }
  translate(document.documentElement);
  new MutationObserver(changes=>{
   for(const m of changes){
    if(m.type==='childList'){for(const c of m.addedNodes)translate(c)}
    else translate(m.target)
   }
  }).observe(document.body,{childList:true,characterData:true,subtree:true,attributes:true,attributeFilter:attrs})
 }
}
for(const a of document.querySelectorAll('a[href]')){
 if(a.origin!==location.origin||a.getAttribute('href').startsWith('#')||a.closest('.hl-switch')||!/(\/|\.html)$/.test(a.pathname))continue;
 const u=new URL(a.href);u.searchParams.set('lang',zh?'zh':'en');a.href=u
}
})();
