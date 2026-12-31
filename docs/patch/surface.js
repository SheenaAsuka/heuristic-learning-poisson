const pi=Math.PI, cos=Math.cos,sin=Math.sin,rad=pi/180;
function show3D(cv,vals,state,az,el){
 const size=Math.max(cv.getBoundingClientRect().width,150),res=window.devicePixelRatio||1;
 cv.width=cv.height=Math.round(size*res);
 const g=cv.getContext('2d'),mid=size/2,r=size*.426;
 g.scale(res,res);
 const a=az.value*rad,h=el.value*rad;
 function map(x,y,z){
   const w=x*cos(a)+y*sin(a);
   return [mid+r*(y*cos(a)-x*sin(a)),mid+r*(w*sin(h)-z*cos(h)),w*cos(h)+z*sin(h)];
 }
 const pts=[],faces=[];
 for(let i=0;i<19;i++)for(let j=0;j<24;j++){
   const t=i*pi/18,p=j*pi/12,v=vals[i*24+j]/255;
   pts.push([...map(v*sin(t)*cos(p),v*sin(t)*sin(p),v*cos(t)),v]);
 }
 for(let i=0;i<18;i++)for(let j=0;j<24;j++){
   let n=i*24+j,n1=i*24+(j+1)%24;
   for(const tri of [[n,n1,n+24],[n1,n1+24,n+24]]){
     const q=tri.map(k=>pts[k]);
     faces.push([q[0][2]+q[1][2]+q[2][2],q,(q[0][3]+q[1][3]+q[2][3])/3]);
   }
 }
 g.strokeStyle=state.border;g.lineWidth=1;
 g.beginPath();g.arc(mid,mid,r,0,pi*2);g.stroke();
 for(const [x,y,z] of [[1,0,0],[0,1,0],[0,0,1]]){
   g.beginPath();g.moveTo(...map(-x,-y,-z).slice(0,2));g.lineTo(...map(x,y,z).slice(0,2));g.stroke();
 }
 faces.sort((u,v)=>u[0]-v[0]);
 for(const [,q,v] of faces){
   g.fillStyle=state.ramp[Math.round(v*100)];
   g.beginPath();g.moveTo(q[0][0],q[0][1]);g.lineTo(q[1][0],q[1][1]);g.lineTo(q[2][0],q[2][1]);g.closePath();
   g.fill();g.lineWidth=.48;g.strokeStyle=g.fillStyle;g.stroke();
   g.globalAlpha=.20;g.strokeStyle=state.ink;g.stroke();g.globalAlpha=1;
 }
 g.fillStyle=state.ink;g.font='12px system-ui';g.textAlign='center';g.textBaseline='middle';
 for(const [label,point] of [['x',map(1.09,0,0)],['y',map(0,1.09,0)],['z',map(0,0,1.09)]]){
   if(Math.abs(point[2])<1.04)g.fillText(label,point[0],point[1]);
 }
}
