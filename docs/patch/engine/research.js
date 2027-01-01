(() => {
'use strict';
const {$,all,t,zh,mesh,sphere,get,git}=HL;
const chapters=[[0,"Task & geometry","问题与几何"],[11.5,"Heuristic Learning","启发式搜索"],[17.5,"01 · Current paths","01 · 电流路径"],[29.5,"01 · Python","01 · 核心代码"],[36.5,"01 · 1,000 scalars","01 · 1,000 个实数"],[44.5,"02 · Boundary physics","02 · 边界耦合"],[57.5,"02 · Python","02 · 核心代码"],[64.5,"02 · 490 entries","02 · 490 个学习项"],[70.5,"Patterns & cuts","方向图与切面"],[92,"128-patch results","128 块贴片结果"],[99,"FDTD settings","FDTD 设置"],[105,"Paired timing","配对计时"]];
const film=$('video'),clock=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(Math.floor(s%60)).padStart(2,'0')+(s%1?'.5':'');
if(film.textTracks[0])film.textTracks[0].mode=zh?'disabled':'showing';
$('#speed').innerHTML=`<span>${t('Speed','倍速')}</span>${[.5,1,1.25,1.5,2].map(s=>`<button data-rate="${s}" aria-pressed="${s===1}">${s}×</button>`).join('')}`;
all('[data-rate]').forEach(b=>b.onclick=()=>film.playbackRate=+b.dataset.rate);
film.onratechange=()=>all('[data-rate]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.rate===film.playbackRate));
$('#chapters').innerHTML=chapters.map(([s,a,b])=>`<button data-time="${s}"><time>${clock(s)}</time>${t(a,b)}</button>`).join('');
all('[data-time]').forEach(b=>b.onclick=()=>{film.currentTime=+b.dataset.time;film.play().catch(()=>{})});
function active(){all('[data-time]').forEach((b,i)=>b.setAttribute('aria-pressed',film.currentTime>=+b.dataset.time&&film.currentTime<(chapters[i+1]?.[0]??120)))}
film.ontimeupdate=active;active();

const tabs=()=>`<div class="group stages"><button data-stage="1">Stage 1 · H9</button><button data-stage="2">Stage 2 · H10</button></div>`;
const h=(a,b)=>`<h3>${t(a,b)}</h3>`,p=(a,b)=>`<p>${t(a,b)}</p>`,math=x=>`<div class="math">${x}</div>`;
let stage=new URL(location).searchParams.get('stage')==='1'?1:2;
const theory1=()=>`<div class="narrative">
<div>${h('1 · Separate crossing a gap from going around it','1 · 把跨隙与绕行分开')}
${p('Two pixels may be the same distance from the feed but lie on opposite sides of a slot. H9 searches paths of at most four alternating horizontal and vertical segments. Metal costs 1 per pixel and air costs 257. Subtract the shortest Manhattan distance and separate the remaining cost into quotient G and remainder D.','到馈点直线距离相同的两个像素，可能分居槽口两侧。H9 搜索至多四段横竖交替路径。金属上每像素代价为 1，金属外为 257。扣除曼哈顿距离后，取商 G 与余数 D。')}
${math('A = C<sub>min</sub> − |x| − |y|　　G = ⌊A / 256⌋　　D = A − 256G<br>w<sub>b</sub> = M exp(−β<sub>b</sub>G − η<sub>b</sub>D)')}
${p('Branch 0 uses (β, η) = (3, 0.002). Branch 1 uses (2, 0.010). Branch 0 suppresses gap crossings more strongly. Branch 1 is more sensitive to extra travel. Move the sliders to compare the weight of a metal pixel.','分支 0 取 (β, η) = (3, 0.002)，分支 1 取 (2, 0.010)。分支 0 更强地抑制跨隙，分支 1 对绕行更敏感。拖动滑块对比同一金属像素的传播权重。')}
<div class="experiment"><label>G <input id="gap" type="range" min="0" max="3" value="1"><output></output></label><label>D <input id="detour" type="range" min="0" max="80" value="20"><output></output></label><div id="weights"></div></div></div>
<div>${h('2 · Project the potential before taking differences','2 · 先投影电势，再计算电流')}
${p('Each branch tests ten potential modes in each of five orientations. Local metal width stretches their coordinates. After smoothing across barriers, average each mode over all grid symmetries that preserve the mask and feed. A mirror reverses the normal current and preserves the tangential current.','每路在五个方向上各取十个试探电势，用金属通道宽度伸缩坐标。按阻挡程度平滑后，对保持馈点和掩膜不变的网格变换取平均。镜像使法向电流反号，切向电流同相。')}
${math('u = mean<sub>g ∈ S</sub> ψ(g⁻¹r)<br>j<sub>ij</sub> = min(w<sub>i</sub>, w<sub>j</sub>) [u(j) − u(i)]<br>J<sup>(b)</sup> = Q<sub>b</sub> Σ<sub>n</sub> y<sub>n</sub> h<sub>n</sub> j<sub>n</sub> / [E<sub>n</sub> (t<sub>n</sub> − 1 + i z<sub>n</sub>)]')}
${p('The smaller endpoint weight makes a link vanish across an air cell. The center coupling h, modal energy E, detuning t − 1, damping z and shared feed loading Q set the complex response. Each branch estimates both Jx and Jy on the same conductor. Their units are uncalibrated.','端点权重取小值，空气处就没有导电链路。中心耦合 h、能量 E、失谐 t − 1、阻尼 z 与公共馈电加载 Q 决定复响应。两路各自估计同一金属面的 Jx 与 Jy，幅值未经 A/m 标定。')}</div>
<div>${h('3 · Combine moments and radial waves','3 · 组合电流矩与径向行波')}
${p('F projects each mode onto 17 spatial moments before summation. predict_r samples 64 rays at 44 radii, applying delay and attenuation along each ray. synthesize mixes the resulting features with 348 complex coefficients, projects the two polarizations onto the actual symmetries and corrects power and common gain. No factorization or iterative solve is used.','F 在求和前把模态投影到 17 个空间矩。predict_r 在 64 条射线上采样 44 个半径，并计算相位延迟和衰减。synthesize 用 348 个复系数组合特征，按实际对称群投影双极化场，再修正功率与公共增益。在线无矩阵分解或迭代求解。')}</div>
</div>`;
const theory2=()=>`<div class="narrative">
<div>${h('1 · Preserve propagation under the metal','1 · 保留金属覆盖区的波传播')}
${p('One cell spans the substrate thickness in this reference. A 64 × 64 metal mask defines 65 × 65 possible voltage nodes. Nodes touching four metal pixels are interior (I). Other covered nodes form the contour (Γ). Fold equivalent nodes under the actual feed-preserving symmetries.','本参考仿真在基板厚度方向只有一格。64 × 64 掩膜对应 65 × 65 个候选电压节点。四周全是金属的点属于内部 I，其余有效点构成轮廓 Γ。按实际过馈点对称性合并等价节点。')}
${math('K<sub>II</sub> [ X, u ] = [ K<sub>IΓ</sub>, f<sub>I</sub> ]<br>Z = K<sub>ΓΓ</sub> − K<sub>ΓI</sub> X　　b = −K<sub>ΓI</sub> u')}
${p('One banded solve handles every right-hand side. Its Schur complement Z transfers the effect of interior waves to the contour. A slot changes the allowed paths through the interior before any learned correction is applied.','一次带状求解同时处理所有右端项。Schur 补 Z 把内部波传播的影响转移到轮廓上。开槽改变内部的传播路径，这一步已经体现了几何效应。')}</div>
<div>${h('2 · Learn the open edge loading','2 · 学习开放轮廓的等效负载')}
${p('On each oriented edge P takes the mean endpoint voltage and D takes the tangential difference. The first two matrices model local loading and gradients. Additional terms depend on distance, outward normals and whether the edges face each other. A delayed kernel and gap terms couple separated pieces.','每条有向边上，P 取两端电压均值，D 取切向差。前两项表示局部负载与梯度。其余项使用距离、外法向与边缘相向关系，借助延迟核和跨槽项耦合彼此分离的金属。')}
${math('R₁ = −Re(μ) PᵀP　　R₂ = DᵀD<br>A = Z + Σ<sub>j=1…26</sub> c<sub>j</sub> R<sub>j</sub>　　Av = b<br>V<sub>I</sub> = u − Xv')}
${p('The complex symmetric boundary solve gives v. Interior voltage is reconstructed for the plots only. The predicted field needs just the contour. Use the U patch below to isolate the effect of the boundary terms without refitting the far-field coefficients.','复对称边界求解得到 v。只有绘图时才回代内部电压，预测远场只需轮廓量。下方固定 U 形板和远场权重，单独改变边界项。')}</div>
</div>
<div id="ablation" class="experiment"></div>
<div class="narrative"><div>${h('3 · From contour voltage to two complex polarizations','3 · 从轮廓电压得到双极化复场')}
${p('Represent each edge normal by n = nₓ + i nᵧ. Shift its midpoint outwards by δ = 1.0168 mm and divide by the 32 mm half-width. Powers of the resulting z and n, with radial decay, give spatial weights. Their real and imaginary parts separately project Pv or Dv, preserving the complex voltage phase.','把外法向写成 n = nₓ + i nᵧ。边中点向外移 δ = 1.0168 mm，再除以半板宽 32 mm。用复坐标 z 与 n 的幂次及径向衰减构造空间权重。分别用其实部、虚部投影 Pv 或 Dv，以保留电压的复相位。')}
${math('z = (x + iy + δn) / 32　　ρ = |z|²<br>F = exp(−0.7749 ρ) ρ<sup>q</sup> H(z,n)<br>E<sub>p</sub>(θ,φ) = Σ<sub>k,s</sub> W<sub>k</sub> Q<sub>LINK[k],s</sub> Ψ<sub>k,s,p</sub>(θ,φ)')}
${p('The selected 144 connections reuse 64 distinct moment pairs. Each integer ID specifies the input moment, angular group, column and parity. The 144 complex W values weight the connections. Both stages return the two fields and total power divided by the maximum over all directions.','144 条连接复用 64 个不同的空间矩对。每个编号指定输入矩、角向组、列和奇偶符号，144 个复权重 W 决定各连接的贡献。两阶段都输出双极化复场和按全球面峰值归一化的总功率。')}</div>
<div>${h('4 · What was actually learned?','4 · 启发式学习具体搜索了什么？')}
${p('The search used 160 patches with current records to fit boundary terms and 271 training patches to search radiation formulas. Four rounds evaluated 156 configurations. Greedy addition, deletion and swaps selected the links. On 64 validation patches, a fixed three-term baseline scored 0.09207. The final model scored 0.02508. The 128 test patches were reserved for evaluation.','先用 160 块带电流记录的贴片拟合边界项，再用 271 块训练板搜索辐射公式。四轮评估 156 组配置，通过贪心添加、回删和交换选连接。64 块验证板上，固定三项基线为 0.09207，最终模型为 0.02508。另有 128 块测试板用于评测。')}
${p('Default inference uses two direct solves with zero residual updates. An optional five-step correction reached 0.02493 on the pooled test set, compared with 0.02490 for the direct solve.','默认推理共两次直接求解，零次残差更新。可选五步修正的合并测试 RMSE 为 0.02493，直接解为 0.02490。')}</div></div>`;
function physics(){
 $('#physics').innerHTML=tabs()+(stage===1?theory1():theory2());
 if(stage===1){
  const update=()=>{
   const g=+$('#gap').value,d=+$('#detour').value;
   $('#gap').nextElementSibling.value=g;$('#detour').nextElementSibling.value=d;
   $('#weights').innerHTML=[[3,.002],[2,.010]].map(([b,e],i)=>{
    const w=Math.exp(-b*g-e*d);
    return `<div><b>w${i}</b><meter min="0" max="1" value="${w}"></meter><code>${w.toFixed(6)}</code></div>`;
   }).join('');
  };$('#gap').oninput=$('#detour').oninput=update;update();
  return;
 }
 HL.dataset.then(({rows,ab})=>{
  const box=$('#ablation');if(!box)return;
  box.innerHTML=`<div class="sectionhead"><b>${t('#131 · U patch · 160 contour nodes → 81 unknowns','#131 · U 形板 · 160 个轮廓节点 → 81 个未知量')}</b>
  <div class="group">${ab.map(({n},i)=>`<button data-ab="${i}">${n} ${t('terms','项')}</button>`).join('')}</div></div>
  <div class="abplots">${[t('H10 · |V|','H10 · |V|'),t('FDTD · reference','FDTD · 参考方向图'),t('H10 · prediction','H10 · 预测方向图')].map(s=>`<figure><figcaption>${s}</figcaption><canvas aria-label="${s}" role="img"></canvas></figure>`).join('')}</div>
  <p id="abscore"></p><small>${t('This one-board ablation keeps the radiation model fixed. The first two terms are local and gradient loading. Voltage magnitude uses its own peak and a square-root scale.','单板消融，辐射模型固定。前两项为局部与梯度负载。电压幅值按各自峰值归一化并开平方。')}</small>`;
  const cvs=all('#ablation canvas');
  const update=i=>{
   const r=ab[i];HL.mask(cvs[0],rows[3],HL.bin(r.map));
   cvs[2].width=cvs[2].height=460;sphere(cvs[2],mesh(r.power,4),34,23);
   $('#abscore').innerHTML=ab.map((a,j)=>`<span class="${i===j?'highlight':''}">${a.n} ${t('terms','项')} · ${a.err.toFixed(5)}</span>`).join(' → ');
   all('[data-ab]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.ab===i));
  };
  all('[data-ab]').forEach(b=>b.onclick=()=>update(+b.dataset.ab));update(2);
  HL.fields.then(F=>{
   const p=new Float64Array(456);
   for(let k=0;k<456;k++)for(let l=0;l<4;l++)p[k]+=F[3*3*1824+k*2+(l>>1)*912+l%2]**2;
   const peak=Math.max(...p);
   cvs[1].width=cvs[1].height=460;sphere(cvs[1],mesh(p.map(x=>x/peak),4),34,23);
  });
 });
}
const files=[1,2].map(n=>Promise.all([get('engine/x'+n+'.py','text'),get('engine/stage'+n+'.csv','text')]));
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
function program(code){
 const n=stage;
 const split=code.indexOf('\n\n'),before=code.indexOf(" b'"),after=code.indexOf(")),'u1'"),packed=code.slice(before,after).trimEnd();
 const head=code.slice(0,before),core=code.slice(after,split),rest=code.slice(split+2);
 const nbytes=new TextEncoder().encode(code).length;
 $('#program').innerHTML=tabs()+p('In the style of Jiayi Weng’s compact program, each file embeds the entire parameter sequence as Base85 text. Only the first two lines of the payload are shown initially. Copy or download includes all weights and numerical routines.','沿用 Jiayi Weng 原帖的紧凑写法，完整参数序列用 Base85 编码在单文件内。初始只显示编码的前两行。复制或下载均包含全部权重和数值函数。')+
 `<div class="post"><div class="sectionhead"><strong>predict(mask)　/　5 GHz</strong><span>Python · ${nbytes.toLocaleString('en-US')} B</span></div>
 <pre id="listing"><code><span>${esc(head)}</span><span id="short">${esc(packed.split('\n').slice(0,2).join('\n'))}</span><span id="long" hidden>${esc(packed)}</span>\n<button id="expand" aria-expanded="false"></button>\n<span>${esc(core.split('\n')[0])}\n</span><b>${esc(core.split('\n').slice(1).join('\n'))}</b></code></pre>
 <details><summary>${t('Numerical helper functions','展开全部数值函数')} · ${rest.trim().split('\n').length} ${t('lines','行')}</summary><pre><code>${esc(rest)}</code></pre></details>
 <div class="links"><button class="solid" id="copy">${t('Copy full program','复制完整程序')}</button><a href="engine/x${n}.py" download>x${n}.py ↓</a><a href="${git}/blob/main/src/antenna/stage${n}.py">${t('Readable Python','可读版源码')} ↗</a>
 ${n===2?`<a href="${git}/blob/main/src/antenna/stage2_fast.py">${t('Timed version','计时版本')} ↗</a>`:''}</div></div>
 <div class="explain">${n===1?p('check identifies the symmetry operations. F returns one set of modal responses per branch. predict_r computes radial wave features. synthesize combines them into Eθ and Eφ. power retains both phasors and normalizes only total power.','check 识别对称操作。两次 F 分别计算两路模态响应，predict_r 提取径向行波，synthesize 合成为 Eθ、Eφ。power 保留两个复场，只对总功率归一化。'):p('assemble returns Z, b, contour geometry e and the 26 matrices R. edge contracts C with R, solves for voltage and selects moment pairs with LINK. The last einsum sums connection k and sine/cosine channel s, leaving polarization p and direction i,j.','assemble 返回 Z、b、轮廓几何 e 和 26 个矩阵 R。edge 将 C 与 R 收缩求和，解出电压并按 LINK 选择矩对。最后的 einsum 对连接 k 和正弦、余弦通道 s 求和，留下极化 p 和方向 i、j。')}</div>
 <p class="note">${t('Run with NumPy','依赖 NumPy')}${n===2?' + SciPy':''}. ${t('Both compact files reproduce the readable programs on all 128 patches. Timings use the benchmark implementations.','两份紧凑文件均在 128 块贴片上与可读版核对。耗时取自专门的计时实现。')} <a href="https://x.com/Trinkle23897/status/2137789994047852852">${t('Original post','原帖')} ↗</a></p>`;
 const show=open=>{$('#short').hidden=open;$('#long').hidden=!open;$('#expand').textContent=open?t('− Collapse weights','− 收起权重'):t('+ Expand all weights','+ 展开完整权重')+' · '+packed.split('\n').length+' '+t('lines','行');$('#expand').setAttribute('aria-expanded',open)};
 $('#expand').onclick=()=>show($('#long').hidden);show(false);
 $('#copy').onclick=async e=>{
  const b=e.currentTarget;
  try{await navigator.clipboard.writeText(code);b.textContent=t('Copied ✓','已复制 ✓')}
  catch{b.textContent=t('Use the .py download','请点击 .py 下载')}
  setTimeout(()=>b.textContent=t('Copy full program','复制完整程序'),2000);
 };
}
function sequence(csv){
 const n=stage;
 const rows=csv.trim().split(/\r?\n/).slice(1).map(s=>s.split(','));
 const groups=[...new Set(rows.map(x=>x[1]))];
 const title={path:'路径',pole:'共振极点',field:'复场',power:'功率',port:'端口',ray:'射线',angular:'角向',geometry:'共享几何',boundary:'边界',radiation:'远场',link:'连接'};
 $('#sequence').innerHTML=tabs()+(n===1?p('1,000 real values. Indices 0–19 describe the two paths, 20–91 set modal response, 92–787 store 348 complex radiation weights, 788–975 correct power and the angular envelope, 976–992 handle gain and scale, and 993–999 control rays and angular decay.','1,000 个实数。0–19 为两路路径参数，20–91 控制共振，92–787 是 348 个复辐射权重，788–975 修正功率和角向包络，976–992 控制增益与尺度，993–999 控制行波及角向衰减。'):p('490 learned entries. Indices 0–5 shape the spatial and angular bases, 6–57 hold 26 complex boundary coefficients and 58–345 contain 144 complex field weights. Indices 346–489 encode 144 connections. Nine fixed kernel constants and one optional damping make 500 entries under the inclusive count.','490 个学习项。0–5 控制空间与角向基，6–57 是 26 个复边界系数，58–345 是 144 个复远场系数，346–489 编码 144 条连接。另计 9 个固定核常数和 1 个可选阻尼，共 500 项。'))+
 `<div class="toolrow"><div class="picks"><select id="filter" aria-label="${t('Group','参数组')}"><option value="">${t('All groups','全部组')}</option>${groups.map(g=>`<option value="${g}">${t(g,title[g]||g)} · ${rows.filter(r=>r[1]===g).length}</option>`).join('')}</select><input id="find" type="search" aria-label="${t('Find parameter','搜索参数')}" placeholder="${t('Name or index','名称或索引')}"></div>
 <div class="links"><a href="engine/stage${n}.csv" download>${rows.length} · CSV ↓</a>${n===2?`<a href="${git}/blob/main/results/antenna/parameters.json">${t('Decoded links','连接详解')} ↗</a>`:''}</div></div>
 <div class="scroll"><table class="params"><thead><tr><th>#</th><th>${t('Group','参数组')}</th><th>${t('Name','名称')}</th><th>${t('Value · full precision','原精度数值')}</th></tr></thead><tbody id="coeff"></tbody></table></div>
 <div class="pager"><button id="back">←</button><span id="page"></span><button id="forward">→</button></div>`;
 let page=0;
 function update(){
  const query=$('#find').value.trim().toLowerCase(),group=$('#filter').value;
  const r=rows.filter(([i,g,k])=>(!group||group===g)&&(!query||k.toLowerCase().includes(query)||i===query));
  $('#coeff').innerHTML=r.slice(page*10,page*10+10).map(([i,g,k,v])=>`<tr><td>${i}</td><td>${t(g,title[g]||g)}</td><td>${esc(k)}</td><td>${esc(v)}</td></tr>`).join('');
  $('#page').textContent=(r.length?1+10*page:0)+'–'+Math.min(10*(1+page),r.length)+' / '+r.length;
  $('#back').disabled=page===0;$('#forward').disabled=(page+1)*10>=r.length;
 }
 $('#find').oninput=$('#filter').onchange=()=>{page=0;update()};
 $('#back').onclick=()=>{page--;update()};$('#forward').onclick=()=>{page++;update()};update();
}
async function display(n,section){
 stage=n;
 const [source,csv]=await files[n-1];
 if(stage!==n)return;
 const anchor=section?.getBoundingClientRect().top;
 physics();program(source.replace(/\r\n/g,'\n'));sequence(csv);
 all('[data-stage]').forEach(b=>{
  b.setAttribute('aria-pressed',+b.dataset.stage===n);
  b.onclick=()=>{if(+b.dataset.stage!==stage)display(+b.dataset.stage,b.closest('section'))};
 });
 const u=new URL(location);
 if(section){u.searchParams.set('stage',n);history.replaceState(null,'',u);HL.languageLinks()}
 if(section)requestAnimationFrame(()=>window.scrollBy(0,section.getBoundingClientRect().top-anchor));
}
Promise.all([display(stage),HL.ready]).then(()=>{
 if(location.hash.length>1)requestAnimationFrame(()=>document.getElementById(location.hash.slice(1))?.scrollIntoView());
}).catch(e=>{$('#program').textContent=t('Download the complete programs below.','请在下方下载完整程序。');console.error(e)});
})();
