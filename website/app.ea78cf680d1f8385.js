'use strict';
const methodNames=['density-then-kernel','kernel-then-density','symmetric','euler','exact'];
function numeric(value){const[a,b='1']=String(value).split('/');return Number(a)/Number(b);}
function pointDistance(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1]);}
function flowTraces(config){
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

const INDEX_SHA='69dd0c12fbd51118944bdd15d9ee88267fc9791f96a83c06c82778854495b922';
const $=id=>document.getElementById(id);
const labels={'density-then-kernel':'Density → kernel','kernel-then-density':'Kernel → density','symmetric':'Symmetric split','euler':'Explicit Euler','exact':'Exact combined flow'};
const colors={'density-then-kernel':'#994016','kernel-then-density':'#60586a','symmetric':'#12615e','euler':'#8b2949','exact':'#35283e'};
const state={index:null,groups:new Map(),case:null,traces:null,requested:27,method:'density-then-kernel',step:16,dirty:false,page:0,filtered:[],ticket:0};
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function fmt(value){if(!Number.isFinite(value))return 'Unavailable';if(value===0)return '0';const a=Math.abs(value);return a>=1e5||a<1e-4?value.toExponential(3):Number(value.toPrecision(6)).toString();}
function setView(view){if(!['flow','cohort','evidence'].includes(view))view='flow';document.querySelectorAll('.view').forEach(el=>el.hidden=el.id!==view);document.querySelectorAll('[data-view]').forEach(el=>{if(el.dataset.view===view)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');});if(view==='cohort')renderCohort();}
async function checkedFetch(path,expected){const response=await fetch(path,{cache:'no-store'});if(!response.ok)throw Error(`${path} returned HTTP ${response.status}.`);const bytes=await response.arrayBuffer();const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');if(sha!==expected)throw Error(`${path} failed its release checksum.`);return JSON.parse(new TextDecoder().decode(bytes));}
function failed(error){$('status').hidden=true;$('application').hidden=true;$('failure').hidden=false;$('failure-message').textContent=error.message+' Retry after the connection or release is restored.';}
async function loadCase(id){
 const ticket=++state.ticket;state.requested=id;$('status').textContent=`Loading checked case ${id}…`;$('status').hidden=false;$('failure').hidden=true;$('application').hidden=true;
 try{
  const meta=state.index.rows[id-1];if(!meta||meta.id!==id)throw Error('Choose a saved case from 1 to 4,608.');
  const manifest=state.index.groups[String(meta.variance_id)];
  if(!state.groups.has(meta.variance_id)){const group=await checkedFetch(manifest.path,manifest.sha256);if(group.cases?.length!==768||group.variance_id!==meta.variance_id)throw Error('Unexpected saved-case group.');state.groups.set(meta.variance_id,group);}
  if(ticket!==state.ticket)return;
  const item=state.groups.get(meta.variance_id).cases.find(c=>c.config.id===id);if(!item)throw Error('Saved case is missing from its checked group.');
  const traces=flowTraces(item.config);
  for(const receipt of item.result.receipts){const end=traces.paths[receipt.method].at(-1);if(pointDistance(end,receipt.endpoint)>2e-10*Math.max(1,Math.hypot(...receipt.endpoint)))throw Error('Browser terminal calculation disagrees with the saved result.');}
  state.case=item;state.traces=traces;state.step=item.config.steps;state.dirty=false;
  $('case-id').value=id;$('method').value=state.method;$('scrub').max=item.config.steps;$('input-message').textContent='';
  renderFlow();renderHashes();$('application').hidden=false;$('status').hidden=true;setView(location.hash.slice(1));
 }catch(error){if(ticket===state.ticket)failed(error);}
}
async function start(){try{$('failure').hidden=true;$('status').hidden=false;$('application').hidden=true;state.index=await checkedFetch('data/index.json',INDEX_SHA);if(state.index.rows?.length!==4608||Object.keys(state.index.groups??{}).length!==6)throw Error('Unexpected cohort index.');await loadCase(state.requested);}catch(error){failed(error);}}
function renderHashes(){const group=state.index.groups[String(state.case.config.variance_id)];const hashes={'site index':INDEX_SHA,['selected shard: '+group.path]:group.sha256,'results/study.json':state.index.study_file_sha256,...state.index.seal.files};$('hashes').innerHTML=Object.entries(hashes).map(([path,sha])=>`<dt>${esc(path)}</dt><dd>${sha}</dd>`).join('');}
function renderFlow(){
 const c=state.case.config,r=state.case.result,receipt=r.receipts.find(x=>x.method===state.method);
 $('case-title').textContent=`Case ${c.id} · ${c.name.replaceAll('-',' ')} · covariance ${c.variance_id}`;
 $('case-parameters').textContent=`λ² ${c.lambda_squared} · h ${c.step} · N ${c.steps} · rotation ${c.rotation_id}`;
 $('gaussian-inputs').innerHTML=[['Density mean μ',c.mean],['Kernel anchor x',c.anchor],['Initial point z₀',c.initial],['Principal variances',c.variances],['Rotation cosine / sine',c.rotation_cos_sin],['Exact product center',r.product_center.map(fmt)],['Fixed normalization scale',fmt(r.scale)]].map(([name,value])=>`<dt>${name}</dt><dd class="mono">${esc(Array.isArray(value)?'['+value.join(', ')+']':value)}</dd>`).join('');
 $('receipt-title').textContent=labels[state.method];$('stability').textContent=receipt.strictly_contractive?'Strictly contractive operator':'Noncontractive operator';
 $('saved-error').textContent=fmt(receipt.normalized_error);$('fixed-bias').textContent=fmt(receipt.normalized_fixed_point_bias);$('radius').textContent=fmt(receipt.spectral_radius);
 $('calls').textContent=`${receipt.density_subflows} / ${receipt.kernel_subflows}`+(state.method==='euler'?` · ${receipt.analytic_vector_evaluations} vector evaluations`:'');
 $('proxy-verdict').textContent=receipt.false_small_proxy?'Small proxy is misleading here: the exact product-center displacement exceeds 1%.':receipt.small_proxy?'Small proxy; the exact product-center displacement is also at most 1%.':'Terminal proxy exceeds the authored 1% threshold.';
 const stages=state.method==='symmetric'?['K(h/2)','D(h)','K(h/2)']:state.method==='density-then-kernel'?['D(h)','K(h)']:state.method==='kernel-then-density'?['K(h)','D(h)']:['Euler combined step'];
 $('route-title').textContent=`One ${labels[state.method].toLowerCase()} step`;
 $('route-stages').innerHTML=stages.map((s,i)=>(i?'<span aria-hidden="true">→</span>':'')+`<span class="stage ${s.startsWith('K')?'kernel':''}">${s}</span>`).join('');
 $('route-note').textContent=state.method==='symmetric'?'Half kernel pull, full density flow, half kernel pull. Same density-subflow count as the sequential baseline; no equal-runtime claim.':state.method==='euler'?'One explicit step of the combined vector field. A fixed point may exist even when this operator is unstable.':'The subflows are individually exact. Their ordered composition can still have finite-step bias.';
 $('method-table').innerHTML=r.receipts.map(v=>`<tr class="${v.method===state.method?'selected-row':''}"><td data-label="Method">${labels[v.method]}</td><td data-label="Normalized error">${fmt(v.normalized_error)}</td><td data-label="Fixed-point bias">${fmt(v.normalized_fixed_point_bias)}</td><td data-label="Strict contraction">${v.strictly_contractive?'Yes':'No'}</td><td data-label="Small-proxy diagnosis">${v.false_small_proxy?'Misleading small proxy':v.small_proxy?'Small proxy':'Above threshold'}</td></tr>`).join('');
 $('export-case').disabled=state.dirty;$('method').disabled=state.dirty;$('scrub').disabled=state.dirty;$('first-step').disabled=state.dirty;$('last-step').disabled=state.dirty;
 renderStep();
}
function renderStep(){
 const c=state.case.config,paths=state.traces.paths,k=state.step,p=paths[state.method][k],reference=paths.exact[k];
 $('scrub').value=k;$('step-label').value=`${k} of ${c.steps} · T ${fmt(k*numeric(c.step))}`;
 $('current-position').textContent=`position [${p.map(fmt).join(', ')}]`;
 $('current-error').textContent=`Browser finite-time error / scale: ${fmt(pointDistance(p,reference)/state.case.result.scale)}`;
 $('method-legend').textContent=labels[state.method];$('method-key').style.background=colors[state.method];
 drawPlot();
}
function drawPlot(){
 const c=state.case.config,paths=state.traces.paths,start=$('zoom').checked?Math.max(0,c.steps-8):0;
 const selected=paths[state.method],exact=paths.exact,k=state.step,q=state.case.result.product_center;
 let points=[...selected.slice(start),...exact.slice(start),q,selected[k],exact[k]];
 points=points.map(p=>[p[0]-q[0],p[1]-q[1]]);
 let lo=[0,1].map(i=>Math.min(...points.map(p=>p[i]))),hi=[0,1].map(i=>Math.max(...points.map(p=>p[i])));
 const span=Math.max(hi[0]-lo[0],hi[1]-lo[1],1e-9);const mid=lo.map((v,i)=>(v+hi[i])/2);
 lo=mid.map(x=>x-span*.62);hi=mid.map(x=>x+span*.62);
 const px=p=>[82+(p[0]-q[0]-lo[0])/(hi[0]-lo[0])*352,330-(p[1]-q[1]-lo[1])/(hi[1]-lo[1])*280];
 const coord=p=>px(p).map(x=>x.toFixed(3)).join(',');
 const extent=Math.max(...lo.map(Math.abs),...hi.map(Math.abs));const exponent=extent>1e4||extent<1e-3?Math.floor(Math.log10(extent)):0;const axisScale=10**exponent;const tick=v=>Number((v/axisScale).toPrecision(3)).toString();const axisUnit=exponent?' (×10^'+exponent+')':'';const lines=[];
 for(let i=0;i<=4;i++){const xx=82+i*88,yy=330-i*70;lines.push(`<path d="M${xx} 50V330 M82 ${yy}H434" stroke="#d3c9d1" stroke-width="1"/><text x="${xx}" y="353" text-anchor="middle" font-size="17" fill="#60586a">${tick(lo[0]+i*(hi[0]-lo[0])/4)}</text><text x="75" y="${yy+5}" text-anchor="end" font-size="17" fill="#60586a">${tick(lo[1]+i*(hi[1]-lo[1])/4)}</text>`);}
 const[tx,ty]=px(q),[sx,sy]=px(selected[k]),[ex,ey]=px(exact[k]);
 $('flow-plot').innerHTML=`<svg viewBox="0 0 480 395" role="img" aria-labelledby="chart-title chart-desc"><title id="chart-title">${esc(labels[state.method])} versus exact finite-time trajectory, case ${c.id}</title><desc id="chart-desc">${$('zoom').checked?'Final eight-step region.':'Full trajectory.'} Axes show displacement from the product center in arbitrary units; listed point positions are absolute coordinates. Displayed step ${k}. Selected point ${selected[k].map(fmt).join(', ')}; exact point ${exact[k].map(fmt).join(', ')}. Product center ${q.map(fmt).join(', ')}.</desc>${lines.join('')}<text x="258" y="383" text-anchor="middle" font-size="18" fill="#35283e">Δ Position 1${axisUnit}</text><text x="20" y="29" font-size="18" fill="#35283e">Δ Position 2${axisUnit}</text><polyline points="${exact.slice(start).map(coord).join(' ')}" fill="none" stroke="#35283e" stroke-width="2.5" stroke-dasharray="6 5"/><polyline points="${selected.slice(start).map(coord).join(' ')}" fill="none" stroke="${colors[state.method]}" stroke-width="3"/><path d="M${tx} ${ty-7}l7 7-7 7-7-7Z" fill="#fff9f2" stroke="#35283e" stroke-width="2"/><circle cx="${ex}" cy="${ey}" r="6" fill="#fff9f2" stroke="#35283e" stroke-width="2"/><circle cx="${sx}" cy="${sy}" r="5" fill="${colors[state.method]}"/></svg>`;
 $('plot-note').textContent=`${$('zoom').checked?'Plot fits the final eight steps plus the displayed points and product center.':'Plot fits both paths and the product center.'} Axes show displacement from the product center and rescale between cases and methods. Full trajectory remains in the export; numerical positions are listed beside the plot.`;
}
function filteredRows(){const search=$('search').value.trim().toLowerCase(),filter=$('filter').value;return state.index.rows.filter(r=>{const match={all:true,lower:r.verdict==='lower',tie:r.verdict==='tie',higher:r.verdict==='higher',euler:!r.euler_contractive,'baseline-small':r.baseline_false_small,'symmetric-small':r.symmetric_false_small,'exact-small':r.exact_false_small}[filter];return match&&(!search||`${r.id} ${r.geometry} covariance ${r.variance_id}`.includes(search));});}
function renderCohort(){state.filtered=filteredRows();const pages=Math.max(1,Math.ceil(state.filtered.length/12));state.page=Math.min(state.page,pages-1);const rows=state.filtered.slice(state.page*12,(state.page+1)*12);$('cohort-count').textContent=`${state.filtered.length.toLocaleString()} matching cases of 4,608`;const columns=['Case / geometry','λ² / h / N','Baseline error','Symmetric error','Comparison','Inspect'];$('cohort-table').innerHTML=rows.length?`<table><caption>All errors are normalized. Open a saved case to inspect its inputs and exact reference.</caption><thead><tr>${columns.map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${[`${r.id} · ${r.geometry}`,`${r.lambda_squared} / ${r.step} / ${r.steps}`,fmt(r.baseline_error),fmt(r.symmetric_error),r.verdict,`<button class="table-link" data-case="${r.id}" aria-label="Open case ${r.id}">Open</button>`].map((v,i)=>`<td data-label="${columns[i]}">${v}</td>`).join('')}</tr>`).join('')}</tbody></table>`:'<h2>No matching cases.</h2><p>Clear the search or select another decision filter.</p>';$('page-label').textContent=`Page ${state.page+1} of ${pages}`;$('previous').disabled=state.page===0;$('next').disabled=state.page===pages-1;$('export-cohort').disabled=!rows.length;}
function download(name,text,type){const blob=new Blob([text],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function exportCase(){if(state.dirty)return;const c=state.case.config,manifest=state.index.groups[String(c.variance_id)];const payload={schema:'splitstep-export-v1',saved_case:state.case,browser:{mode:'computed trajectory from authored inputs; no learned model',method:state.method,displayed_step:state.step,trajectory:state.traces.paths[state.method],exact_trajectory:state.traces.paths.exact,current_position:state.traces.paths[state.method][state.step]},hashes:{site_index:INDEX_SHA,selected_shard:manifest.sha256,raw_study:state.index.study_file_sha256,...state.index.seal.files},sources:{paper:'https://openaccess.thecvf.com/content/WACV2026/html/Thamizharasan_Mean-Shift_Distillation_for_Diffusion_Mode_Seeking_WACV_2026_paper.html',repository_pin:'e32939d7e08969708d348625709a581cb0807a9c'},limits:'Autonomous Gaussian flow with exact subflows. Not a diffusion-model reproduction, mode certificate or image-quality result.'};download(`splitstep-case-${c.id}-${state.method}-step-${state.step}.json`,JSON.stringify(payload,null,2)+'\n','application/json');}
function exportCSV(){const columns=['id','variance_id','rotation_id','geometry','lambda_squared','step','steps','verdict','baseline_error','symmetric_error','euler_contractive','baseline_false_small','symmetric_false_small','exact_false_small'];const quote=v=>'"'+String(v).replaceAll('"','""')+'"';download('splitstep-filtered.csv',[columns.join(','),...state.filtered.map(r=>columns.map(k=>quote(r[k])).join(','))].join('\r\n')+'\r\n','text/csv');}
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>{location.hash=b.dataset.view;}));window.addEventListener('hashchange',()=>{if(state.case)setView(location.hash.slice(1));});
$('retry').addEventListener('click',()=>{state.groups.clear();start();});
$('case-form').addEventListener('submit',event=>{event.preventDefault();const id=Number($('case-id').value);if(!Number.isInteger(id)||id<1||id>4608){$('input-message').textContent='Enter a saved case number from 1 to 4,608.';return;}loadCase(id);});
$('case-id').addEventListener('input',()=>{state.dirty=true;$('input-message').textContent='Load the entered case before changing or exporting its trajectory.';for(const id of ['method','scrub','first-step','last-step','export-case'])$(id).disabled=true;});
$('method').addEventListener('change',()=>{state.method=$('method').value;renderFlow();});$('scrub').addEventListener('input',()=>{state.step=Number($('scrub').value);renderStep();});$('first-step').addEventListener('click',()=>{state.step=0;renderStep();});$('last-step').addEventListener('click',()=>{state.step=state.case.config.steps;renderStep();});$('zoom').addEventListener('change',drawPlot);$('export-case').addEventListener('click',exportCase);
for(const id of ['filter','search'])$(id).addEventListener(id==='filter'?'change':'input',()=>{state.page=0;renderCohort();});$('previous').addEventListener('click',()=>{state.page--;renderCohort();});$('next').addEventListener('click',()=>{state.page++;renderCohort();});$('export-cohort').addEventListener('click',exportCSV);$('cohort-table').addEventListener('click',async event=>{const button=event.target.closest('[data-case]');if(!button)return;await loadCase(Number(button.dataset.case));location.hash='flow';setView('flow');$('case-id').focus();});
start();
