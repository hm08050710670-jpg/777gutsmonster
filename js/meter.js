// Transparent game UI layer. No dependencies. Call glassMeter(canvas,max,current,hex).
function glassMeter(canvas,n,v,hex){
 const s=canvas.width=canvas.height=256,c=canvas.getContext('2d'),img=c.createImageData(s,s),data=img.data;
 const base=hex.match(/\w\w/g).map(x=>parseInt(x,16)),step=2*Math.PI/n;
 for(let y=0;y<s;y++)for(let x=0;x<s;x++){
  let dx=x-127.5,dy=y-127.5,r=Math.hypot(dx,dy),a=(Math.atan2(dx,-dy)+2*Math.PI)%(2*Math.PI),i=Math.floor(a/step);
  let u=r-99,w=n===1?-99:11-99*Math.min(a%step,step-a%step);
  let d=Math.hypot(Math.max(0,Math.abs(u)-14),Math.max(0,w))+Math.min(0,Math.max(Math.abs(u)-14,w))-11;
  if(d>=.5)continue;
  const lit=i<v,b=lit?base:[73,92,102],g=(x,h)=>Math.exp(-(x*x)/(h*h)),l=-(dx*.46+dy*.89)/r;
  const shine=g(u-15,3)*Math.pow(Math.max(0,l),7)+g(u+16,3)*Math.pow(Math.max(0,-l),6);
  const white=shine*1.45+g(d+3,1.45)*(.42+.29*l)+g(d+7,3)*.1;
  const power=(.56+.48*g(u-11,11)+.7*g(u+17,6)+.23*l*u/25+.19*g(d+6,3))*(1-.65*g(d,2));
  const p=(y*s+x)*4;
  for(let j=0;j<3;j++)data[p+j]=b[j]*power+255*white;
  data[p+3]=255*Math.min(1,.5-d)
 }
 c.putImageData(img,0,0)
}
