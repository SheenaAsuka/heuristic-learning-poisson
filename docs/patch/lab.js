"use strict";
const id = s => document.getElementById(s);
const palette = key => getComputedStyle(document.documentElement).getPropertyValue(key).trim();
const bytes = s => Uint8Array.from(atob(s), c=>c.charCodeAt(0));
const power = s => new Uint16Array(bytes(s).buffer);
const az=id('az'), el=id('el');
const family=id('family'), sample=id('sample'), phi=id('phi');
const views=Array.from(id('views').children);
let mode=0, data;
const selected=()=>+family.value+16*Number(sample.value);
const fixed=(v,d=2)=>v.toFixed(d);
const label=(r,i)=>'#'+(128+i)+'　'+data.names[i%16]+'　RMSE '+fixed(r.rmse,5);
function tools(can){
  let d=Math.min(3,Math.max(2,devicePixelRatio)),w=can.clientWidth,h=can.clientHeight;
  can.width=Math.round(w*d);can.height=Math.round(h*d);
  let c=can.getContext('2d');c.scale(d,d);
  const line=(x,y,u,v,col,n=1)=>{c.strokeStyle=col;c.lineWidth=n;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()};
  const txt=(s,x,y)=>{c.textBaseline='middle';c.textAlign='center';c.font='12px system-ui,sans-serif';c.fillStyle=palette('--foreground');c.fillText(s,x,y)};
  return {c,w,h,line,txt}
}
function drawMask(bit,phi){
 const {c,w,h,line,txt}=tools(id('mask')),L=Math.min(w-42,h-42),s=L/64,x=w/2,y=h/2;
 const col=palette('--foreground'),sub=palette('--border'),metal=palette('--viz-series-3');
 c.fillStyle=palette('--muted');c.fillRect(x-L/2,y-L/2,L,L);
 for(let i=-32;i<=32;i+=8){line(x-L/2,y+i*s,x+L/2,y+i*s,sub);line(x+i*s,y-L/2,x+i*s,y+L/2,sub)}
 c.fillStyle=metal;
 for(let i=0;i<4096;i++)if((bit[i>>3]>>(7-(i%8)))&1){
  const a=x+(i%64-32)*s,b=y+(31-(i>>6))*s;
  c.fillRect(a,b,s+.25,s+.25)
 }
 if(phi!==null){
 let a=phi*pi/180,u=Math.cos(a)*L*.51,v=-Math.sin(a)*L*.51;
 c.setLineDash([5,3]);line(x-u,y-v,x+u,y+v,col,1.7);c.setLineDash([]);
 for(let t of [-.52,.52])line(x+u,y+v,x+u-9*Math.cos(a+t),y+v+9*Math.sin(a+t),col,1.6);
 }
 for(let r of [5.4,3.4]){c.beginPath();c.arc(x,y,r,0,2*pi);c.fillStyle=palette(r>4?'--background':'--foreground');c.fill()}
 txt('+y',x,y-L/2-12);txt('+x',x+L/2+12,y);
}
function drawPolar(ref,h9,k){
 const {c,w,h,line,txt}=tools(id('curve')),r=Math.min(h-58,w-73)*.5,x=w/2,y=h/2;
 const sub=palette('--border'),pos=(a,f)=>[x+Math.sin(a)*r*f,y-Math.cos(a)*r*f];
 for(let i=0;i<360;i+=45){
    let a=pi*i/180;
    line(x,y,...pos(a,1),sub);txt((i>180?'−'+(360-i):i)+'°',...pos(a,1+15/r))
 }
 for(let j=1;j<=3;j++){
   c.beginPath();c.arc(x,y,r*j/3,0,2*pi);c.strokeStyle=sub;c.lineWidth=1;c.stroke();
 }
 [ref,h9].forEach((values,i)=>{
   c.beginPath();c.strokeStyle=palette('--viz-series-'+(i+1));c.setLineDash(i?[6,4]:[]);c.lineWidth=2.5;c.lineJoin='round';
   for(let t=-180;t<=180;t++){
     let d=Math.abs(t)/10,a=Math.min(17,Math.floor(d)),p=t<0?k+12:k;
     let v=((1-d+a)*values[24*a+p]+(d-a)*values[24*(a+1)+p])/65535;
     c.lineTo(...pos(t*pi/180,Math.max(0,1+Math.log10(Math.max(.001,v))/3)))
   }
   c.closePath();c.stroke();c.setLineDash([])
 })
 c.lineWidth=3;c.strokeStyle='white';c.font='12px system-ui,sans-serif';c.textBaseline='middle';c.textAlign='center';
 for(let j=1;j<=3;j++)c.strokeText(['−20','−10','0'][j-1],...pos(-pi*.81,j/3-.085));
 for(let j=1;j<=3;j++)txt(['−20','−10','0'][j-1],...pos(-pi*.81,j/3-.085))
}

