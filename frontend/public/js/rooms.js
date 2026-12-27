
"use strict";

// =====================================================
// 1. PROTEKSI HALAMAN - KHUSUS ADMIN
// =====================================================

if (!window.Auth || !Auth.requireAuth(["admin"])) {
    throw new Error("Akses khusus administrator.");
}

// =====================================================
// 2. KONFIGURASI API
// =====================================================

const ROOMS_ENDPOINT = "/rooms/";

let rooms = [];
let editingRoomId = null;
let deletingRoomId = null;
let toastTimer = null;

// =====================================================
// 3. HELPER
// =====================================================

const byId = id => document.getElementById(id);

// Format Rupiah
const rupiahFormatter = new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0
});

function formatRupiah(value) {
    return rupiahFormatter.format(Number(value) || 0);
}

// Escape HTML untuk keamanan tampilan
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

// Notifikasi
function showToast(message, type = "success") {
    const toast = byId("toast");

    toast.textContent = message;
    toast.className = `toast show ${type}`;

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        toast.className = "toast";
    }, 3500);
}

// =====================================================
// 4. API REQUEST DENGAN JWT
// =====================================================

async function apiRequest(url, options = {}) {

    const headers = new Headers(options.headers || {});

    headers.set("Accept", "application/json");

    if (options.body) {
        headers.set("Content-Type", "application/json");
    }

    const response = await Auth.apiFetch(url, {
        ...options,
        headers
    });

    let result;

    try {
        result = await response.json();
    } catch {
        throw new Error(
            "Server memberikan respons yang tidak valid."
        );
    }

    if (response.status === 401) {
        Auth.logout();
        throw new Error("Sesi berakhir. Silakan login kembali.");
    }

    if (response.status === 403) {
        throw new Error(
            result.detail ||
            result.message ||
            "Akses ditolak. Khusus administrator."
        );
    }

    if (!response.ok || result.success === false) {
        throw new Error(
            result.message ||
            result.detail ||
            "Permintaan gagal diproses."
        );
    }

    return result.data ?? result;
}

// =====================================================
// 5. IDENTITAS ADMIN DAN LOGOUT
// =====================================================

function initializeAdmin() {

    const currentUser = Auth.getUser();

    if (currentUser) {
        byId("adminEmail").textContent = currentUser.email;
    }

    byId("logoutButton").addEventListener("click", () => {
        Auth.logout();
    });
}

// =====================================================
// 6. READ - AMBIL DATA KAMAR
// =====================================================

