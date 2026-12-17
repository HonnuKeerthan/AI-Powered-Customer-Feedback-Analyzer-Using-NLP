const $=s=>document.querySelector(s), page=document.body.dataset.page;
const esc=v=>String(v).replace(/[&<>"']/g,c=>`&#${c.charCodeAt(0)};`);
const colors={Positive:"#198754",Negative:"#dc3545",Neutral:"#ffc107"};
async function call(url,opt){
  $("#alert").classList.add("d-none");
  try{const r=await fetch(url,opt),d=await r.json();if(!r.ok)throw Error(d.error||"Request failed");return d}
  catch(e){$("#alert").textContent=e.message;$("#alert").classList.remove("d-none");throw e}
}
async function busy(btn,fn){const t=btn.textContent;btn.disabled=true;btn.innerHTML='<span class="spinner-border spinner-border-sm"></span> Analyzing';try{await fn()}catch{}btn.disabled=false;btn.textContent=t}
function show(r){$("#result").innerHTML=`<div class="panel mb-3"><p>${esc(r.review)}</p><div class="big ${r.sentiment}">${r.sentiment}, ${r.score}/5</div>
<p>Confidence ${Math.round(r.confidence)}% | Theme: ${esc(r.themes.join(", "))} | Engine: ${esc(r.engine)}</p><p>${esc(r.explanation)}</p>
${r.suggestion?`<p class="mb-0"><b>Suggestion:</b> ${esc(r.suggestion)}</p>`:""}</div>`}
const chart=(id,type,obj,color,opt={})=>new Chart($(id),{type,data:{labels:Object.keys(obj),datasets:[{label:"Value",data:Object.values(obj),backgroundColor:color,borderColor:"#3355cc"}]},options:{plugins:{legend:{display:type=="pie"}},...opt}});
async function stats(){
  const s=await call("/api/stats");
  if(page=="analytics"){chart("#trend","line",s.trend,"#3355cc",{scales:{y:{beginAtZero:true}}});chart("#scores","bar",s.theme_scores,"#3355cc",{scales:{y:{min:0,max:5}}});return}
  const pct=k=>s.total?Math.round(s.sentiments[k]/s.total*100):0;
  $("#cards").innerHTML=[["Total reviews",s.total],...Object.entries(s.sentiments).map(([k,v])=>[k,`${v} (${pct(k)}%)`,k]),["Average score",s.average+"/5"],["Top theme",s.top]]
   .map(([a,b,c])=>`<div class="col-6 col-lg-4"><div class="panel">${a}<div class="big ${c||""}">${esc(b)}</div></div></div>`).join("");
   chart("#pie","pie",s.sentiments,Object.keys(s.sentiments).map(k=>colors[k]));chart("#themes","bar",s.themes,"#3355cc");
}
let n=1,items=[];
async function history_(){
  const q=new URLSearchParams(new FormData($("#filters")));$("#export").href="/api/export?"+q;q.set("page",n);
  const d=await call("/api/reviews?"+q);items=d.items;n=d.page;
  $("#rows").innerHTML=items.map((r,i)=>`<tr><td>${r.id}</td><td>${esc(r.review.slice(0,70))}</td><td class="${r.sentiment}">${r.sentiment}</td><td>${r.score}</td><td>${esc(r.themes.join(", "))}</td><td>${r.created_at}</td>
  <td class="text-nowrap"><button class="btn btn-sm btn-light" data-view="${i}">View details</button> <button class="btn btn-sm btn-outline-danger" data-del="${r.id}">Delete</button></td></tr>`).join("")||'<tr><td colspan="7">No reviews match. Analyze one or clear the filters.</td></tr>';
  $("#pager").innerHTML=`<button class="btn btn-sm btn-light" data-go="-1" ${n<2?"disabled":""}>Previous</button> Page ${n} of ${d.pages} <button class="btn btn-sm btn-light" data-go="1" ${n>=d.pages?"disabled":""}>Next</button>`;
}
if(page=="dashboard"||page=="analytics"){stats();
  // refresh when returning to the tab, so new reviews appear
  document.addEventListener("visibilitychange",()=>{if(!document.hidden){Object.values(Chart.instances).forEach(c=>c.destroy());stats()}})}
if(page=="analyzer"){
  $("#go").onclick=e=>busy(e.target,async()=>show(await call("/api/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({review:$("#text").value})})));
  $("#up").onclick=e=>busy(e.target,async()=>{const f=new FormData();if($("#file").files[0])f.append("file",$("#file").files[0]);const d=await call("/api/upload",{method:"POST",body:f});$("#upmsg").textContent=`Saved ${d.saved}, skipped ${d.skipped}`});
}
if(page=="history"){
  history_();$("#filters").oninput=()=>{n=1;history_()};$("#filters").onsubmit=e=>e.preventDefault();
  document.addEventListener("click",async e=>{const d=e.target.dataset;
    if(d.view){show(items[d.view]);$("#result").scrollIntoView()}
    if(d.go){n+=+d.go;history_()}
    if(d.del&&confirm("Delete this review?")){await call("/api/reviews/"+d.del,{method:"DELETE"});$("#result").innerHTML="";history_()}});
}
