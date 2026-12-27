"use strict";

/* =========================================================
   OneKost Admin Dashboard
   Vanilla JavaScript + Fetch API + SVG
   Backend: FastAPI
   ========================================================= */

// Proteksi dashboard khusus Admin
if (!window.Auth || !Auth.requireAuth(["admin"])) {
    window.location.replace("login.html");
    throw new Error("Akses dashboard ditolak.");
}

// Endpoint API
const ENDPOINTS = {
    summary: "/dashboard/summary",
    paymentsChart: "/dashboard/payments-chart",
    recentPayments: "/dashboard/recent-payments"
};

const rupiahFormatter = new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0
});

const numberFormatter = new Intl.NumberFormat("id-ID");

const monthFormatter = new Intl.DateTimeFormat("id-ID", {
    month: "short",
    year: "2-digit"
});

const dateFormatter = new Intl.DateTimeFormat("id-ID", {
    day: "2-digit",
    month: "short",
    year: "numeric"
});

function byId(id) {
    return document.getElementById(id);
}

function formatRupiah(value) {
    const amount = Number(value ?? 0);
    return rupiahFormatter.format(
        Number.isFinite(amount) ? amount : 0
    );
}

function formatNumber(value) {
    const amount = Number(value ?? 0);
    return numberFormatter.format(
        Number.isFinite(amount) ? amount : 0
    );
}

