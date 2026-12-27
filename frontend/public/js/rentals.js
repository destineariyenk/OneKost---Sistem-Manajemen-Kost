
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
                    <td>${esc(x.id)}</td>

                    <td>
                        ${esc(x.penghuni?.nama)}
                    </td>

                    <td>
                        ${esc(x.kamar?.nomor)}
                        ·
                        ${esc(x.kamar?.tipe)}
                    </td>

                    <td>
                        ${AdminData.rupiah(
                            Number(x.kamar?.harga || 0)
                        )}
                    </td>

                    <td>
                        ${AdminData.date(x.tgl_masuk)}
                    </td>

                    <td>
                        ${AdminData.status(
                            x.aktif ? "aktif" : "selesai"
                        )}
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

        AdminData.count(filtered.length, rows.length);

        document.getElementById("totalCount").textContent =
            rows.length;

        document.getElementById("secondaryCount").textContent =
            rows.filter(x => x.aktif).length;

        document.getElementById("lastUpdated").textContent =
            new Date().toLocaleTimeString("id-ID");
    }

    async function load() {
        body.innerHTML = `
            <tr>
                <td colspan="6" class="empty">
                    Memuat data...
                </td>
            </tr>
        `;

        try {
            const result = await AdminData.request("/rentals/");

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
