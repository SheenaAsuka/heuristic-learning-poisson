(() => {
'use strict';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
let lang=new URL(location).searchParams.get('lang');
try {
 if(!['zh','en'].includes(lang)) lang=sessionStorage.getItem('hl-language');
 sessionStorage.setItem('hl-language',lang==='zh'?'zh':'en');
} catch {}
const zh=lang==='zh', t=(a,b)=>zh?b:a;
document.documentElement.lang=zh?'zh-CN':'en';
if(zh){
 document.title=$('#workbench')?'5 GHz 贴片天线方向图 · Heuristic Learning':'Heuristic Learning 在电磁场中的应用';
 all('[data-zh]').forEach(e=>e.textContent=e.dataset.zh);
 all('[data-alt]').forEach(e=>e.alt=e.dataset.alt);
 all('[data-paper]').forEach(e=>e.href=e.href.replace('.md','.zh-CN.md'));
}
all('a[href]').forEach(a=>{
 if(a.dataset.lang || a.getAttribute('href').startsWith('#') || a.hasAttribute('download'))return;
 const u=new URL(a.href);
 if(u.origin===location.origin && zh){u.searchParams.set('lang','zh');a.href=u}
});
function languageLinks(){
 all('[data-lang]').forEach(a=>{
  let u=new URL(location);u.searchParams.set('lang',a.dataset.lang);a.href=u;
  if(a.dataset.lang===t('en','zh'))a.setAttribute('aria-current','page');
 });
}
languageLinks();window.addEventListener('hashchange',languageLinks);
const pi=Math.PI;
function palette(str){
 const nodes=str.split(' ').map(x=>x.match(/../g).map(y=>parseInt(y,16))),rgb=[];
 for(let i=0;i<256;i++){const x=(nodes.length-1)*i/255,k=Math.min(nodes.length-2,Math.floor(x));
  for(let j=0;j<3;j++)rgb.push(Math.round(nodes[k][j]*(1-x+k)+nodes[k+1][j]*(x-k)));
 }return rgb;
}
const sea=palette('162d85 125cc5 1b92cd 00b2b6 20c58d 91d047 e0df51 fbb539 f57928 e3391f b41726');
function cubic(a,b,c,d,x){return b+.5*x*(c-a+x*(2*a-5*b+4*c-d+x*(3*(b-c)+d-a)))}
// Smooth geometry is for display only. Metrics use the original 19 by 24 grid.
function mesh(P,f=3){
 const n=18*f,m=24*f,W=m+1,z=new Float32Array((n+1)*W*6);
 const row=(i,k,x)=>{let r=24*Math.max(0,Math.min(18,i)),p=l=>P[r+(k+l+24)%24];
  return cubic(p(-1),p(0),p(1),p(2),x)};
 for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){
  const k=(i*W+j)*6,th=i*pi/n,ph=j*2*pi/m,u=Math.floor(i/f),b=i/f-u;
  const v=l=>row(u+l,Math.floor(j/f),j%f/f);
  const r=Math.sqrt(Math.min(1,Math.max(.00004,cubic(v(-1),v(0),v(1),v(2),b))));
  z[k]=r*Math.sin(th)*Math.cos(ph);z[k+1]=r*Math.sin(th)*Math.sin(ph);z[k+2]=r*Math.cos(th);
 }
 for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){
  let k=(i*W+j)*6;if(i===0||i===n){z[k+5]=i===0?1:-1;continue}
  const x=(i*W+(j+1)%m)*6,y=(i*W+(j+m-1)%m)*6;
  for(let h=0;h<3;h++){
   let a=(h+1)%3,b=(h+2)%3;
   z[k+h+3]=(z[k+6*W+a]-z[k-6*W+a])*(z[x+b]-z[y+b])-(z[k+6*W+b]-z[k-6*W+b])*(z[x+a]-z[y+a]);
  }
  const len=Math.hypot(z[k+3],z[k+4],z[k+5])||1;
  for(let l=3;l<6;l++)z[k+l]/=len;
 }return {z,n,m,f};
}
function draw(o){
  const S=o.size, M=S*S, pix=new Uint8ClampedArray(4*M),out=new Uint32Array(pix.buffer,pix.byteOffset,M);
  const dep=new Float32Array(M);dep.fill(-12345);
  const {z,n,m,f:step}=o.data,N=(m+1)*(n+1),W=m+1;
  const v=new Float64Array(6*N);
  let c=Math.cos(o.az),s=Math.sin(o.az),C=Math.cos(o.el),T=Math.sin(o.el),r=o.zoom*S*.5;
  const g=o.cx*S,h=o.cy*S;
  for(let k=0;k<N;k++){
    let j=6*k;
    let x=z[j],y=z[j+1],t=z[j+2],u=c*x+s*y;
    v[j]=g+r*(-s*x+c*y);v[j+1]=h+r*(T*u-C*t);v[j+2]=r*(C*u+T*t);
    const nx=z[j+3],ny=z[j+4],nz=z[j+5],a=c*nx+s*ny;
    let b=-s*nx+c*ny, d=-T*a+C*nz, f=C*a+T*nz;
    const lam=Math.max(0,-.49*b+.60*d+.63*f),sp=Math.pow(Math.max(0,-.26*b+.33*d+.90*f),24);
    const light=.82+.22*lam-.12*(1-Math.abs(f));
    let p=x*x+y*y+t*t,idx=Math.max(0,Math.min(255,Math.floor(255*p+.5)));
    for(let i=0;i<3;i++)v[j+i+3]=Math.min(255,o.col[3*idx+i]*light+sp*35+4);
  }
  function triangle(i,j,k,id,dir){
    let x0=v[i],y0=v[i+1],x1=v[j],y1=v[j+1],x2=v[k],y2=v[k+1];
    let lo=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),hi=Math.min(S-1,Math.floor(Math.max(x0,x1,x2)));
    let bot=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),top=Math.min(S-1,Math.floor(Math.max(y0,y1,y2)));
    let ax=x1-x0,ay=y1-y0,bx=x2-x0,by=y2-y0,D=ax*by-ay*bx;
    if(Math.abs(D)<1e-10)return;
    let p=by/D,q=-bx/D,u=-ay/D,t=ax/D,z0=v[i+2],z1=v[j+2]-z0,z2=v[k+2]-z0;
    const grx=Math.min(.22,.63*Math.sqrt(p*p+q*q)),gry=Math.min(.22,.63*Math.sqrt(u*u+t*t));
    let col=id%m,row=(id/m)|0;
    const l=(col+(dir<0))%step===0,horiz=(row+(dir<0))%step===0,l2=(col+(dir>0))%step===0,h2=(row+(dir>0))%step===0;
    for(let y=bot;y<=top;y++){
      let a=(lo-x0)*p+(y-y0)*q,b=(lo-x0)*u+(y-y0)*t,ptr=lo+y*S;
      for(let x=lo;x<=hi;x++,a+=p,b+=u,ptr++){
        if(a<-1e-6||b<-1e-6||a+b>1.000001)continue;
        let d=z0+a*z1+b*z2;
        if(d<dep[ptr])continue;
        dep[ptr]=d;
        let w=1-a-b;
        let f=1;
        if((l&&a<grx)||(horiz&&b<gry)||(l2&&a>1-grx)||(h2&&b>1-gry))f=.77;
        let R=(w*v[i+3]+a*v[j+3]+b*v[k+3])*f;
        let G=(w*v[i+4]+a*v[j+4]+b*v[k+4])*f;
        let B=(w*v[i+5]+a*v[j+5]+b*v[k+5])*f;
        out[ptr]=0xff000000|((B|0)<<16)|((G|0)<<8)|(R|0);
      }
    }
  }
  for(let y=0;y<n;y++)for(let x=0;x<m;x++){
    let i=(y*W+x)*6;
    triangle(i,i+6,i+W*6,x+y*m,1);
    triangle(i+(W+1)*6,i+W*6,i+6,x+y*m,-1);
  }
  return pix;
}