function formatDate(value) {
    if (!value) return "Belum diverifikasi";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return "Tanggal tidak tersedia";
    }

    return dateFormatter.format(date);
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// Mengambil data dari REST API
// Mengambil data REST API menggunakan JWT
async function fetchJSON(endpoint) {

    const response = await Auth.apiFetch(endpoint, {
        method: "GET"
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(
            result.message ||
            result.detail ||
            `Permintaan gagal (${response.status})`
        );
    }

    if (result.success === false) {
        throw new Error(
            result.message || "API mengembalikan respons gagal."
        );
    }

    return result.data ?? result;
}

// Menampilkan pesan loading atau error
function showMessage(element, message, isError = false) {
    if (!element) return;

    element.innerHTML = `
        <div class="${isError ? "error-state" : "empty-state"}">
            ${escapeHTML(message)}
        </div>
    `;
}

// =========================================================
// 1. DASHBOARD SUMMARY
// =========================================================

function renderSummary(summary) {

    const fields = {
        totalRooms: summary.total_rooms,
        occupiedRooms: summary.occupied_rooms,
        availableRooms: summary.available_rooms,
        activeResidents: summary.active_residents
    };

    Object.entries(fields).forEach(([id, value]) => {
        const element = byId(id);

        if (element) {
            element.textContent = formatNumber(value);
        }
    });

    const revenue = byId("monthlyRevenue");
    const outstanding = byId("totalOutstanding");

    if (revenue) {
        revenue.textContent = formatRupiah(
            summary.monthly_revenue
        );
    }

    if (outstanding) {
        outstanding.textContent = formatRupiah(
            summary.total_outstanding
        );
    }

    renderOccupancy(summary);
}

// =========================================================
// 2. OCCUPANCY CHART
// =========================================================

function renderOccupancy(summary) {

    const occupied = Number(summary.occupied_rooms ?? 0);
    const available = Number(summary.available_rooms ?? 0);

    const total = Number(
        summary.total_rooms ?? occupied + available
    );

    const percentage = total > 0
        ? Math.round((occupied / total) * 100)
        : 0;

    const percentageElement = byId("occupancyPercentage");
    const occupiedElement = byId("legendOccupied");
    const availableElement = byId("legendAvailable");
    const chart = byId("occupancyChart");

    if (percentageElement) {
        percentageElement.textContent = `${percentage}%`;
    }

    if (occupiedElement) {
        occupiedElement.textContent = formatNumber(occupied);
    }

    if (availableElement) {
        availableElement.textContent = formatNumber(available);
    }

    if (chart) {
        const occupiedDegrees = total > 0
            ? (occupied / total) * 360
            : 0;

        chart.style.background = `conic-gradient(
            var(--primary) 0deg ${occupiedDegrees}deg,
            var(--accent) ${occupiedDegrees}deg 360deg
        )`;
    }
}

// =========================================================
// 3. PAYMENT CHART
// =========================================================

function normalizeMonth(value) {

    if (!value) return null;

    const date = new Date(value);

    if (!Number.isNaN(date.getTime())) {
        return new Date(
            date.getFullYear(),
            date.getMonth(),
            1
        );
    }

    const match = String(value).match(
        /^(\d{4})-(\d{1,2})$/
    );

    if (match) {
        return new Date(
            Number(match[1]),
            Number(match[2]) - 1,
            1
        );
    }

    return null;
}

function normalizeChartRows(rows, months) {

    const now = new Date();

    const firstMonth = new Date(
        now.getFullYear(),
        now.getMonth() - months + 1,
        1
    );

    const values = new Map();

    for (let index = 0; index < months; index++) {

        const month = new Date(
            firstMonth.getFullYear(),
            firstMonth.getMonth() + index,
            1
        );

        const key = `${month.getFullYear()}-${month.getMonth()}`;

        values.set(key, {
            date: month,
            total: 0
        });
    }

    (Array.isArray(rows) ? rows : []).forEach(row => {

        const rawMonth =
            row.bulan ?? row.month ?? row.periode;

        const date = normalizeMonth(rawMonth);

        if (!date) return;

        const key = `${date.getFullYear()}-${date.getMonth()}`;

        if (values.has(key)) {
            values.get(key).total = Number(
                row.total ?? row.jumlah ?? row.revenue ?? 0
            );
        }
    });

    return Array.from(values.values());
}

function formatCompactRupiah(value) {

    if (value >= 1_000_000_000) {
        return `Rp${(value / 1_000_000_000).toFixed(1)}M`;
    }

    if (value >= 1_000_000) {
        return `Rp${(value / 1_000_000).toFixed(1)}jt`;
    }

    if (value >= 1_000) {
        return `Rp${(value / 1_000).toFixed(0)}rb`;
    }

    return `Rp${Math.round(value)}`;
}

function renderPaymentsChart(rows, months) {

    const container = byId("paymentChart");

    if (!container) return;

    const data = normalizeChartRows(rows, months);

    const width = 680;
    const height = 260;

    const padding = {
        top: 24,
        right: 20,
        bottom: 48,
        left: 76
    };

    const plotWidth =
        width - padding.left - padding.right;

    const plotHeight =
        height - padding.top - padding.bottom;

    const maxValue = Math.max(
        ...data.map(item => item.total),
        0
    );

    const scaleMax = maxValue > 0
        ? maxValue * 1.15
        : 1;

    const points = data.map((item, index) => {

        const x = padding.left + (
            data.length === 1
                ? plotWidth / 2
                : (index / (data.length - 1)) * plotWidth
        );

        const y = padding.top + plotHeight -
            (item.total / scaleMax) * plotHeight;

        return {
            ...item,
            x,
            y
        };
    });

    // Grid dan label nominal
    const gridLines = [0, 0.25, 0.5, 0.75, 1]
        .map(ratio => {

            const y = padding.top + plotHeight * ratio;
            const value = scaleMax * (1 - ratio);

            return `
                <line
                    x1="${padding.left}"
                    y1="${y}"
                    x2="${width - padding.right}"
                    y2="${y}"
                    stroke="#EBE7E4"
                    stroke-dasharray="4 5"
                />

                <text
                    x="${padding.left - 10}"
                    y="${y + 4}"
                    text-anchor="end"
                    fill="#777777"
                    font-size="11"
                >
                    ${escapeHTML(formatCompactRupiah(value))}
                </text>
            `;
        }).join("");

    // Garis grafik
    const linePath = points.map((point, index) =>
        `${index === 0 ? "M" : "L"} ${point.x} ${point.y}`
    ).join(" ");

    // Area grafik
    const areaPath = points.length
        ? `${linePath}
            L ${points[points.length - 1].x} ${padding.top + plotHeight}
            L ${points[0].x} ${padding.top + plotHeight} Z`
        : "";

    // Label bulan
    const labels = points.map(point => `
        <text
            x="${point.x}"
            y="${height - 16}"
            text-anchor="middle"
            fill="#777777"
            font-size="11"
        >
            ${escapeHTML(monthFormatter.format(point.date))}
        </text>
    `).join("");

    // Titik grafik
    const dots = points.map(point => `
        <circle
            cx="${point.x}"
            cy="${point.y}"
            r="4.5"
            fill="#F47745"
            stroke="#FFFFFF"
            stroke-width="2"
        >
            <title>
                ${escapeHTML(monthFormatter.format(point.date))}:
                ${escapeHTML(formatRupiah(point.total))}
            </title>
        </circle>
    `).join("");

    container.innerHTML = `
        <svg
            viewBox="0 0 ${width} ${height}"
            role="img"
            aria-label="Grafik pembayaran terverifikasi selama ${months} bulan"
            style="width:100%;height:auto;display:block"
        >

            ${gridLines}

            ${areaPath ? `
                <path
                    d="${areaPath}"
                    fill="#FFD9C5"
                    opacity="0.55"
                ></path>
            ` : ""}

            ${linePath ? `
                <path
                    d="${linePath}"
                    fill="none"
                    stroke="#F47745"
                    stroke-width="3"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                ></path>
            ` : ""}

            ${dots}
            ${labels}

        </svg>
    `;
}

// =========================================================
// 4. RECENT PAYMENTS
// =========================================================

function statusPresentation(status) {

    const normalized = String(status ?? "").toLowerCase();

    if (normalized === "terverifikasi") {
        return {
            label: "Terverifikasi",
            className: "success"
        };
    }

    if (normalized === "menunggu") {
        return {
            label: "Menunggu",
            className: "warning"
        };
    }

    if (normalized === "ditolak") {
        return {
            label: "Ditolak",
            className: "danger"
        };
    }

    return {
        label: status || "Tidak diketahui",
        className: "neutral"
    };
}

function renderRecentPayments(payments) {

    const tbody = byId("paymentTableBody");
    const count = byId("paymentCount");

    if (!tbody) return;

    const rows = Array.isArray(payments)
        ? payments
        : [];

    if (count) {
        count.textContent =
            `${formatNumber(rows.length)} Transaksi`;
    }

    if (rows.length === 0) {

        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    Belum ada riwayat pembayaran.
                </td>
            </tr>
        `;

        return;
    }

    tbody.innerHTML = rows.map(payment => {

        const status = statusPresentation(payment.status);

        const verificationDate =
            payment.diverifikasi_pada || null;

        return `
            <tr>

                <td>${escapeHTML(payment.kode)}</td>

                <td>${escapeHTML(payment.nama_penghuni)}</td>

                <td>${escapeHTML(payment.nomor_kamar)}</td>

                <td>${escapeHTML(payment.metode)}</td>

                <td>${escapeHTML(formatRupiah(payment.jumlah))}</td>

                <td>
                    <span class="status-badge ${escapeHTML(status.className)}">
                        ${escapeHTML(status.label)}
                    </span>
                </td>

                <td>${escapeHTML(formatDate(verificationDate))}</td>

            </tr>
        `;

    }).join("");
}

// =========================================================
// 5. LOAD DATA FROM API
// =========================================================

async function loadSummary() {

    const summary = await fetchJSON(
        ENDPOINTS.summary
    );

    renderSummary(summary);
}

async function loadPaymentsChart() {

    const selector = byId("chartPeriod");

    const months = Number(
        selector?.value ?? 6
    );

    const chart = byId("paymentChart");

    if (chart) {
        chart.innerHTML = `
            <div class="loading-state">
                Memuat grafik pembayaran...
            </div>
        `;
    }

    try {

        const rows = await fetchJSON(
            `${ENDPOINTS.paymentsChart}?months=${months}`
        );

        renderPaymentsChart(rows, months);

    } catch (error) {

        showMessage(
            chart,
            `Grafik tidak dapat dimuat: ${error.message}`,
            true
        );

        throw error;
    }
}

async function loadRecentPayments() {

    const tbody = byId("paymentTableBody");

    if (tbody) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    Memuat data pembayaran...
                </td>
            </tr>
        `;
    }

    const payments = await fetchJSON(
        `${ENDPOINTS.recentPayments}?limit=10`
    );

    renderRecentPayments(payments);
}

// =========================================================
// 6. REFRESH DASHBOARD
// =========================================================

async function refreshDashboard() {

    const refreshButton = byId("refreshButton");

    if (refreshButton) {
        refreshButton.disabled = true;
        refreshButton.textContent = "Memuat...";
    }

    const tasks = [

        {
            name: "Ringkasan",
            run: loadSummary,

            fallback: () => {

                [
                    "totalRooms",
                    "occupiedRooms",
                    "availableRooms",
                    "activeResidents"
                ].forEach(id => {

                    const element = byId(id);

                    if (element) {
                        element.textContent = "—";
                    }
                });

                if (byId("monthlyRevenue")) {
                    byId("monthlyRevenue").textContent = "—";
                }

                if (byId("totalOutstanding")) {
                    byId("totalOutstanding").textContent = "—";
                }
            }
        },

        {
            name: "Grafik",
            run: loadPaymentsChart,
            fallback: () => {}
        },

        {
            name: "Pembayaran",
            run: loadRecentPayments,

            fallback: () => {

                showMessage(
                    byId("paymentTableBody"),
                    "Riwayat pembayaran gagal dimuat.",
                    true
                );
            }
        }

    ];

    const results = await Promise.allSettled(
        tasks.map(task => task.run())
    );

    results.forEach((result, index) => {

        if (result.status === "rejected") {

            console.error(
                `Gagal memuat ${tasks[index].name}:`,
                result.reason
            );

            tasks[index].fallback();
        }
    });

    if (refreshButton) {
        refreshButton.disabled = false;
        refreshButton.textContent = "↻ Refresh Data";
    }
}

// =========================================================
// 7. INITIALIZATION
// =========================================================

function initializeDashboard() {

    // Identitas admin dan tombol keluar di sidebar
    const user = Auth.getUser();
    const emailElement = byId("adminEmail");

    if (user && emailElement) {
        emailElement.textContent = user.email;
    }

    byId("logoutButton")?.addEventListener("click", () => Auth.logout());

    // Tanggal saat ini
    const dateElement = byId("currentDate");

    if (dateElement) {

        dateElement.textContent =
            new Intl.DateTimeFormat("id-ID", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            }).format(new Date());
    }

    // Tombol refresh
    const refreshButton = byId("refreshButton");

    if (refreshButton) {

        refreshButton.addEventListener(
            "click",
            refreshDashboard
        );
    }

    // Filter grafik
    const chartPeriod = byId("chartPeriod");

    if (chartPeriod) {

        chartPeriod.addEventListener(
            "change",
            loadPaymentsChart
        );
    }

    // Memuat dashboard pertama kali
    refreshDashboard();
}

// Menjalankan setelah HTML selesai dimuat
document.addEventListener(
    "DOMContentLoaded",
    initializeDashboard
);
