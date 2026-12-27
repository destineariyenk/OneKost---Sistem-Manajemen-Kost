
"use strict";

/* =========================================================
   ONEKOST - RESIDENT DASHBOARD
   API Integration + JWT Authentication
   ========================================================= */

// Proteksi halaman khusus penghuni
if (!window.Auth || !Auth.requireAuth(["penghuni"])) {
    throw new Error("Akses khusus penghuni.");
}

// DOM helper
const $ = (id) => document.getElementById(id);

// State
let bills = [];


/* =========================================================
   FORMAT DATA
   ========================================================= */

function formatMoney(value) {
    return new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        maximumFractionDigits: 0
    }).format(Number(value) || 0);
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}


// Label status berwarna
function statusBadge(status) {
    const text = String(status ?? "-").replace(/_/g, " ");
    const key = text.toLowerCase();
    let tone = "neutral";

    if (key.includes("belum") || key.includes("tolak")) tone = "danger";
    else if (key.includes("menunggu") || key.includes("sebagian")) tone = "warning";
    else if (key.includes("lunas") || key.includes("verifikasi")) tone = "success";

    return `<span class="status-badge ${tone}">${escapeHTML(text)}</span>`;
}

function renderProgress(total, remaining) {
    const amount = Number(total) || 0;
    const percent = amount > 0
        ? Math.min(100, Math.max(0, Math.round(((amount - (Number(remaining) || 0)) / amount) * 100)))
        : null;

    $("paidPercent").textContent = percent === null ? "—" : `${percent}%`;
    $("paidBar").style.width = `${percent ?? 0}%`;
}


/* =========================================================
   API REQUEST
   ========================================================= */

async function apiRequest(endpoint, options = {}) {

    const response = await Auth.apiFetch(endpoint, options);

    const result = await response.json();

    if (!response.ok) {
        throw new Error(
            result.message ||
            result.detail ||
            "Permintaan gagal."
        );
    }

    if (result.success === false) {
        throw new Error(
            result.message || "Terjadi kesalahan."
        );
    }

    return result.data ?? result;
}


/* =========================================================
   FEEDBACK
   ========================================================= */

function showFeedback(message, type = "success") {

    const feedback = $("feedback");

    feedback.textContent = message;
    feedback.className = type;
}


/* =========================================================
   RENDER DASHBOARD
   ========================================================= */

function renderDashboard(data) {

    const user = Auth.getUser();

    $("residentEmail").textContent = user.email;

    $("welcomeName").textContent =
        `Halo, ${data.nama || user.email}`;

    // Informasi kamar
    const room = data.kamar;

    $("roomNumber").textContent =
        room?.nomor || "Belum ada";

    $("roomType").textContent =
        room?.tipe || "Tidak ada sewa aktif";

    $("roomPrice").textContent =
        room ? formatMoney(room.harga) : "—";

    // Informasi tagihan
    $("billTotal").textContent =
        formatMoney(data.total_tagihan);

    $("billRemaining").textContent =
        formatMoney(data.sisa_tagihan);

    $("billStatus").textContent =
        data.status_tagihan || "Tidak ada tagihan";

    renderProgress(data.total_tagihan, data.sisa_tagihan);

    // Daftar tagihan
    bills = data.tagihan || [];

    renderBills();

    // Riwayat pembayaran
    renderPayments(data.pembayaran || []);
}


/* =========================================================
   RENDER TAGIHAN
   ========================================================= */

function renderBills() {

    const body = $("billsBody");

    if (!bills.length) {
        body.innerHTML = `
            <tr>
                <td colspan="3">Belum ada tagihan.</td>
            </tr>
        `;
    } else {

        body.innerHTML = bills.map((bill) => `
            <tr>
                <td>${escapeHTML(bill.periode)}</td>
                <td>${formatMoney(bill.jumlah)}</td>
                <td>${statusBadge(bill.status)}</td>
            </tr>
        `).join("");
    }

    // Hanya tagihan dengan sisa pembayaran yang dapat dipilih
    const openBills = bills.filter(
        bill => Number(bill.sisa) > 0
    );

    $("billSelect").innerHTML = openBills.length
        ? openBills.map((bill) => `
            <option
                value="${Number(bill.id)}"
                data-sisa="${Number(bill.sisa)}"
            >
                ${escapeHTML(bill.periode)}
                — Sisa ${formatMoney(bill.sisa)}
            </option>
        `).join("")
        : `<option value="">Tidak ada tagihan terbuka</option>`;

    updatePaymentLimit();
}