async function loadRooms() {

    const tbody = byId("roomTableBody");

    tbody.innerHTML = `
        <tr>
            <td colspan="6" class="table-message">
                Memuat data kamar...
            </td>
        </tr>
    `;

    try {

        const data = await apiRequest(ROOMS_ENDPOINT);

        if (!Array.isArray(data)) {
            throw new Error("Format data kamar tidak sesuai.");
        }

        rooms = data;

        renderStatistics();
        renderTypeFilter();
        renderRooms();

    } catch (error) {

        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="table-message">
                    ${escapeHTML(error.message)}
                </td>
            </tr>
        `;

        showToast(error.message, "error");
    }
}

// =====================================================
// 7. STATISTIK KAMAR
// =====================================================

function renderStatistics() {

    const total = rooms.length;

    const available = rooms.filter(room =>
        room.status === "tersedia"
    ).length;

    const occupied = rooms.filter(room =>
        room.status === "terisi"
    ).length;

    byId("totalRooms").textContent = total;
    byId("availableRooms").textContent = available;
    byId("occupiedRooms").textContent = occupied;
}

// =====================================================
// 8. FILTER TIPE KAMAR
// =====================================================

function renderTypeFilter() {

    const select = byId("filterType");

    const previousValue = select.value;

    const types = [...new Set(
        rooms.map(room => room.tipe).filter(Boolean)
    )].sort();

    select.innerHTML = `
        <option value="">Semua Tipe</option>

        ${types.map(type => `
            <option value="${escapeHTML(type)}">
                ${escapeHTML(type)}
            </option>
        `).join("")}
    `;

    select.value = types.includes(previousValue)
        ? previousValue
        : "";
}

// =====================================================
// 9. READ - TAMPILKAN TABEL KAMAR
// =====================================================

function renderRooms() {

    const tbody = byId("roomTableBody");

    const keyword = byId("searchRoom").value
        .trim()
        .toLowerCase();

    const statusFilter = byId("filterStatus").value;
    const typeFilter = byId("filterType").value;

    const filteredRooms = rooms.filter(room => {

        const matchesKeyword = String(room.nomor)
            .toLowerCase()
            .includes(keyword);

        const matchesStatus = !statusFilter ||
            room.status === statusFilter;

        const matchesType = !typeFilter ||
            room.tipe === typeFilter;

        return matchesKeyword &&
            matchesStatus &&
            matchesType;
    });

    byId("roomCount").textContent =
        `${filteredRooms.length} Kamar`;

    byId("tableInfo").textContent =
        `Menampilkan ${filteredRooms.length} dari ${rooms.length} kamar`;

    if (filteredRooms.length === 0) {

        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="table-message">
                    Tidak ada kamar yang ditemukan.
                </td>
            </tr>
        `;

        return;
    }

    tbody.innerHTML = filteredRooms.map((room, index) => {

        const occupied = room.status === "terisi";

        const statusClass = occupied
            ? "status-occupied"
            : "status-available";

        const statusLabel = occupied
            ? "Terisi"
            : room.status === "tersedia"
                ? "Tersedia"
                : room.status;

        return `
            <tr>

                <td>${index + 1}</td>

                <td>
                    <span class="room-number">
                        ${escapeHTML(room.nomor)}
                    </span>
                </td>

                <td>${escapeHTML(room.tipe)}</td>

                <td>
                    <span class="price">
                        ${formatRupiah(room.harga)}
                    </span>
                </td>

                <td>
                    <span class="status-badge ${statusClass}">
                        ${escapeHTML(statusLabel)}
                    </span>
                </td>

                <td>
                    <div class="action-buttons">

                        <button
                            class="icon-button"
                            title="Edit kamar"
                            data-action="edit"
                            data-id="${Number(room.id)}">
                            ✎
                        </button>

                        <button
                            class="icon-button delete"
                            title="Hapus kamar"
                            data-action="delete"
                            data-id="${Number(room.id)}">
                            ×
                        </button>

                    </div>
                </td>

            </tr>
        `;

    }).join("");
}

// =====================================================
// 10. CREATE DAN UPDATE - MODAL
// =====================================================

function openRoomModal(room = null) {

    editingRoomId = room ? room.id : null;

    byId("roomForm").reset();

    byId("modalTitle").textContent = room
        ? "Edit Kamar"
        : "Tambah Kamar";

    byId("modalDescription").textContent = room
        ? "Perbarui informasi kamar."
        : "Masukkan informasi kamar baru.";

    byId("saveRoomButton").textContent = room
        ? "Simpan Perubahan"
        : "Simpan Kamar";

    if (room) {

        byId("roomNumber").value = room.nomor;
        byId("roomType").value = room.tipe;
        byId("roomPrice").value = room.harga;

    }

    byId("roomModal").classList.add("show");
}

function closeRoomModal() {

    byId("roomModal").classList.remove("show");

    editingRoomId = null;
}

// =====================================================
// 11. CREATE DAN UPDATE - SIMPAN DATA
// =====================================================

async function saveRoom(event) {

    event.preventDefault();

    const button = byId("saveRoomButton");

    const nomor = byId("roomNumber").value.trim();
    const tipe = byId("roomType").value.trim();
    const harga = Number(byId("roomPrice").value);

    if (
        !nomor ||
        !tipe ||
        !Number.isFinite(harga) ||
        harga <= 0
    ) {

        showToast(
            "Lengkapi data kamar dengan benar.",
            "error"
        );

        return;
    }

    const duplicate = rooms.some(room =>
        room.nomor.toLowerCase() === nomor.toLowerCase() &&
        room.id !== editingRoomId
    );

    if (duplicate) {

        showToast(
            "Nomor kamar sudah digunakan.",
            "error"
        );

        return;
    }

    const payload = {
        nomor,
        tipe,
        harga
    };

    const isEditing = editingRoomId !== null;

    const url = isEditing
        ? `${ROOMS_ENDPOINT}${editingRoomId}`
        : ROOMS_ENDPOINT;

    button.disabled = true;
    button.textContent = "Menyimpan...";

    try {

        await apiRequest(url, {
            method: isEditing ? "PUT" : "POST",
            body: JSON.stringify(payload)
        });

        closeRoomModal();

        showToast(
            isEditing
                ? "Data kamar berhasil diperbarui."
                : "Kamar berhasil ditambahkan."
        );

        await loadRooms();

    } catch (error) {

        showToast(error.message, "error");

    } finally {

        button.disabled = false;

        button.textContent = isEditing
            ? "Simpan Perubahan"
            : "Simpan Kamar";
    }
}

