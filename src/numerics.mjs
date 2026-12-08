export const methodNames=['density-then-kernel','kernel-then-density','symmetric','euler','exact'];
export function numeric(value){const[a,b='1']=String(value).split('/');return Number(a)/Number(b);}
export function pointDistance(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1]);}
export function flowTraces(config){
 const[c,s]=config.rotation_cos_sin.map(numeric);
 const into=v=>[c*numeric(v[0])+s*numeric(v[1]),-s*numeric(v[0])+c*numeric(v[1])];
 const out=v=>[c*v[0]-s*v[1],s*v[0]+c*v[1]];
 const mu=into(config.mean),x=into(config.anchor),z0=into(config.initial);
 const a=config.variances.map(v=>1/numeric(v)),b=1/numeric(config.lambda_squared),h=numeric(config.step);
 const q=a.map((v,i)=>(v*mu[i]+b*x[i])/(v+b));
 const paths={};
 for(const method of methodNames){
  let z=z0.slice();const path=[out(z)];
  for(let step=1;step<=config.steps;step++){
   z=z.map((value,i)=>{
    const rd=Math.exp(-h*a[i]),rk=Math.exp(-h*b),half=Math.exp(-h*b/2);
    if(method==='density-then-kernel')return x[i]+rk*(mu[i]+rd*(value-mu[i])-x[i]);
    if(method==='kernel-then-density')return mu[i]+rd*(x[i]+rk*(value-x[i])-mu[i]);
    if(method==='symmetric')return x[i]+half*(mu[i]+rd*(x[i]+half*(value-x[i])-mu[i])-x[i]);
    if(method==='euler')return value+h*(-a[i]*(value-mu[i])-b*(value-x[i]));
    return q[i]+Math.exp(-step*h*(a[i]+b))*(z0[i]-q[i]);
   });
   path.push(out(z));
  }
  paths[method]=path;
 }
 return {paths,center:out(q),scale:Math.max(pointDistance(config.mean.map(numeric),config.anchor.map(numeric)),pointDistance(config.initial.map(numeric),config.anchor.map(numeric)),Math.sqrt(Math.max(...config.variances.map(numeric))))};
}
