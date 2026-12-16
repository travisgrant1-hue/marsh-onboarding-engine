/* ---------- partner portal: calm, one thing at a time ---------- */
let pSel=null,pTab='overview',dqStep={},pShowIdx=false,pDetails=false;
const PTABS=[['overview','Overview'],['portfolio','Portfolio'],['performance','Performance'],['documents','Documents']];
function portalShell(){
  $('#crumb').innerHTML='<span class="pp-brand">MARSH</span><span class="pp-crumb">Partner portal</span>';
}
function ppNext(m){
  const d=m.ddq,lv=(m.models||[]).filter(v=>v.status==='Shared with adviser').pop();
  if(d&&d.status==='Sent')return {t:'Complete the due-diligence questionnaire',s:'About 15 minutes. You can stop and come back at any time.',b:'Start',tab:'documents'};
  if(lv)return {t:`Review your portfolio design (version ${lv.v})`,s:'Comment, ask for a change, or approve it.',b:'Review',tab:'portfolio'};
  if(m.stage>=6)return {t:'Nothing needed from you right now',s:'Your portfolios are live. We’ll be in touch before each review.',b:null};
  return {t:PASK[m.stage],s:'Your Marsh contact will be in touch about this step.',b:null};
}
const ppState=k=>[['Not started','pp-dim','○'],['In progress','pp-amb','●'],['Done','pp-ok','✓'],['Needs attention','pp-bad','!']][k||0];
function ppOverview(m){
  const n=ppNext(m),g=m.integ||{};
  const done=STAGES.map((x,i)=>i<m.stage?{t:PSTAGE[i],d:((m.approvals||{})[i]||{}).at}:null).filter(Boolean).reverse().slice(0,4);
  return `<div class="pp-card pp-next"><div><p class="pp-eyebrow">Your next step</p><h2>${esc(n.t)}</h2><p class="pp-muted">${esc(n.s)}</p></div>${n.b?`<button class="pp-btn" data-x="ptab" data-t="${n.tab}" data-m="${esc(m.id)}">${esc(n.b)}</button>`:''}</div>
  <div class="pp-grid"><div class="pp-card"><h2>Set-up</h2>${CONN.filter(c=>c.ext).map(c=>{const s=ppState(g[c.k]);return `<div class="pp-row"><span>${esc(c.n.replace(' and confirmations','').replace('Holdings and data feed','Daily data feed'))}</span><span class="${s[1]}">${s[2]} ${s[0]}</span></div>`}).join('')}</div>
   <div class="pp-card"><h2>Done so far</h2>${done.length?done.map(x=>`<div class="pp-row"><span>${esc(x.t)}</span><span class="pp-muted">${x.d?esc(fmtD(parseD(x.d))):'Complete'}</span></div>`).join(''):'<p class="pp-muted" style="margin-top:12px">Your first milestone is on its way.</p>'}</div></div>
  <div class="pp-card pp-contact"><span class="av" style="width:44px;height:44px;font-size:15px">${esc(ini(m.owner))}</span><div><b>${esc(m.owner||'Marsh Investments')}</b><div class="pp-muted">Your contact at Marsh Investments</div></div></div>`;
}
function ppPortfolio(m){
  const V=m.models||[],k=esc(m.id);
  if(!V.length)return `<div class="pp-card"><h2>Your portfolio</h2><p class="pp-muted">Your portfolio design will appear here as soon as it’s ready for you to review.</p></div>`;
  const v=selV[m.id]??V[V.length-1].v,cur=V.find(x=>x.v===v)||V[V.length-1],prev=V.find(x=>x.v===cur.v-1),mx=Math.max(...cur.alloc.map(a=>a[1]));
  const th=comments.filter(c=>c.mid===m.id&&c.v===cur.v).sort((a,b)=>String(a.at).localeCompare(String(b.at)));
  const stat=cur.status==='Shared with adviser'?'Ready for your review':cur.status==='Adviser approved'?'Approved':cur.status;
  const mod=liveModel(m),act=m.actual||{},tl=m.tol||2,br=mod&&m.stage>=4?mod.alloc.filter(([a,t])=>Math.abs((act[a]??t)-t)>tl).length:0,lt=(m.trades||[]).slice(-1)[0];
  return `<div class="pp-card"><div class="pp-head"><div><h2>Portfolio design</h2><p class="pp-muted">Version ${cur.v} · ${esc(stat)} · ${esc(fmtD(parseD(cur.at)))}</p></div>${V.length>1?`<div class="pp-seg pp-seg-sm">${V.map(x=>`<button class="${x.v===cur.v?'on':''}" data-x="selv" data-m="${k}" data-v="${x.v}">v${x.v}</button>`).join('')}</div>`:''}</div>
   <div class="pp-alloc">${cur.alloc.map(([a,w])=>{const p=prev&&prev.alloc.find(x=>x[0]===a);const d=p?+(w-p[1]).toFixed(1):0;return `<div class="pp-arow"><span>${esc(a)}</span><div class="pp-bar"><i style="width:${(w/mx*100).toFixed(1)}%"></i></div><b>${w}%</b><em>${d?(d>0?'+':'')+d:''}</em></div>`}).join('')}</div>
   ${cur.note?`<p class="pp-note"><b>What changed.</b> ${esc(cur.note)}</p>`:''}
   ${cur.status==='Shared with adviser'?`<div style="margin-top:20px"><button class="pp-btn" data-x="apprmodel" data-m="${k}" data-v="${cur.v}">Approve this design</button></div>`:''}</div>
  <div class="pp-card"><h2>Your feedback</h2>${th.length?th.map(c=>`<div class="pp-msg ${c.side==='partner'?'me':''}"><div>${esc(c.text)}</div><small>${esc(c.side==='partner'?'You':'Marsh Investments')}${c.kind!=='Comment'?' · '+esc(c.kind):''}${c.asset&&c.asset!=='Whole model'?' · '+esc(c.asset):''} · ${esc(fmtS(c.at))}</small></div>`).join(''):'<p class="pp-muted">Anything you’d like changed? Tell us here and the investment team will reply.</p>'}
   <textarea class="cbox pp-input" id="txt_${k}" rows="3" placeholder="Write a comment…"></textarea>
   <div class="pp-compose"><select id="kind_${k}" class="pp-select" aria-label="Type"><option>Comment</option><option>Change request</option></select><select id="ass_${k}" class="pp-select" aria-label="About"><option>Whole model</option>${cur.alloc.map(a=>`<option>${esc(a[0])}</option>`).join('')}</select><button class="pp-btn" data-x="post" data-m="${k}" data-v="${cur.v}">Send</button></div></div>
  ${m.stage>=4&&mod?`<div class="pp-card"><h2>Trading</h2><div class="pp-row"><span>Your portfolios against their ranges</span><span class="${br?'pp-amb':'pp-ok'}">${br?'● '+br+' outside range':'✓ All within range'}</span></div>${lt?`<div class="pp-row"><span>Latest rebalance</span><span>${esc(lt.status)}</span></div>`:''}</div>`:''}`;
}
function ppPerformance(m){
  const P=perfFor(m),k=esc(m.id);
  if(!P)return `<div class="pp-card"><h2>Performance</h2><p class="pp-muted">Performance appears once your portfolio design is agreed.</p></div>`;
  const ps=stats(P.port),ob=stats(P.B.cpi),q=quartile(P,60),sel=(m.bench&&m.bench.sel)||['comp','peer'];
  const rows=[['Your model',P.port],['CPI + '+P.cp+'% objective',P.B.cpi],...BENCH.filter(b=>sel.includes(b.k)).map(b=>[b.n,P.B[b.k]])];
  return `<div class="pp-card"><h2>How the model has performed</h2><p class="pp-muted">Five years to ${fmtD(P.S.dates[P.S.months])}, after fees</p>
   <div class="pp-stats"><div class="pp-stat"><b>${pct(ps.y5)}</b><span>a year</span></div><div class="pp-stat"><b class="${ps.y5>=ob.y5?'pp-ok':'pp-bad'}">${pp(ps.y5-ob.y5)}</b><span>versus CPI + ${P.cp}%</span></div><div class="pp-stat"><b>${QN[q.q-1]}</b><span>quartile of peers</span></div></div>
   <div class="fig bfig" id="bfig_${k}" style="height:260px;margin-top:20px"></div>
   <div class="pp-links"><button class="pp-link" data-x="pidx" data-m="${k}">${pShowIdx?'Hide comparisons':'Compare with an index'}</button><button class="pp-link" data-x="pdet" data-m="${k}">${pDetails?'Hide details':'Show details'}</button></div>
   ${pShowIdx?`<div class="pp-chips">${BENCH.map(b=>`<button class="${sel.includes(b.k)?'on':''}" data-x="bench" data-m="${k}" data-b="${b.k}" aria-pressed="${sel.includes(b.k)}">${esc(b.n)}</button>`).join('')}</div>`:''}
   ${pDetails?`<div class="scroll"><table class="tbl mono" style="margin-top:12px"><thead><tr><th style="font-family:inherit">Series</th><th>1 yr</th><th>3 yrs p.a.</th><th>5 yrs p.a.</th></tr></thead><tbody>${rows.map(([n,r])=>{const s=stats(r);return `<tr><td style="font-family:inherit">${esc(n)}</td><td>${pct(s.y1)}</td><td>${pct(s.y3)}</td><td>${pct(s.y5)}</td></tr>`}).join('')}</tbody></table></div>`:''}
   <p class="pp-foot">Model returns after fees; your clients’ own returns will differ. Figures in this preview are simulated.</p></div>`;
}
function ppField(m,[id,l,t]){
  const a=(m.ddq||{}).a||{},k=esc(m.id),v=a[id]??'';
  const yn=(fid,val)=>`<div class="pp-yn">${['Yes','No'].map(o=>`<label><input type="radio" name="yn_${k}_${fid}" data-dq="${fid}" data-m="${k}" value="${o}" ${val===o?'checked':''}><span>${o}</span></label>`).join('')}</div>`;
  if(t==='ynd')return `<div class="pp-q"><p>${esc(l)}</p>${yn(id,v)}<input class="pp-input" type="text" data-dq="${id}_d" data-m="${k}" value="${esc(a[id+'_d']??'')}" placeholder="Details (optional)"></div>`;
  if(t==='pi')return `<div class="pp-q"><p>${esc(l)}</p><div class="pp-compose" style="margin-top:0"><input class="pp-input" type="number" min="0" step="0.5" data-dq="pi_lim" data-m="${k}" value="${esc(a.pi_lim??'')}" placeholder="Limit per claim ($m)" style="max-width:220px"><span class="pp-muted">Covers AFCA awards?</span>${yn('pi_afca',a.pi_afca)}</div><input class="pp-input" type="text" data-dq="pi_d" data-m="${k}" value="${esc(a.pi_d??'')}" placeholder="Insurer, aggregate limit, excess"></div>`;
  return `<div class="pp-q"><p>${esc(l)}</p><input class="pp-input" type="text" data-dq="${id}" data-m="${k}" value="${esc(v)}"></div>`;
}
function ppDocuments(m){
  const d=m.ddq,k=esc(m.id),sg=m.sign||{};
  let out='';
  if(d&&d.status==='Sent'){
    const st=Math.min(dqStep[m.id]||0,DDQ.length),a=d.a||{},filled=DDQ_Q.filter(q=>ddqAnswered(q,a)).length;
    if(st<DDQ.length){const [g,qs]=DDQ[st];const secDone=qs.every(q=>ddqAnswered(q,a));
      out+=`<div class="pp-card"><p class="pp-eyebrow">Due-diligence questionnaire · Section ${st+1} of ${DDQ.length}</p><h2>${esc(g.replace(/^[A-G]\. /,''))}</h2><div class="pp-bar" style="margin:14px 0 6px"><i style="width:${filled/DDQ_N*100}%"></i></div><p class="pp-muted">${filled} of ${DDQ_N} answered · your answers save as you go</p>${qs.map(q=>ppField(m,q)).join('')}
       <div class="pp-nav">${st?`<button class="pp-btn sec" data-x="ddqstep" data-d="-1" data-m="${k}">Back</button>`:'<span></span>'}<button class="pp-btn" data-x="ddqstep" data-d="1" data-m="${k}">${st===DDQ.length-1?'Review and sign':'Next'}${secDone?'':' '}</button></div></div>`}
    else{const left=DDQ_N-filled,ok=!left&&a.att==='Yes'&&String(a.att_name||'').trim();
      out+=`<div class="pp-card"><p class="pp-eyebrow">Due-diligence questionnaire · Sign and submit</p><h2>${left?left+' question'+(left>1?'s':'')+' still to answer':'All questions answered'}</h2>${left?`<p class="pp-muted">${DDQ.map(([g,qs],i)=>{const n=qs.filter(q=>!ddqAnswered(q,a)).length;return n?`<button class="pp-link" data-x="ddqgo" data-i="${i}" data-m="${k}">${esc(g.replace(/^[A-G]\. /,''))}: ${n} left</button>`:''}).filter(Boolean).join('<br>')}</p>`:''}
       <p style="margin:16px 0 8px">I confirm these answers are accurate and complete to the best of my knowledge, and I will tell Marsh Investments promptly if anything material changes.</p>
       <label class="pp-check"><input type="checkbox" data-dq="att" data-m="${k}" ${a.att==='Yes'?'checked':''}> I agree</label>
       <input class="pp-input" type="text" data-dq="att_name" data-m="${k}" value="${esc(a.att_name??'')}" placeholder="Type your full name to sign">
       <div class="pp-nav"><button class="pp-btn sec" data-x="ddqstep" data-d="-1" data-m="${k}">Back</button><button class="pp-btn" data-x="ddqsub" data-m="${k}" ${ok?'':'disabled'}>Sign and submit</button></div></div>`}
  }else if(d&&(d.status==='Submitted'||d.status==='Reviewed')){
    out+=`<div class="pp-card"><h2>Due-diligence questionnaire</h2><div class="pp-row"><span>${d.status==='Reviewed'?'Reviewed by Marsh':'Submitted, with Marsh for review'}</span><span class="pp-ok">✓ ${d.attest?'Signed by '+esc(d.attest.name):'Submitted'}</span></div></div>`;
  }
  const docs=Object.entries(sg);
  out+=`<div class="pp-card"><h2>Agreements</h2>${docs.length?docs.map(([key,v])=>`<div class="pp-row"><span>${esc(docName(m,key))}</span><span class="${v.s==='Signed'?'pp-ok':'pp-amb'}">${v.s==='Signed'?'✓ Signed':'● Waiting for signature'}</span></div>`).join(''):'<p class="pp-muted">Agreements will appear here when they’re ready to sign.</p>'}</div>`;
  return out;
}
function portal(p){
  const ms=mandates.filter(m=>m.partner===p);
  if(!ms.length)return `<div class="pp"><h1 class="pp-title">No onboardings yet</h1><p class="pp-sub">When Marsh starts an onboarding with you, it will appear here.</p></div>`;
  if(!pSel||!ms.some(m=>m.id===pSel))pSel=ms[0].id;
  const m=ms.find(x=>x.id===pSel),s=status(m),first=m.contact?String(m.contact).split(' ')[0]:'';
  const tabs=PTABS.map(([t,n])=>`<button class="${pTab===t?'on':''}" data-x="ptab" data-t="${t}" data-m="${esc(m.id)}">${n}</button>`).join('');
  const body={overview:ppOverview,portfolio:ppPortfolio,performance:ppPerformance,documents:ppDocuments}[pTab]||ppOverview;
  return `<div class="pp">${ms.length>1?`<div class="pp-seg pp-seg-sm" style="margin:4px 0 20px">${ms.map(x=>`<button class="${x.id===m.id?'on':''}" data-x="psel" data-m="${esc(x.id)}">${esc(x.name)}</button>`).join('')}</div>`:''}
   <p class="pp-hello">Hello${first?', '+esc(first):''}</p>
   <h1 class="pp-title">${esc(m.name)}</h1>
   <p class="pp-sub">${m.stage>=6?'Live.':s.late?'A little behind plan.':'On track.'} ${m.stage>=6?'':'Expected to go live <b>'+esc(fmtD(projGo(m)))+'</b>.'}</p>
   <div class="pp-steps">${PSTAGE.map((x,i)=>`<div class="pp-step ${i<m.stage?'done':i===m.stage?'cur':''}"><i></i><span>${esc(x)}</span></div>`).join('')}</div>
   <div class="pp-seg" role="tablist">${tabs}</div>
   ${body(m)}
   <p class="pp-foot" style="text-align:center;margin-top:28px">Preview of the partner portal. You see only your own onboardings; Marsh’s internal notes and commercial terms are never shown here.</p></div>`;
}
