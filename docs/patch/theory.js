// A bilingual companion to the frozen H9 study. The sliders change only the example.
document.addEventListener('DOMContentLoaded', () => {
  const cn = document.documentElement.lang.startsWith('zh');
  const t = (en, zh) => cn ? zh : en;
  const root = document.createElement('section');
  root.id = 'theory';
  root.innerHTML = `
    <style>
      #theory{margin:12px 0 28px;padding:clamp(15px,3vw,32px);border:1px solid var(--line);border-radius:14px;background:white}
      #theory h3{font-size:clamp(21px,2.6vw,28px);line-height:1.25;margin:10px 0}
      #theory h4{margin:23px 0 6px;font-size:18px}
      #theory p{font-size:15px;max-width:95ch;margin:8px 0}
      #theory .math{display:flex;gap:8px 25px;flex-wrap:wrap;padding:14px 18px;background:#f3f7f8;border-radius:8px;margin:12px 0;font:italic clamp(16px,2vw,21px)/1.6 Georgia,serif}
      #theory .math sub,#theory .math sup{font-size:.7em}
      #theory .formula{color:#00695e;background:#e7f6f1}
      #theory .split{display:grid;grid-template-columns:1fr 1fr;gap:16px 32px;margin:17px 0}
      #theory label{display:flex;justify-content:space-between;align-items:center;gap:9px;font-size:15px}
      #theory input{margin:8px 0 0;display:block}
      #theory .meter{height:10px;background:#e6eef0;border-radius:5px;margin:8px 0;overflow:hidden}
      #theory .meter i{display:block;height:100%;background:#007568}
      #theory .blue i{background:#2957a4}
      #theory .branch{display:flex;justify-content:space-between;align-items:baseline}
      #theory .branch output{font-size:21px;letter-spacing:-.8px}
      #theory .hint{font-size:13px;color:var(--gray)}
      #theory .buttons{margin:14px 0;gap:8px}
      #theory .buttons a{font-size:14px}
      #theory .solid{background:var(--teal);color:white}
      #theory button:disabled{cursor:wait}
      #theory .line{border-top:1px solid var(--line);padding-top:15px}
      @media(max-width:680px){#theory .split{grid-template-columns:1fr;gap:12px}#theory .math{padding:12px}#theory .buttons button{white-space:normal}}
    </style>
    <div class="kicker">H9　 /　 ${t('SURFACE CURRENTS','面电流')}</div>
    <h3>${t('Why use two current branches?', '为什么要用两路面电流？')}</h3>
    <p>${t('Both branches approximate the same metal sheet. Each produces complex Jₓ and Jᵧ, with different sensitivities to gaps, detours and resonance. Branch 0 penalizes gaps more strongly. Branch 1 is more sensitive to long detours.', '两路描述同一顶层金属，每路都输出复数 Jₓ 和 Jᵧ。分支 0 对跨隙的衰减更强，分支 1 对长距离绕行更敏感。两路也有不同的共振参数。')}</p>
    <h4>${t('1. Compare electrical paths','1. 比较两种电流传播路径')}</h4>
    <div class="math"><span>A = C<sub>min</sub> − |x| − |y|</span><span>G = ⌊A / 256⌋</span><span>D = A − 256G</span><span>w<sub>b</sub> = M exp(−β<sub>b</sub> G − η<sub>b</sub> D)</span></div>
    <p>${t('A is the extra path cost relative to Manhattan distance. For a metal pixel (M = 1), vary the gap and detour terms independently. These sliders illustrate the weighting law only. The model, current maps and test scores stay fixed.', 'A 是最低路径代价超出曼哈顿距离的部分。选定一个金属像素（M = 1），独立调整跨隙量和绕行量。滑杆仅演示权重公式，模型、电流图和盲测指标保持不变。')}</p>
    <div class="split">
      <div><label for="th-gap">${t('Gap term G','跨隙量 G')}<output id="th-g"></output></label><input type="range" min="0" max="3" value="1" id="th-gap"></div>
      <div><label for="th-detour">${t('Detour D (pixels)','绕行量 D（像素）')}<output id="th-d"></output></label><input type="range" min="0" max="120" value="0" id="th-detour"></div>
    </div>
    <div class="split" aria-live="polite">
      ${[0,1].map(b=>`<div><div class="branch"><strong>${t('Branch','分支')} ${b} · w${b?'₁':'₀'}</strong><output id="th-w${b}"></output></div>
      <div class="meter ${b?'blue':''}"><i id="th-bar${b}"></i></div>
      <div class="hint">${b?'β = 2.0　η = 0.010　σ = 4.0　p = 0.95':'β = 3.0　η = 0.002　σ = 3.5　p = 0.55'}</div></div>`).join('')}
    </div>
    <div class="buttons"><button data-path="1,0">${t('One gap unit','跨隙 1 单位')}</button><button data-path="0,20">${t('20-pixel detour','绕行 20 像素')}</button><button data-path="0,0">${t('Direct path','直达路径')}</button></div>
    <p class="hint">${t('σ controls smoothing width and p controls symmetry participation. A gap can reduce the participation of metal beyond it. A link touching a nonmetal pixel always carries zero current.', 'σ 控制平滑宽度，p 控制对称参与程度。跨隙量影响远端金属的参与权重。只要一个端点为非金属，链路电流就为零。')}</p>
    <h4 class="line">${t('2. Project potentials and take link differences','2. 投影电势，计算链路电流')}</h4>
    <p>${t('Each branch has 50 trial potentials, ten per orientation. Average each potential over the symmetry group S of the mask and feed. On a horizontal or vertical link from pixel i to its neighbor j, multiply the forward difference by the smaller endpoint weight.', '每路在五个方向各构造十个试探电势。对保持贴片和馈点不变的对称群 S 取平均。在水平或竖直链路上，以相邻像素 i 到 j 的前向电势差乘两个端点权重的较小值。')}</p>
    <div class="math"><span>u<sub>bn</sub>(r) = ∑<sub>g∈S</sub> ψ<sub>bn</sub>(g⁻¹r) / |S|</span><span>j<sub>bn,ij</sub> = min(w<sub>b,i</sub>, w<sub>b,j</sub>) [u<sub>bn</sub>(j) − u<sub>bn</sub>(i)]</span></div>
    <p>${t('Reflection reverses the normal current but preserves the tangential component. A half-turn reverses both in-plane components without conjugating them. With projected-to-original energy ratio ρ, the coupling h is the central 2 × 2 mean of u times ρᵖ. Set h to zero for ρ ≤ 10⁻⁸.', '镜像使法向电流反号，切向同相。旋转 180° 使两个面内分量都反号，不取复共轭。ρ 为投影后与投影前的加权能量比。馈电耦合 h 等于中心 2 × 2 的 u 均值乘 ρᵖ。当 ρ ≤ 10⁻⁸ 时取零。')}</p>
    <h4>${t('3. Sum 50 complex mode responses per branch','3. 每路叠加 50 个复模态响应')}</h4>
    <div class="math"><span>ℓ<sub>bn</sub> = y<sub>bn</sub> / (t<sub>bn</sub> − 1 + i z<sub>bn</sub>)</span><span>Q<sub>b</sub> = (1 + 25 λ<sub>b</sub> ∑<sub>n</sub> ℓ<sub>bn</sub> h<sub>bn</sub>² / E<sub>bn</sub>)⁻¹</span></div>
    <div class="math formula"><span>J<sup>(b)</sup><sub>ij</sub> = Q<sub>b</sub> ∑<sub>n=1</sub><sup>50</sup> ℓ<sub>bn</sub> (h<sub>bn</sub> / E<sub>bn</sub>) j<sub>bn,ij</sub></span><span>b = 0, 1</span></div>
    <p>${t('The 36 resonance parameters per branch control detuning t − 1, loss z, excitation y and complex loading λ. E includes projected energy, the potential jump across a one-pixel slot and a numerical floor. Q couples the modes through the feed.', '每路 36 个共振参数控制失谐 t − 1、损耗 z、激励 y 和复加载 λ。E 包含投影能量、单像素槽两侧的电势跳变项及数值保护项。Q 通过馈点耦合各模态。')}</p>
    <p>${t('Jₓ has shape 64 × 63 and Jᵧ has shape 63 × 64. Their magnitudes are uncalibrated proxies. H9 projects modes onto 17 spatial moments and combines branch features with radial waves using 348 complex coefficients. It does not average the two maps at a fixed ratio.', 'Jₓ 和 Jᵧ 尺寸分别为 64 × 63 和 63 × 64，幅值未标定到 A/m。H9 将模态投影到 17 个空间矩，把两路特征与径向行波组合，用 348 个复系数合成远场。两路电流图没有按固定比例直接平均。')}</p>
    <div class="buttons"><button class="btn solid" id="th-view" disabled>${t('View both currents','查看两路电流')}</button>
      <a id="th-code" href="#source">${t('Mode and current code ↘','模态与电流源码 ↘')}</a></div>
    <p class="hint" id="th-stat"></p>
  `;
  document.querySelector('#method .steps').after(root);
  const find = name => root.querySelector('#th-'+name);
  function update(){
    const g = +find('gap').value, d = +find('detour').value;
    find('g').textContent=g;
    find('d').textContent=d;
    [Math.exp(-3*g-.002*d),Math.exp(-2*g-.01*d)].forEach((w,i)=>{
      find('w'+i).textContent=w.toFixed(5);
      find('bar'+i).style.width=w*100+'%';
    });
  }
  root.querySelectorAll('input').forEach(el=>el.oninput=update);
  root.querySelectorAll('[data-path]').forEach(el=>el.onclick=()=>{
    [find('gap').value,find('detour').value]=el.dataset.path.split(',');
    update();
  });
  update();
  const sample=document.getElementById('case');
  function reflect(){
    const board=sample.textContent.match(/#\d+/)?.[0];
    if(!board)return;
    find('view').disabled=false;
    find('view').textContent=t('View both currents','查看两路电流')+' · '+board+' ↑';
    find('stat').textContent=board+'　'+t('Power RMSE','功率 RMSE')+' '+document.getElementById('rmse').textContent+'　'+t('Phase error','相位误差')+' '+document.getElementById('phase').textContent;
  }
  new MutationObserver(reflect).observe(sample,{childList:true});
  reflect();
  find('view').onclick=()=>{
    document.querySelector('#views button:last-child').click();
    location.hash='lab';
    document.getElementById('lab').scrollIntoView();
  };
  find('code').onclick=()=>show(67,93);
  const jump=document.createElement('a');
  jump.href='#theory';
  jump.textContent=t('Two-branch current equations ↓','两路面电流计算公式 ↓');
  document.getElementById('caption').after(jump);
});
