document.addEventListener("DOMContentLoaded",()=>{
const body=document.getElementById("tableBody"),search=document.getElementById("searchInput");let rows=[];
const esc=v=>String(v??"-").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const gradeBadge=g=>{const k=String(g||"").trim().toUpperCase();return ["A","B","C","D"].includes(k)?`<span class="grade grade-${k.toLowerCase()}">${k}</span>`:`<span class="grade">-</span>`};
const percent=v=>v===null||v===undefined?"-":`${Math.round(Number(v)*100)}%`;
const actions=[["diproses","Proses"],["selesai","Selesai"],["ditolak","Tolak"],["menunggu","Tunda"]];
const buttons=x=>actions.filter(([s])=>s!==x.status&&!(s==="menunggu"&&x.status!=="diproses")).map(([s,label])=>`<button type="button" class="act act-${s}" data-id="${x.id}" data-status="${s}">${label}</button>`).join("");
const row=x=>`<tr><td>${x.id}</td><td>${esc(x.nama_penghuni||("ID "+x.penghuni_id))}</td><td class="complaint-text">${esc(x.isi)}</td><td>${gradeBadge(x.grade)}</td><td>${percent(x.similarity_score)}</td><td><span class="status-badge ${x.dari_fallback?"warning":"neutral"}">${x.dari_fallback?"Ya":"Tidak"}</span></td><td>${AdminData.status(x.status)}</td><td><div class="act-group">${buttons(x)}</div></td></tr>`;
function render(){const q=(search.value||"").toLowerCase();let filtered=rows.filter(x=>JSON.stringify(x).toLowerCase().includes(q));body.innerHTML=filtered.length?filtered.map(row).join(""):`<tr><td colspan="8" class="empty">Tidak ada data yang sesuai.</td></tr>`;AdminData.count(filtered.length,rows.length);document.getElementById("totalCount").textContent=rows.length;document.getElementById("secondaryCount").textContent=rows.filter(x=>x.status==="menunggu").length;document.getElementById("lastUpdated").textContent=new Date().toLocaleTimeString("id-ID");}
async function load(){body.innerHTML=`<tr><td colspan="8" class="empty">Memuat data...</td></tr>`;try{const result=await AdminData.request("/complaints/");rows=result.data||[];render();}catch(e){body.innerHTML=`<tr><td colspan="8" class="empty">${esc(e.message)}</td></tr>`;AdminData.message(e.message);}}
search.addEventListener("input",render);document.getElementById("refreshButton").addEventListener("click",load);
body.addEventListener("click",async e=>{const btn=e.target.closest("button[data-status]");if(!btn)return;const status=btn.dataset.status;if(status==="ditolak"&&!confirm("Tolak pengaduan ini?"))return;btn.disabled=true;try{await AdminData.request(`/complaints/${btn.dataset.id}/status`,{method:"PATCH",body:JSON.stringify({status})});await load();}catch(err){btn.disabled=false;alert(err.message);}});
load();
});