// =====================================================
// 12. DELETE - KONFIRMASI
// =====================================================

function openDeleteModal(roomId) {

    const room = rooms.find(
        item => item.id === roomId
    );

    if (!room) return;

    deletingRoomId = roomId;

    byId("deleteMessage").textContent =
        `Apakah kamu yakin ingin menghapus kamar ${room.nomor}?`;

    byId("deleteModal").classList.add("show");
}

function closeDeleteModal() {

    byId("deleteModal").classList.remove("show");

    deletingRoomId = null;
}

// =====================================================
// 13. DELETE - HAPUS DATA
// =====================================================

async function deleteRoom() {

    if (deletingRoomId === null) return;

    const button = byId("confirmDelete");

    button.disabled = true;
    button.textContent = "Menghapus...";

    try {

        await apiRequest(
            `${ROOMS_ENDPOINT}${deletingRoomId}`,
            {
                method: "DELETE"
            }
        );

        closeDeleteModal();

        showToast("Kamar berhasil dihapus.");

        await loadRooms();

    } catch (error) {

        showToast(error.message, "error");

    } finally {

        button.disabled = false;
        button.textContent = "Ya, Hapus";
    }
}

// =====================================================
// 14. EVENT LISTENERS
// =====================================================

function initializeRooms() {

    // Identitas Admin dan logout
    initializeAdmin();

    // Tambah kamar
    byId("addRoomButton").addEventListener("click", () => {
        openRoomModal();
    });

    // Tutup modal
    byId("closeModal").addEventListener(
        "click",
        closeRoomModal
    );

    byId("cancelModal").addEventListener(
        "click",
        closeRoomModal
    );

    // Submit form
    byId("roomForm").addEventListener(
        "submit",
        saveRoom
    );

    // Search
    byId("searchRoom").addEventListener(
        "input",
        renderRooms
    );

    // Filter
    byId("filterStatus").addEventListener(
        "change",
        renderRooms
    );

    byId("filterType").addEventListener(
        "change",
        renderRooms
    );

    // Refresh
    byId("refreshButton").addEventListener(
        "click",
        loadRooms
    );

    // Event delegation untuk tombol edit dan hapus
    byId("roomTableBody").addEventListener(
        "click",
        event => {

            const button = event.target.closest(
                "button[data-action]"
            );

            if (!button) return;

            const roomId = Number(button.dataset.id);
            const action = button.dataset.action;

            const room = rooms.find(
                item => item.id === roomId
            );

            if (!room) return;

            if (action === "edit") {
                openRoomModal(room);
            }

            if (action === "delete") {
                openDeleteModal(roomId);
            }
        }
    );

    // Konfirmasi hapus
    byId("confirmDelete").addEventListener(
        "click",
        deleteRoom
    );

    byId("cancelDelete").addEventListener(
        "click",
        closeDeleteModal
    );

    // Tutup modal ketika klik area luar
    byId("roomModal").addEventListener(
        "click",
        event => {
            if (event.target === byId("roomModal")) {
                closeRoomModal();
            }
        }
    );

    byId("deleteModal").addEventListener(
        "click",
        event => {
            if (event.target === byId("deleteModal")) {
                closeDeleteModal();
            }
        }
    );

    // Tutup modal dengan Escape
    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {
            closeRoomModal();
            closeDeleteModal();
        }

    });

    // Ambil data awal
    loadRooms();
}

// =====================================================
// 15. INITIALIZATION
// =====================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeRooms
);