/* =========================================================
   RENDER RIWAYAT PEMBAYARAN
   ========================================================= */

function renderPayments(payments) {

    const body = $("paymentsBody");

    if (!payments.length) {
        body.innerHTML = `
            <tr>
                <td colspan="4">Belum ada pembayaran.</td>
            </tr>
        `;
        return;
    }

    body.innerHTML = payments.map((payment) => `
        <tr>
            <td>${escapeHTML(payment.kode)}</td>
            <td>${formatMoney(payment.jumlah)}</td>
            <td>${escapeHTML(payment.metode)}</td>
            <td>${statusBadge(payment.status)}</td>
        </tr>
    `).join("");
}


/* =========================================================
   BATAS NOMINAL PEMBAYARAN
   ========================================================= */

function updatePaymentLimit() {

    const select = $("billSelect");
    const option = select.selectedOptions[0];
    const input = $("paymentAmount");

    if (!option || !option.value) {
        input.value = "";
        input.max = "";
        input.disabled = true;
        return;
    }

    const remaining = Number(option.dataset.sisa);

    input.disabled = false;
    input.max = String(remaining);
    input.placeholder = `Maksimal ${remaining}`;
}


/* =========================================================
   LOAD DATA PENGHUNI
   ========================================================= */

async function loadDashboard() {

    const refreshButton = $("refreshButton");

    refreshButton.disabled = true;
    refreshButton.textContent = "Memuat...";

    try {

        const data = await apiRequest("/resident/overview");

        renderDashboard(data);

        showFeedback(
            "Data dashboard berhasil diperbarui.",
            "success"
        );

    } catch (error) {

        showFeedback(error.message, "error");

    } finally {

        refreshButton.disabled = false;
        refreshButton.textContent = "Muat Ulang";

    }
}


/* =========================================================
   PENGAJUAN PEMBAYARAN
   ========================================================= */

async function submitPayment(event) {

    event.preventDefault();

    const button = $("paymentButton");

    const tagihanId = Number($("billSelect").value);
    const amount = Number($("paymentAmount").value);
    const method = $("paymentMethod").value;

    const selectedBill = bills.find(
        bill => Number(bill.id) === tagihanId
    );

    if (!selectedBill) {
        showFeedback(
            "Silakan pilih tagihan yang valid.",
            "error"
        );
        return;
    }

    const remaining = Number(selectedBill.sisa);

    if (!Number.isFinite(amount) || amount <= 0) {
        showFeedback(
            "Jumlah pembayaran harus lebih dari nol.",
            "error"
        );
        return;
    }

    if (amount > remaining) {
        showFeedback(
            `Pembayaran melebihi sisa tagihan ${formatMoney(remaining)}.`,
            "error"
        );
        return;
    }

    button.disabled = true;
    button.textContent = "Mengirim...";

    try {

        await apiRequest("/payments/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                tagihan_id: tagihanId,
                metode: method,
                jumlah: amount
            })
        });

        $("paymentAmount").value = "";

        showFeedback(
            "Pembayaran berhasil diajukan dan menunggu verifikasi Admin.",
            "success"
        );

        await loadDashboard();

    } catch (error) {

        showFeedback(error.message, "error");

    } finally {

        button.disabled = false;
        button.textContent = "Ajukan Pembayaran";

    }
}


/* =========================================================
   EVENT LISTENERS
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    $("todayDate").textContent = new Intl.DateTimeFormat("id-ID", {
        weekday: "long", day: "numeric", month: "long", year: "numeric"
    }).format(new Date());

    $("paymentForm").addEventListener(
        "submit",
        submitPayment
    );

    $("refreshButton").addEventListener(
        "click",
        loadDashboard
    );

    $("billSelect").addEventListener(
        "change",
        updatePaymentLimit
    );

    $("logoutButton").addEventListener(
        "click",
        () => Auth.logout()
    );

    loadDashboard();

});
