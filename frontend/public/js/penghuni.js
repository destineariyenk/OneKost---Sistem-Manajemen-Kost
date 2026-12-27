
document.addEventListener("DOMContentLoaded", () => {
    const body = document.getElementById("tableBody");
    const search = document.getElementById("searchInput");
    let rows = [];
    const esc = v => String(v ?? "-").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
    function render() {
        const q = (search.value || "").toLowerCase();
        const filtered = rows.filter(x => JSON.stringify(x).toLowerCase().includes(q));
        body.innerHTML = filtered.length ? filtered.map(x => `
            <tr><td>${x.id}</td><td><b>${esc(x.nama)}</b></td><td>${esc(x.email)}</td>
            <td>${esc(x.no_hp)}</td><td>${esc(x.kamar?.nomor || "Belum menyewa")}</td>
            <td>${x.penyewaan_aktif ? "Aktif" : "Tidak ada sewa"}</td>
            <td><button class="btn-detail" data-edit="${x.id}">Edit</button></td></tr>
        `).join("") : `<tr><td colspan="7" class="empty">Tidak ada data yang sesuai.</td></tr>`;
        document.getElementById("totalCount").textContent = rows.length;
        document.getElementById("secondaryCount").textContent = rows.filter(x => x.penyewaan_aktif).length;
        document.getElementById("lastUpdated").textContent = new Date().toLocaleTimeString("id-ID");
        AdminData.count(filtered.length, rows.length);
    }
    async function load() {
        try { const result = await AdminData.request("/penghuni/"); rows = result.data || []; render(); }
        catch(e) { body.innerHTML = `<tr><td colspan="7" class="empty">${esc(e.message)}</td></tr>`; AdminData.message(e.message); }
    }
    async function add() {
        const nama = prompt("Nama lengkap penghuni:"); if (!nama) return;
        const email = prompt("Email akun penghuni:"); if (!email) return;
        const no_hp = prompt("Nomor HP:"); if (!no_hp) return;
        const password = prompt("Password awal (minimal 8 karakter):"); if (!password) return;
        try { await AdminData.request("/penghuni/", {method:"POST", body:JSON.stringify({nama,email,no_hp,password})}); alert("Penghuni berhasil ditambahkan."); await load(); }
        catch(e) { alert(e.message); }
    }
    async function edit(id) {
        const x = rows.find(r => r.id === Number(id)); if (!x) return;
        const nama = prompt("Nama penghuni:", x.nama); if (nama === null) return;
        const email = prompt("Email:", x.email); if (email === null) return;
        const no_hp = prompt("Nomor HP:", x.no_hp); if (no_hp === null) return;
        const password = prompt("Password baru (kosongkan jika tidak diubah):") || null;
        const payload = {nama,email,no_hp}; if (password) payload.password = password;
        try { await AdminData.request(`/penghuni/${id}`, {method:"PUT",body:JSON.stringify(payload)}); alert("Data penghuni diperbarui."); await load(); }
        catch(e) { alert(e.message); }
    }
    search.addEventListener("input", render);
    document.getElementById("refreshButton").addEventListener("click", load);
    document.getElementById("addResidentButton")?.addEventListener("click", add);
    body.addEventListener("click", e => { const b=e.target.closest("[data-edit]"); if(b) edit(b.dataset.edit); });
    load();
});