function sphere(cv,data,az,el,zoom=.87,cx=.5,cy=.52){
 const S=cv.width;const g=cv.getContext('2d');
 const pix=draw({size:S,az:az*pi/180,el:el*pi/180,zoom,cx,cy,col:sea,data});
 g.putImageData(new ImageData(pix,S,S),0,0);
}
const git="https://github.com/SheenaAsuka/heuristic-learning-poisson";
const get=async(url,type='json')=>{const r=await fetch(url);if(!r.ok)throw new Error(url+' '+r.status);return r[type]()};
window.HL={$,all,t,zh,languageLinks,mesh,sphere,sea,palette,git,get};
if(!$('#orb')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
const figure=$('#orb'),stream=$('#stream');
figure.width=stream.width=1100;figure.height=stream.height=440;
const fg=figure.getContext('2d'),g=stream.getContext('2d');
let visible=false,running=false;
const buf=document.createElement('canvas');buf.width=buf.height=382;
Promise.all([get('patch/engine/hero.json'),get('patch/engine/paths.json')]).then(([power,lines])=>{
 const m=mesh(power,4);
 let last=0;
 function paint(time){
  if(!visible){running=false;return}
  if(time-last>=67){
   last=time;g.clearRect(0,0,1100,440);
   for(let i=0;i<lines.length;i++){
    const path=lines[i];
    for(let j=0;j<8;j++){
     let u=((time/4300+i*.41+1-j*.01)%1)*(path.length-1),v=Math.floor(u);
     const xy=h=>path[v][h]*(1-u+v)+path[v+1][h]*(u-v);
     g.fillStyle='rgba(255,255,245,'+(.9-j*.1)+')';
     g.beginPath();g.arc(xy(0),xy(1),4.1-j*.32,0,pi*2);g.fill();
    }
   }
   sphere(buf,m,34+time*.008,23,.97,.5,.57);
   fg.fillStyle='#eaf0fa';fg.fillRect(599,0,395,389);fg.drawImage(buf,604,14);
  }
  requestAnimationFrame(paint);
 }
 new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;
  if(visible&&!running){running=true;requestAnimationFrame(paint)}
 }).observe(figure);
}).catch(()=>{}); // Static figures remain available offline.
})();
