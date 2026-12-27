
document.addEventListener("DOMContentLoaded", () => {

    const body = document.getElementById("tableBody");
    const search = document.getElementById("searchInput");
    const filter = document.getElementById("statusFilter");

    let rows = [];

    const esc = value =>
        String(value ?? "-").replace(/[&<>"']/g, c => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        }[c]));

    // ==========================================
    // DETAIL MODAL
    // ==========================================

    const dialog = document.createElement("dialog");

    dialog.className = "payment-detail-dialog";

    document.body.appendChild(dialog);

    dialog.addEventListener("click", event => {
        if (event.target === dialog) {
            dialog.close();
        }
    });

    function showDetail(data) {

        dialog.innerHTML = `
            <div class="payment-modal-header">
                <div>
                    <h2>Detail Pembayaran</h2>
                    <p>${esc(data.kode)}</p>
                </div>

                <button type="button"
                        class="modal-close"
                        data-close>
                    &times;
                </button>
            </div>

            <div class="payment-modal-content">

                <div class="payment-detail-row">
                    <span>Nama Penghuni</span>
                    <strong>${esc(data.penghuni)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Email</span>
                    <strong>${esc(data.email)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>No. HP</span>
                    <strong>${esc(data.no_hp)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Nomor Kamar</span>
                    <strong>${esc(data.kamar)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Tipe Kamar</span>
                    <strong>${esc(data.tipe_kamar)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Periode Tagihan</span>
                    <strong>${AdminData.date(data.periode)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Total Tagihan</span>
                    <strong>${AdminData.rupiah(data.jumlah_tagihan)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Jumlah Pembayaran</span>
                    <strong>${AdminData.rupiah(data.jumlah)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Metode</span>
                    <strong>${esc(data.metode)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Tanggal Pembayaran</span>
                    <strong>${esc(data.dibayar_pada || data.created_at || "-")}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Status Pembayaran</span>
                    <strong>${AdminData.status(data.status)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Status Tagihan</span>
                    <strong>${AdminData.status(data.status_tagihan)}</strong>
                </div>

                <div class="payment-detail-row">
                    <span>Bukti Pembayaran</span>
                    <strong>${esc(data.bukti_path || "Tidak ada bukti transfer")}</strong>
                </div>

                ${
                    data.alasan_penolakan
                    ? `
                        <div class="payment-rejection-info">
                            <strong>Alasan Penolakan</strong>
                            <p>${esc(data.alasan_penolakan)}</p>
                        </div>
                    `
                    : ""
                }

            </div>

            <div class="payment-modal-footer">
                <button type="button"
                        class="btn-modal-close"
                        data-close>
                    Tutup
                </button>
            </div>
        `;

        dialog.showModal();
    }

    dialog.addEventListener("click", event => {
        if (event.target.closest("[data-close]")) {
            dialog.close();
        }
    });

    // ==========================================
    // RENDER TABLE
    // ==========================================

    function render() {

        const query = search.value.toLowerCase();
        const status = filter.value;

        let filtered = rows.filter(x => {
            const searchable = [
                x.kode, x.id, x.penghuni?.nama, x.penghuni?.email,
                x.kamar?.nomor, x.metode, x.tagihan?.periode, x.status
            ].join(" ").toLowerCase();
            return searchable.includes(query);
        });

        if (status) {
            filtered = filtered.filter(
                x => String(x.status || "").toLowerCase() === status
            );
        }
        filtered.sort((a, b) => Number(b.id) - Number(a.id));

        body.innerHTML = filtered.length
            ? filtered.map(x => `
                <tr>
                    <td>
                        <strong>${x.id}</strong>
                        <br>
                        <small>${esc(x.kode)}</small>
                    </td>

                    <td>
                        ${esc(x.penghuni?.nama)}
                        <br>
                        <small>Kamar ${esc(x.kamar?.nomor)}</small>
                    </td>

                    <td>
                        ${AdminData.date(x.tagihan?.periode)}
                    </td>

                    <td>
                        ${AdminData.rupiah(x.jumlah)}
                    </td>

                    <td>${esc(x.metode)}</td>

                    <td>
                        ${AdminData.status(x.status)}
                    </td>

                    <td class="payment-actions">

                        <button
                            type="button"
                            class="btn-detail"
                            data-detail="${x.id}">
                            Detail
                        </button>

                        ${
                            x.status === "menunggu"
                            ? `
                                <button
                                    type="button"
                                    class="btn-verify"
                                    data-verify="${x.id}">
                                    Verifikasi
                                </button>

                                <button
                                    type="button"
                                    class="btn-reject"
                                    data-reject="${x.id}">
                                    Tolak
                                </button>
                            `
                            : "-"
                        }

                    </td>
                </tr>
            `).join("")
            : `
                <tr>
                    <td colspan="7" class="empty">
                        Tidak ada data yang sesuai.
                    </td>
                </tr>
            `;

        AdminData.count(filtered.length, rows.length);

        document.getElementById("totalCount").textContent =
            rows.length;

        document.getElementById("secondaryCount").textContent =
            rows.filter(x => String(x.status).toLowerCase() === "menunggu").length;

        document.getElementById("lastUpdated").textContent =
            new Date().toLocaleTimeString("id-ID", {
                hour: "2-digit", minute: "2-digit"
            });
    }

    // ==========================================
    // LOAD PAYMENTS
    // ==========================================

    async function load() {

        body.innerHTML = `
            <tr>
                <td colspan="7" class="empty">
                    Memuat data pembayaran...
                </td>
            </tr>
        `;

        try {

            const result = await AdminData.request(
                "/payments/"
            );

            rows = result.data || [];

            render();

        } catch (error) {

            body.innerHTML = `
                <tr>
                    <td colspan="7" class="empty">
                        ${esc(error.message)}
                    </td>
                </tr>
            `;

            AdminData.message(error.message);
        }
    }

    // ==========================================
    // VERIFY PAYMENT
    // ==========================================

    async function verify(id, button) {

        if (!confirm("Verifikasi pembayaran ini?")) {
            return;
        }

        button.disabled = true;

        try {

            await AdminData.request(
                `/payments/${id}/verify`,
                {
                    method: "POST"
                }
            );

            alert("Pembayaran berhasil diverifikasi.");

            await load();

        } catch (error) {

            alert(error.message);

            button.disabled = false;
        }
    }

    // ==========================================
    // REJECT PAYMENT
    // ==========================================

    async function reject(id, button) {

        const reason = prompt(
            "Masukkan alasan penolakan pembayaran:"
        );

        if (reason === null) {
            return;
        }

        if (!reason.trim()) {
            alert("Alasan penolakan wajib diisi.");
            return;
        }

        if (reason.trim().length > 1000) {
            alert("Alasan maksimal 1000 karakter.");
            return;
        }

        if (!confirm("Yakin ingin menolak pembayaran ini?")) {
            return;
        }

        button.disabled = true;

        try {

            await AdminData.request(
                `/payments/${id}/reject`,
                {
                    method: "POST",

                    body: JSON.stringify({
                        alasan: reason.trim()
                    })
                }
            );

            alert("Pembayaran berhasil ditolak.");

            await load();

        } catch (error) {

            alert(error.message);

            button.disabled = false;
        }
    }

    // ==========================================
    // PAYMENT DETAIL
    // ==========================================

    async function detail(id, button) {

        button.disabled = true;

        try {

            const result = await AdminData.request(
                `/payments/${id}`
            );

            showDetail(result.data);

        } catch (error) {

            alert(error.message);

        } finally {

            button.disabled = false;
        }
    }

    // ==========================================
    // EVENT DELEGATION
    // ==========================================

    body.addEventListener("click", async event => {

        const verifyButton = event.target.closest(
            "[data-verify]"
        );

        const rejectButton = event.target.closest(
            "[data-reject]"
        );

        const detailButton = event.target.closest(
            "[data-detail]"
        );

        if (verifyButton) {
            await verify(
                verifyButton.dataset.verify,
                verifyButton
            );
            return;
        }

        if (rejectButton) {
            await reject(
                rejectButton.dataset.reject,
                rejectButton
            );
            return;
        }

        if (detailButton) {
            await detail(
                detailButton.dataset.detail,
                detailButton
            );
        }
    });

    // ==========================================
    // SEARCH AND FILTER
    // ==========================================

    search.addEventListener("input", render);

    filter.addEventListener("change", render);

    document.getElementById("refreshButton")
        .addEventListener("click", load);

    // INITIAL LOAD
    load();

});