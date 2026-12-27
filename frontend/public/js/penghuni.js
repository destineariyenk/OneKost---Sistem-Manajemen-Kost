
document.addEventListener("DOMContentLoaded", () => {
    const body = document.getElementById("tableBody");
    const search = document.getElementById("searchInput");

    let rows = [];

    const esc = v => String(v ?? "-").replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[c]));

    function render() {
        const q = (search.value || "").toLowerCase();

        let filtered = rows.filter(x =>
            JSON.stringify(x).toLowerCase().includes(q)
        );

        body.innerHTML = filtered.length
            ? filtered.map(x => `
                <tr>
                    <td>${x.id}</td>
                    <td><b>${esc(x.nama)}</b></td>
                    <td>${esc(x.email)}</td>
                    <td>${esc(x.no_hp)}</td>
                    <td>${esc(x.kamar?.nomor || "Belum menyewa")}</td>
                    <td>
                        ${x.penyewaan_aktif ? "Aktif" : "Tidak ada sewa"}
                    </td>
                </tr>
            `).join("")
            : `
                <tr>
                    <td colspan="6" class="empty">
                        Tidak ada data yang sesuai.
                    </td>
                </tr>
            `;

        document.getElementById("totalCount").textContent = rows.length;

        document.getElementById("secondaryCount").textContent =
            rows.filter(x => x.penyewaan_aktif).length;

        document.getElementById("lastUpdated").textContent =
            new Date().toLocaleTimeString("id-ID");
    }

    async function load() {
        body.innerHTML = `
            <tr>
                <td colspan="6" class="empty">Memuat data...</td>
            </tr>
        `;

        try {
            const result = await AdminData.request("/penghuni/");

            rows = result.data || [];

            render();

        } catch (e) {
            body.innerHTML = `
                <tr>
                    <td colspan="6" class="empty">
                        ${esc(e.message)}
                    </td>
                </tr>
            `;

            AdminData.message(e.message);
        }
    }

    search.addEventListener("input", render);

    document.getElementById("refreshButton")
        .addEventListener("click", load);

    load();
});
