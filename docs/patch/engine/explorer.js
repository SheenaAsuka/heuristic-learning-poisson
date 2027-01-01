(() => {
'use strict';
const {$,all,t,zh,languageLinks,mesh,sphere,sea,palette,get,git}=HL;
const phase=palette('b43565 ee7930 ecca42 32af81 079ad4 3852aa 7938a3 b43565');
const thermal=palette('092452 14559f 077fb1 00a3a4 46c595 c2e087 ffe67d ffab3f ec5720');
const names=t(['Rectangle','Ellipse','Triangle','U patch','E patch','H patch','Cross','Slots','Z patch','Split ring','Pinwheel','Bow tie','Parasitics','Clipped square','Mirror blocks','Rotated blocks'],
 ['矩形','椭圆','三角形','U 形','E 形','H 形','十字形','开槽贴片','Z 形','开口环','风车形','蝶形','寄生贴片','切角方形','镜像块','旋转块']);
const labels=['FDTD','Stage 1 · H9','Stage 2 · H10'],colors=['#132f4b','#c75517','#006fba'];
const qs=new URLSearchParams(location.search);
function choice(key,lo,hi,def){let x=Number(qs.get(key));return qs.has(key)&&Number.isInteger(x)&&x>=lo&&x<=hi?x:def}
let idx=choice('board',128,255,131)-128,view=choice('view',0,4,1),phi=Math.round(choice('phi',0,165,135)/15)*15;
let az=34,el=23,pol=0,rows,F,maps,powers,meshes;
const bin=x=>Uint8Array.from(atob(x),s=>s.charCodeAt(0));
const opts=(a,selected)=>a.map(([v,n])=>`<option value="${v}" ${v===selected?'selected':''}>${n}</option>`).join('');
const tag=i=>`#${128+i} · ${names[i%16]}`;
const set=i=>i<64?t('Original','原集'):t('Fresh','新增');
function urlState(){
 const u=new URL(location);
 for(const [k,v] of Object.entries({board:idx+128,view,phi}))u.searchParams.set(k,v);
 history.replaceState(null,'',u);languageLinks();
}
function mask(cv,row,data=null,pal=thermal){
 const a=bin(row.mask),g=cv.getContext('2d');
 const S=320;cv.width=cv.height=S;
 g.fillStyle=data?'#ecf1f6':'#123953';g.fillRect(0,0,S,S);
 if(!data){g.fillStyle='#234d69';for(let s=40;s<S;s+=40){g.fillRect(0,s,S,1);g.fillRect(s,0,1,S)}}
 for(let k=0;k<4096;k++)if(a[k>>3]&(128>>(k%8))){
  const c=data?3*data[k]:0;
  g.fillStyle=data?'rgb('+pal[c]+','+pal[c+1]+','+pal[c+2]+')':'#ffb262';
  g.fillRect((k%64)*5,(63-(k>>6))*5,5,5);
 }
 g.beginPath();g.arc(160,160,data?5:8,0,2*Math.PI);g.fillStyle='white';g.fill();g.strokeStyle='#12354d';g.lineWidth=2;g.stroke();
}
function setup(){
 return `<div class="toolrow">
 <div class="picks"><select id="family" aria-label="${t('Family','形状族')}">${opts(names.map((v,i)=>[i,v]),idx%16)}</select>
 <button id="prev" aria-label="${t('Previous patch','前一块')}">‹</button><select id="specimen" aria-label="${t('Specimen','样本')}"></select><button id="next" aria-label="${t('Next patch','后一块')}">›</button></div>
 <div class="group" id="views">${[[1,t('3D patterns','三维方向图')],[0,t('Polar cut','极坐标切面')],[3,t('Power','功率')],[4,t('Phase','相位')],[2,t('Inside','内部场')]].map(([i,x])=>`<button data-view="${i}">${x}</button>`).join('')}</div></div>
 <div class="panel"><div class="workspace"><div class="spec"><strong id="name"></strong><canvas id="mask" role="img" aria-label="${t('Metal mask and feed','金属形状与馈点')}"></canvas><small id="metals"></small></div>
 <div id="charts"></div></div><div id="adjust"></div></div>
 <div class="leg" id="legend"></div><div class="scroll"><table class="summary"><thead><tr><th>${t('Model','模型')}</th><th>${t('Power RMSE','功率 RMSE')}</th><th>${t('Complex rel. L₂','复场相对 L₂')}</th><th>${t('Phase MAE','相位误差')}</th><th>${t('Peak · symmetry','主瓣 · 对称折算')}</th><th>${t('Peak · raw','主瓣 · 原始')}</th></tr></thead><tbody id="metrics"></tbody></table></div>
 <div class="shortcuts"><span>${t('Inspect','查看')}</span>${[3,73,114,12,8,101,20].map(i=>`<button data-sample="${i}">${tag(i)}</button>`).join('')}<button id="share">${t('Copy link','复制链接')}</button></div>
 <p class="note">${t('The white dot marks the centered feed. +x points right and +y up. Plots use precomputed fields. Metrics use all 456 angular samples before display interpolation.','白点为中心馈点，向右为 +x，向上为 +y。图形使用预计算场，误差基于插值前的全部 456 个角度采样点。')}</p>`;
}
function select(i){
 idx=(i+128)%128;
 $('#family').value=idx%16;
 $('#specimen').innerHTML=opts(rows.flatMap((r,k)=> k%16===idx%16?[[k,`#${r.id} · ${set(k)} ${String(k%64).padStart(2,'0')}`]]:[]),idx);
 const row=rows[idx];
 $('#name').textContent=tag(idx);
 const [n,ni,ng,nf]=row.count;
 $('#metals').innerHTML=`${n} mm² · 64 × 64<br>${t('Contour','边界节点')} ${ng} → ${nf}`;
 mask($('#mask'),row);
 powers=[0,1,2].map(j=>{
  let a=new Float64Array(456),start=(idx*3+j)*1824;
  for(let k=0;k<456;k++)for(let h=0;h<2;h++){
   let l=start+h*912+k*2;a[k]+=F[l]**2+F[l+1]**2;
  }
  const max=Math.max(...a);return a.map(v=>v/max);
 });
 meshes=powers.map(p=>mesh(p));
 $('#metrics').innerHTML=[row.s1,row.s2].map(([r,c,p,o,w],i)=>`<tr><th style="color:${colors[i+1]}">${labels[i+1]}</th><td>${r.toFixed(5)}</td><td>${(c*100).toFixed(2)}%</td><td>${p.toFixed(2)}°</td><td>${o.toFixed(2)}°</td><td>${w.toFixed(2)}°</td></tr>`).join('');
 all('[data-sample]').forEach(x=>x.setAttribute('aria-pressed',+x.dataset.sample===idx));
 render();urlState();
}
const caption=(text,i,css='')=>`<figure><figcaption style="color:${colors[i]}">${text}</figcaption><canvas role="img" aria-label="${text}" class="${css}"></canvas></figure>`;
const slider=(id,label,min,max,step,v)=>`<label>${label} <input id="${id}" type="range" min="${min}" max="${max}" step="${step}" value="${v}"><output for="${id}">${v}°</output></label>`;
const scale=(a,b,cls='')=>`<span class="scale">${a} <i class="${cls}"></i> ${b}</span>`;
function render(){
 all('[data-view]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.view===view));
 let ch=$('#charts'),ad=$('#adjust'),lg=$('#legend');
 ch.className='charts v'+view;ad.innerHTML='';lg.innerHTML='';
 const triple=()=>ch.innerHTML=labels.map((x,i)=>caption(x,i)).join('');
 if(view===1){
  triple();
  ad.innerHTML=slider('az',t('Azimuth','视角方位'),-180,180,1,az)+slider('el',t('Elevation','仰角'),-85,85,1,el)+`<button id="reset">${t('Reset','复位')}</button>`;
  const update=()=>{
   for(const [id,x] of [['#az',az],['#el',el]]){$(id).value=x;$(id).nextElementSibling.value=x+'°'}
   all('#charts canvas').forEach((cv,i)=>{
    cv.width=cv.height=Math.min(720,Math.max(260,Math.round(cv.clientWidth*1.6)));
    sphere(cv,meshes[i],az,el,.91,.5,.51);
    const s=cv.width,g=cv.getContext('2d'),a=az*Math.PI/180,e=el*Math.PI/180;
    g.font='600 '+Math.round(s*.043)+'px system-ui';g.textAlign='center';g.textBaseline='middle';
    for(let [l,x,y,z,col] of [['x',1,0,0,'#a74211'],['y',0,1,0,'#007864'],['z',0,0,1,'#1b5a9d']]){
     const u=y*Math.cos(a)-x*Math.sin(a),v=(x*Math.cos(a)+y*Math.sin(a))*Math.sin(e)-Math.cos(e)*z;
     g.fillStyle=g.strokeStyle=col;g.lineWidth=s*.005;g.beginPath();g.moveTo(s*.13,s*.86);g.lineTo(s*(.13+.082*u),s*(.86+.082*v));g.stroke();
     g.fillText(l,s*(.13+.108*u),s*(.86+.108*v));
    }
   });
  };
  $('#az').oninput=e=>{az=+e.target.value;update()};
  $('#el').oninput=e=>{el=+e.target.value;update()};
  $('#reset').onclick=()=>{az=34;el=23;update()};
  let drag=null,frame=0;
  ch.onpointerdown=e=>{drag=[e.clientX,e.clientY,az,el];ch.setPointerCapture(e.pointerId)};
  ch.onpointermove=e=>{if(!drag)return;az=Math.round(((drag[2]+(drag[0]-e.clientX)*.65+900)%360)-180);
   el=Math.max(-85,Math.min(85,Math.round(drag[3]+(e.clientY-drag[1])*.55)));
   if(!frame)frame=requestAnimationFrame(()=>{frame=0;if(view===1)update()})};
  ch.onpointerup=ch.onpointercancel=()=>drag=null;
  lg.innerHTML=scale('0','1')+t('Drag to rotate all three plots. Radius = √P. Color = normalized total power P.','拖动同步旋转三幅图。半径为 √P，颜色为归一化总功率 P。');
  update();return;
 }
 ch.onpointerdown=ch.onpointermove=ch.onpointerup=ch.onpointercancel=null;
 if(view===0){
  ch.innerHTML=`<canvas role="img" aria-label="${t('Power cut in dB','功率方向图切面，单位 dB')}"></canvas><div class="key">${labels.map((s,i)=>`<div style="color:${colors[i]}">${['━━','┅┅','•••'][i]}　${s}</div>`).join('')}<small id="angles"></small></div>`;
  ad.innerHTML=slider('phi','φ',0,165,15,phi);
  const update=()=>{
   $('#phi').nextElementSibling.value=phi+'°';
   $('#angles').textContent='φ = '+phi+'° / '+(phi+180)+'°';
   polar($('#charts canvas'),powers,phi);
  };
  $('#phi').oninput=e=>{phi=+e.target.value;update();urlState()};update();
  lg.textContent=t('Full-sphere peak = 0 dB. Rings every 5 dB. Values below −30 dB are clipped for display.','各板全球面峰值为 0 dB，每圈 5 dB，低于 −30 dB 的值仅作显示截断。');
 }else if(view===2){
  ch.innerHTML=['H9 · |J⁽⁰⁾|','H9 · |J⁽¹⁾|','H10 · |V|','H10 · ∠V'].map((s,j)=>caption(s,j<2?1:2)).join('');
  all('#charts canvas').forEach((cv,j)=>{let n=(idx*4+j)*4096;mask(cv,rows[idx],maps.subarray(n,n+4096),j===3?phase:thermal)});
  lg.innerHTML=scale('0','1','hot')+scale('−π','π','phase')+t('Each magnitude uses its own peak and a square-root scale. H9 link currents are averaged at pixel centers. H10 shows reconstructed cell voltage and phase relative to the feed.','幅值各自按峰值归一化并开平方。H9 在像素中心平均相邻链路电流，H10 展示重建的单元电压和相对端口的相位。');
  ad.innerHTML=`<a href="#method">${t('Trace the calculation ↓','查看推导 ↓')}</a> · <a href="h9.html?board=${idx+128<192?idx+128:131}&view=2&lang=${t('en','zh')}#lab">${t('Original H9 lab · first 64','原 H9 交互页 · 前 64 块')} ↗</a>`;
 }else{
  triple();
  const update=()=>{
   all('#charts canvas').forEach((cv,i)=>heatmap(cv,i));
   all('[data-pol]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.pol===pol));
  };
  if(view===4){
   ad.innerHTML=`<div class="group"><button data-pol="0">Eθ</button><button data-pol="1">Eφ</button></div>`;
   all('[data-pol]').forEach(b=>b.onclick=()=>{pol=+b.dataset.pol;update()});
  }
  lg.innerHTML=view===4?scale('−π','π','phase')+t('Wrapped phase. Gray marks components below 1% of the peak total field magnitude.','包裹相位。灰色表示该分量的幅值低于总场峰值的 1%。'):scale('0','1')+t('Linear normalized power, one tile per sampled direction.','线性归一化功率，每格对应一个角度采样。');
  update();
 }
}
function polar(cv,powers,phi){
 cv.width=cv.height=740;
 const g=cv.getContext('2d');g.translate(370,370);g.font='24px system-ui';g.textAlign='center';g.textBaseline='middle';g.fillStyle='#4c667e';g.strokeStyle='#c3d4e0';g.lineWidth=1.6;
 for(let i=1;i<=6;i++){g.beginPath();g.arc(0,0,i*50,0,2*Math.PI);g.stroke()}
 for(let i=0;i<12;i++){
  let a=i*Math.PI/6,x=Math.sin(a),y=-Math.cos(a);g.beginPath();g.moveTo(0,0);g.lineTo(x*300,y*300);g.stroke();
  g.fillText((i>6?i-12:i)*30+'°',337*x,337*y);
 }
 g.font='22px system-ui';for(let i=1;i<=6;i++)g.fillText((i-6)*5+(i===6?' dB':''),.38*50*i,-.91*50*i);
 powers.forEach((p,j)=>{
  g.beginPath();g.strokeStyle=colors[j];g.lineWidth=6;g.setLineDash([[],[18,11],[4,8]][j]);g.lineJoin='round';g.lineCap='round';
  for(let k=0;k<=36;k++){
   const a=k*Math.PI/18,v=p[Math.min(k,36-k)*24+((phi/15+(k>18?12:0))%24)],r=10*Math.max(0,30+10*Math.log10(Math.max(1e-6,v)));
   g.lineTo(r*Math.sin(a),-r*Math.cos(a));
  }g.stroke();
 });
}
function heatmap(cv,i){
 cv.width=624;cv.height=496;
 const g=cv.getContext('2d'),base=(idx*3+i)*1824;
 const val=(k,l)=>Math.hypot(F[base+912*l+2*k],F[base+912*l+2*k+1]);
 let peak=0;for(let j=0;j<456;j++)peak=Math.max(peak,Math.hypot(val(j,0),val(j,1)));
 for(let k=0;k<456;k++){
  const m=base+pol*912+2*k,ph=Math.atan2(F[m+1],F[m])/Math.PI;
  const pal=view===4?phase:sea,j=3*Math.round(255*(view===4?.5+.5*ph:powers[i][k]));
  g.fillStyle=view===4&&val(k,pol)<.01*peak?'#d8e1e6':'rgb('+pal[j]+','+pal[j+1]+','+pal[j+2]+')';
  g.fillRect(83+k%24*22,12+Math.floor(k/24)*22,22,22);
 }
 g.fillStyle='#3a5268';g.font='25px system-ui';g.textAlign='right';
 for(let k=0;k<4;k++)g.fillText(k*60+'°',73,30+132*k);
 g.fillText('θ',43,229);g.textAlign='center';
 for(let k=0;k<4;k++)g.fillText(k*90+'°',94+132*k,462);
 g.fillText('φ',347,490);
}
function report(){
 $('#evidence').innerHTML=`<div class="two"><div><h3>${t('128 patches · accuracy','128 块 · 精度')}</h3>
 <div class="scroll"><table><thead><tr><th>${t('Test set','测试集')}</th><th>H9</th><th>H10</th></tr></thead>
 <tbody>${[[t('Original 64','原 64 块'),'0.11215','0.02711'],[t('Fresh 64','新增 64 块'),'0.11969','0.02268'],[t('Mean power RMSE','平均功率 RMSE'),'0.11592','0.02490'],['RMSE < 0.1','58 / 128','127 / 128'],[t('Complex rel. L₂','复场相对 L₂'),'79.38%','12.35%'],[t('Phase MAE','相位误差'),'40.24°','3.82°'],[t('Peak · symmetry','主瓣 · 对称折算'),'19.92°','3.97°']].map(r=>`<tr>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
 <p class="note">${t('Power is normalized separately by each full-sphere maximum. RMSE uses sin θ weights. The complex L₂ error uses both polarizations without fitting a gain or phase. Peak errors use symmetries of the actual mask.','各图按各自的全球面峰值归一化，RMSE 按 sin θ 加权。复场相对误差合并双极化，不对齐幅相。主瓣角差按实际几何对称性折算。')}</p></div>
 <div><h3>${t('16 paired patches · latency','16 块同板对照 · 耗时')}</h3>
 <table><thead><tr><th>${t('Method','方法')}</th><th>${t('Median','中位耗时')}</th><th>${t('Speedup','加速比')}</th></tr></thead>
 <tbody><tr><td>FDTD</td><td>8.562 s</td><td>1×</td></tr><tr><td>H9</td><td>11.50 ms</td><td>744×</td></tr><tr><td>H10</td><td>2.885 ms</td><td>2,968×</td></tr></tbody></table>
 <p class="note">${t('Single thread, i7-13700K. One run of FDTD and 11 interleaved warm runs per predictor on each of 16 patches. Ratios use medians of per-board medians. FDTD includes process start, transfer, spectrum and far-field projection.','i7-13700K 单线程。16 块贴片各跑 1 次 FDTD，两种预测器各预热后交错运行 11 次。先取单板中位数，再取跨板中位数求比。FDTD 包括进程启动、传输、频谱与远场投影。')}</p>
 <p class="note">${t('Yee grid 96 × 96 × 32, spacing 1 × 1 × 1.524 mm, 8 absorbing layers, 8,000 steps, sampling every 8 steps. FDTD supports multiple frequencies. Only 5 GHz is compared here.','Yee 网格 96 × 96 × 32，步长 1 × 1 × 1.524 mm，8 层吸收边界，8,000 时间步，每 8 步采样。FDTD 可以提取多频结果，此处只比较 5 GHz。')}</p></div></div>
 <p class="note">${t('A separate 128-patch benchmark measured 23.51 ms for H9 and 7.75 ms for optimized H10. The FDTD ratios above use only the paired 16.','另一轮 128 块独立计时测得 H9 和优化 H10 的中位耗时为 23.51 和 7.75 ms。上方 FDTD 倍数仅用 16 块配对实验计算。')} <a href="${git}/tree/main/results/antenna">${t('Raw results','原始数据')} ↗</a></p>
 <div class="sectionhead detailhead"><h3>${t('Browse all cases','逐板检查')}</h3>
 <select id="sort" aria-label="${t('Sort by','排序依据')}">${opts([[0,t('Stage 2 · largest RMSE','Stage 2 · 最大功率误差')],[1,t('Stage 2 · largest field error','Stage 2 · 最大复场误差')],[3,t('Stage 2 · largest peak error','Stage 2 · 最大主瓣误差')],[5,t('Board number','样本号')]],0)}</select></div>
 <p class="note">${t('The E patch #148 exceeds 0.1. On #156 a small power error hides a large complex-field error. Click any patch to inspect it above.','E 形 #148 的 RMSE 超过 0.1。#156 功率误差不大，复场误差却很高。点击样本可在交互区核查。')}</p>
 <div class="scroll listing"><table><thead><tr><th>${t('Patch','贴片')}</th><th>${t('Set','分组')}</th><th>H9 RMSE</th><th>H10 RMSE</th><th>H10 L₂</th><th>H10 ΔΩ</th></tr></thead><tbody id="list"></tbody></table></div>`;
 const redraw=()=>{
  const key=+$('#sort').value;
  let ids=[...rows.keys()];if(key!==5)ids.sort((a,b)=>rows[b].s2[key]-rows[a].s2[key]);
  $('#list').innerHTML=ids.map(i=>{let {s1:a,s2:b}=rows[i];return `<tr><th><button data-patch="${i}">${tag(i)}</button></th><td>${set(i)}</td><td>${a[0].toFixed(5)}</td><td>${b[0].toFixed(5)}</td><td>${(b[1]*100).toFixed(2)}%</td><td>${b[3].toFixed(1)}°</td></tr>`}).join('');
  all('[data-patch]').forEach(b=>b.onclick=()=>{select(+b.dataset.patch);location.hash='lab';$('#lab').scrollIntoView()});
 };$('#sort').onchange=redraw;redraw();
}
HL.mask=mask;HL.bin=bin;
HL.dataset=get('engine/meta.json');
$('#workbench').innerHTML=`<div class="waiting">${t('Loading fields…','正在读取复场…')}</div>`;
HL.fields=get('engine/fields.bin','arrayBuffer').then(b=>new Float32Array(b));
HL.ready=Promise.all([HL.dataset,HL.fields,get('engine/maps.bin','arrayBuffer')]).then(([data,f,m])=>{
 rows=data.rows;F=f;maps=new Uint8Array(m);
 if(rows.length!==128||F.length!==128*3*1824||maps.length!==128*4096*4)throw Error('Data shape');
 $('#workbench').innerHTML=setup();
 $('#family').onchange=e=>select(Math.floor(idx/16)*16+(+e.target.value));
 $('#specimen').onchange=e=>select(+e.target.value);
 $('#next').onclick=()=>select(idx+1);$('#prev').onclick=()=>select(idx-1);
 all('[data-view]').forEach(b=>b.onclick=()=>{view=+b.dataset.view;render();urlState()});
 all('[data-sample]').forEach(b=>b.onclick=()=>select(+b.dataset.sample));
 $('#share').onclick=async e=>{
  const u=new URL(location);u.hash='lab';const b=e.currentTarget;
  try{await navigator.clipboard.writeText(u.href);b.textContent=t('Copied','已复制');setTimeout(()=>b.textContent=t('Copy link','复制链接'),1800)}
  catch{prompt(t('Link','链接'),u.href)}
 };
 select(idx);report();
}).catch(e=>{$('#workbench').textContent=t('Unable to load fields. Reload or download the evaluation package.','数据读取失败。请刷新或下载评测包。');console.error(e)});
})();