function currents(canvas,mask,amps) {
 const {c,w,h}=tools(canvas),s=(Math.min(w,h)-32)/64;
 const stops=[[239,244,245],[18,136,127],[244,186,69],[163,47,17]];
 for(let i=0;i<4096;i++){
  const t=3*amps[i]/255,k=Math.min(2,Math.floor(t)),u=t-k;
  const rgb=stops[k].map((v,j)=>Math.round(v*(1-u)+u*stops[k+1][j]));
  c.fillStyle=mask[i>>3]&(128>>(i%8))?'rgb('+rgb.join(',')+')':'#f9fbfc';
  c.fillRect(w/2+(i%64-32)*s,h/2+(31-(i>>6))*s,s+.3,s+.3);
 }
}
function draw(){
 if(!data)return;
 const i=selected(), r=data.rows[i],bit=bytes(r.m), k=+phi.value;
 for(let j=0;j<4;j++)sample.options[j].textContent='#'+(128+Number(family.value)+16*j);
 id('angle').textContent=k*15+'° / '+(k*15+180)+'°';
 id('azTxt').textContent=az.value+'°'; id('elTxt').textContent=el.value+'°';
 id('case').textContent='H9 / #'+(128+i)+' · 5 GHz';
 id('rmse').textContent=fixed(r.rmse,5);id('phase').textContent=fixed(r.phase_deg)+'°';
 id('rel').textContent=fixed(r.complex_rel_l2,4);id('orbit').textContent=fixed(r.orbit_deg)+'°';
 id('plots').classList.toggle('multi',mode>0);
 ['cut','rotate','current'].forEach((key,j)=>{id(key).hidden=j!==mode;views[j].setAttribute('aria-pressed',String(j===mode))});
 drawMask(bit,mode===0?k*15:null);
 if(mode===0){
  drawPolar(power(r.ref),power(r.pred),k);
  id('caption').textContent='虚线箭头表示切面方位。极图右半侧取 φ，左半侧取反方向。旋转切面不改变整球指标。';
 } else {
  for(let j=0;j<2;j++){
   const canvas=id('surf'+j);
   if(mode===1){
    id('label'+j).textContent=j?'H9 预测':'FDTD 参考';
    const vals=Array.from(power(j?r.pred:r.ref),v=>255*Math.max(0,1+Math.log10(Math.max(.01,v/65535))/2));
    const ramp=Array.from({length:101},(_,i)=>'hsl('+(215-i*1.98)+' 74% '+(41+Math.abs(i-50)*.2)+'%)');
    show3D(canvas,vals,{ramp,border:'#cadae0',ink:'#1b3942'},az,el);
   } else {
    id('label'+j).textContent='电流分支 '+j;
    currents(canvas,bit,bytes(r.j[j]));
   }
  }
  id('caption').textContent=mode===1?'两图共用观察角。半径与颜色随功率从 −20 dB 到 0 dB 增大。每个方向图各自按整球峰值归一化。':'每个像素取相邻链路复电流模平方之和的平方根。颜色表示相对强度，两个分支的颜色不能直接比较绝对大小。';
 }
 id('detail').textContent=label(r,i);
 document.querySelectorAll('#bars button').forEach(b=>b.classList.toggle('selected',Number(b.value)===i));
}
function save(){
 const u=new URL(location.href);
 for(const [k,v] of Object.entries({board:128+selected(),phi:phi.value*15,view:mode}))u.searchParams.set(k,v);
 history.replaceState(null,'',u)
}
function openBoard(i){family.value=i%16;sample.value=Math.floor(i/16);draw()}
function loadLab(d){
 data=d;
 data.names.forEach((n,i)=>family.add(new Option(n,i)));
 for(let i=0;i<4;i++)sample.add(new Option('',i));
 const max=Math.max(...data.rows.map(x=>x.rmse))*1.04;
 id('bars').style.setProperty('--pct',10/max+'%');
 data.rows.map((r,i)=>[r,i]).sort((a,b)=>a[0].rmse-b[0].rmse).forEach(([r,i])=>{
  let b=document.createElement('button');b.value=i;b.title=label(r,i);b.setAttribute('aria-label',b.title);
  b.classList.toggle('high',r.rmse>=.1);b.style.height=r.rmse/max*100+'%';
  b.onfocus=b.onmouseenter=()=>id('detail').textContent=b.title;
  b.onblur=b.onmouseleave=()=>id('detail').textContent=label(data.rows[selected()],selected());
  b.onclick=()=>{mode=0;openBoard(i);save();location.hash='lab';id('lab').scrollIntoView()};
  id('bars').append(b)
 });
 const url=new URLSearchParams(location.search);
 const param=(key,a,b,f)=>{const n=Number(url.get(key));return url.has(key)&&Number.isInteger(n)&&a<=n&&n<=b?n:f};
 mode=param('view',0,2,0);phi.value=Math.floor(param('phi',0,165,135)/15);
 openBoard(param('board',128,191,131)-128);
 for(const item of [family,sample,phi,az,el]){item.oninput=draw;item.onchange=()=>{draw();save()}}
 views.forEach((b,i)=>b.onclick=()=>{mode=i;draw();save()});
 new ResizeObserver(draw).observe(id('plots'));
}
const groups=[
 [0,20,'路径与通道','每路 10 项。β 控制跨隙衰减，η 控制绕行代价。路径段数 4 和额外变形 0 已固定到实现，保留原始配置计数。',29],
 [20,92,'复共振','每路 36 项，用形状描述量修正模态失谐、阻尼、耦合和加载相位。',80],
 [92,788,'复场合成','按特征块、输入和角向基排列。相邻两项构成复系数的实部与虚部，共 348 对。',116],
 [788,974,'功率校准','6 个余弦阶次乘 31 个方向与形状特征，修正相对功率。特征次序见源码的 broadcast_arrays。',148],
 [974,976,'倾斜与平滑','倾斜项改变极角包络，平滑常数保护低功率方向的校正分母。',144],
 [976,992,'复增益','8 个复数权重把板形、端口响应及电平映射到双极化共用的幅度和相位。',159],
 [992,993,'电平','将复场的均方根电平转为加载特征。',159],
 [993,999,'径向行波','沿 64 个方位采样。归一化指数 0.75 与平方根指数合并成源码里的 0.375。',94],
 [999,1000,'角向包络','谐波基乘以 exp[0.77(cos θ − 0.6)]。',116]
];
const meanings={sigma:'通道积分宽度',barrier:'直线路径阻挡',beta:'跨隙衰减',eta:'绕行衰减',alpha:'通道宽度指数',edge:'边缘权重',slot:'槽口权重',legs:'固定路径段数',parity:'对称参与指数',warp:'额外变形关闭',index:'等效折射率',neighbor:'邻角修正',attenuation:'行波衰减',gap:'射线跨隙衰减',reflection:'反向波耦合',normalization:'归一化指数',envelope:'角向包络',tilt:'极角倾斜',smoothing:'低功率平滑',level:'电平尺度',k_slope:'波数斜率',density_slope:'几何密度斜率',log_load:'加载幅度对数',load_phase:'加载相位'};
function meaning(i,n){
 const key=n.split('.').pop();
 if(meanings[key])return meanings[key];
 if(i<92)return n.includes('frequency')?'共振频率修正':n.includes('loss')?'损耗修正':'耦合修正';
 if(i>=788&&i<974)return '余弦阶次 × 特征';
 return (i<788?'场系数':'复增益')+(key==='Re'?'实部':'虚部');
}
function loadParams(csv){
 const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
 const group=id('group'),search=id('find');
 groups.forEach(([a,b,n],i)=>group.add(new Option(n+' · '+(b-a)+' 项',i)));
 let page=0;
 function render(){
  const [a,b,n,desc,code]=groups[group.value];
  const q=search.value.trim().toLowerCase();
  const filtered=q?rows.filter(([ix,,name])=>/^\d+$/.test(q)?Number(ix)===Number(q):(name+' '+meaning(+ix,name)).toLowerCase().includes(q)):rows.slice(a,b);
  id('explain').textContent=q?'跨组搜索 · 清空搜索框即可回到分组。':(a<993?'V['+a+':'+b+']':'公式常数')+'　'+desc+'　';
  if(!q){const link=document.createElement('a');link.href='#source';link.textContent='对应代码 ↘';link.onclick=()=>show(code,Math.min(164,code+6));id('explain').append(link)}
  id('entries').replaceChildren();
  for(const [i,,name,val] of filtered.slice(page*10,page*10+10)){
   const tr=document.createElement('tr');
   for(const v of [i,name,val,meaning(+i,name)]){const td=document.createElement('td');td.textContent=v;tr.append(td)}
   id('entries').append(tr)
  }
  id('amount').textContent=filtered.length?(1+page*10)+'–'+Math.min(page*10+10,filtered.length)+' / '+filtered.length:'未找到匹配参数';
  id('prev').disabled=page===0;id('next').disabled=(page+1)*10>=filtered.length;
 }
 id('prev').onclick=()=>{page--;render()};id('next').onclick=()=>{page++;render()};
 group.onchange=()=>{page=0;search.value='';render()};search.oninput=()=>{page=0;render()};render()
}
const example=['import numpy as np','from h9_source import predict, current','','m = np.zeros((64, 64), np.uint8)','m[16:48, 12:52] = 1','Et, Ep, P = predict(m)','Jx, Jy = current(m, branch=0)','print(P.shape, P.max())'].join('\n');
let source='', expanded=false, start=0, end=0;
function show(a=0,b=0){
 start=a;end=b;
 const pre=id('code');pre.replaceChildren();
 id('which').value=[0,1,12,29,94,116].includes(a)?a:1;
 id('literal').hidden=!a;id('literal').textContent=expanded?'收起权重':'展开权重';
 id('copy').textContent=a?'复制完整源码':'复制示例';
 (a?source:example).trimEnd().split('\n').forEach((raw,i)=>{
  const span=document.createElement('span');span.dataset.line=i+1;
  if(i+1>=a&&i+1<=b)span.className='hot';
  let line=a&&i===2&&!expanded?raw.slice(0,raw.indexOf("b'")+2)+'… 8,802 字符，已折叠 …'+raw.slice(raw.indexOf("b'")+2+8802):raw;
  if(line.length>500)span.textContent=line;
  else for(const s of line.split(/(\b(?:def|return|if|else|for|in|from|import|as|lambda|raise|not|or)\b|\b\d+(?:\.\d+)?\b)/)){
   const token=document.createElement(/^\d/.test(s)?'em':/^(def|return|if|else|for|in|from|import|as|lambda|raise|not|or)$/.test(s)?'b':'i');
   token.textContent=s;token.style.fontStyle='normal';span.append(token)
  }
  pre.append(span)
 });
 pre.scrollTop=Math.max(0,(a-2)*parseFloat(getComputedStyle(pre).lineHeight));pre.scrollLeft=0;
}
id('which').onchange=e=>show(+e.target.value);
id('literal').onclick=()=>{expanded=!expanded;show(1)};
id('copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(start?source:example);id('copy').textContent='已复制'}
 catch{ id('copy').textContent='请下载源码或手动复制' }
};
document.querySelectorAll('[data-code]').forEach(a=>a.onclick=()=>show(...a.dataset.code.split(',').map(Number)));
async function get(url){const r=await fetch(url);if(!r.ok)throw Error(url);return r.text()}
show(1);
Promise.all([
 get('cases.json').then(t=>loadLab(JSON.parse(t))),
 get('model/parameter_index.csv').then(loadParams),
 get('model/h9_source.py').then(t=>{source=t;show(start,end)})
]).catch(e=>{id('caption').textContent='部分数据未能加载，请刷新页面或下载复算包。';console.error(e)});
