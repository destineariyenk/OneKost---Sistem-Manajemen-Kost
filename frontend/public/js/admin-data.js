(() => {
const API="http://127.0.0.1:8000";
const token=window.Auth?.getToken();
const user=window.Auth?.getUser();
if(!token||user?.role!=="admin"){window.location.replace("login.html");return;}
window.AdminData={
 async request(path,options={}){const response=await fetch(API+path,{...options,headers:{Accept:"application/json","Content-Type":"application/json",Authorization:`Bearer ${token}`,...options.headers}});let body={};try{body=await response.json()}catch{}if(response.status===401||response.status===403){throw new Error(body.detail||"Akses ditolak atau sesi berakhir.")}if(!response.ok)throw new Error(body.detail||body.message||`HTTP ${response.status}`);return body;},
 rupiah(value){return new Intl.NumberFormat("id-ID",{style:"currency",currency:"IDR",maximumFractionDigits:0}).format(Number(value||0))},
 date(value){return value?new Date(value).toLocaleDateString("id-ID"):"-"},
 tone(value){const k=String(value||"").toLowerCase();if(["tersedia","terverifikasi","selesai","aktif"].includes(k))return "success";if(["menunggu","diproses","sebagian_dibayar"].includes(k))return "warning";if(["ditolak","nonaktif"].includes(k))return "danger";return "neutral"},
 status(value){const t=String(value||"-").replaceAll("_"," ").replace(/[<>&"]/g,"");return `<span class="status-badge ${this.tone(value)}">${t.charAt(0).toUpperCase()+t.slice(1)}</span>`},
 count(shown,total){const unit=document.getElementById("tableBody").dataset.unit;document.getElementById("rowCount").textContent=`${shown} ${unit}`;document.getElementById("tableInfo").textContent=`Menampilkan ${shown} dari ${total} data`},
 message(text){const el=document.getElementById("notice");if(el){el.hidden=false;el.textContent=text;}}
};
const email=document.getElementById("adminEmail");if(email&&user.email)email.textContent=user.email;
document.getElementById("logoutButton")?.addEventListener("click",()=>window.Auth.logout());
})();
