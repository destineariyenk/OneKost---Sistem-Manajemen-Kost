
// =====================================================
// ONEKOST - REALTIME MONITORING
// Mendukung Admin dan Penghuni
// =====================================================

const WS_URL = "ws://127.0.0.1:8080";

let socket = null;
let messageCount = 0;
let updateCount = 0;

let reconnectTimer = null;
let reconnectAttempts = 0;

let authenticated = false;
let authRejected = false;
let manuallyClosed = false;

const MAX_RECONNECT_ATTEMPTS = 10;

// =====================================================
// 1. IDENTITAS PENGGUNA
// =====================================================

const currentUser = window.Auth?.getUser();
const token = window.Auth?.getToken();

function normalizeRole(role) {
    return String(role || "").toLowerCase().trim();
}

const userRole = normalizeRole(currentUser?.role);

const isAdmin = userRole === "admin" ||
                userRole.includes("administrator");

const isResident = userRole === "penghuni" ||
                   userRole === "resident";

if (!token || !currentUser) {
    window.location.replace("login.html");
}

if (!isAdmin && !isResident) {
    window.Auth?.clearSession();
    window.location.replace("login.html");
}

// =====================================================
// 2. ELEMENT HTML
// =====================================================

const connectionStatus =
    document.getElementById("connectionStatus");

const connectionDescription =
    document.getElementById("connectionDescription");

const onlineCount =
    document.getElementById("onlineCount");

const messageCountElement =
    document.getElementById("messageCount");

const updateCountElement =
    document.getElementById("updateCount");

const chatHistory =
    document.getElementById("chatHistory");

const activityHistory =
    document.getElementById("activityHistory");

const chatForm =
    document.getElementById("chatForm");

const chatInput =
    document.getElementById("chatInput");

const sendButton =
    document.getElementById("sendButton");

const logoutButton =
    document.getElementById("logoutButton");

// =====================================================
// 4. PENGATURAN PROFIL
// =====================================================

function setupProfile() {

    const profileName =
        document.getElementById("profileName");

    const profileRole =
        document.getElementById("profileRole");

    const profileAvatar =
        document.getElementById("profileAvatar");

    profileName.textContent =
        currentUser.email || "Pengguna OneKost";

    profileRole.textContent =
        isAdmin ? "Administrator" : "Penghuni OneKost";

    profileAvatar.textContent =
        (currentUser.email || "U").charAt(0).toUpperCase();

}

// =====================================================
// 5. PENGATURAN TAMPILAN BERDASARKAN ROLE
// =====================================================


function setupRoleFeatures() {

    document.body.classList.remove(
        "admin-monitoring",
        "resident-monitoring"
    );

    document.body.classList.add(
        isAdmin
            ? "admin-monitoring"
            : "resident-monitoring"
    );

    document.querySelectorAll("[data-admin-only]")
        .forEach(element => {
            element.style.display = isAdmin ? "" : "none";
        });

    document.querySelectorAll("[data-resident-only]")
        .forEach(element => {
            element.style.display = isAdmin ? "none" : "";
        });

    // Judul halaman mengikuti role
    const title = isAdmin ? "Chat & Monitoring" : "Chat Kost";
    document.title = `${title} | OneKost`;
    document.getElementById("pageTitle").textContent = title;
    document.getElementById("pageSubtitle").textContent = isAdmin
        ? "Balas pesan penghuni dan pantau koneksi secara realtime."
        : "Ngobrol dengan pengelola kost secara realtime.";
    document.getElementById("sidebarLabel").textContent =
        "MENU UTAMA";
    document.getElementById("brandLink").href =
        isAdmin ? "dashboard.html" : "resident.html";

    // Pesan cepat hanya mengisi kolom, tidak langsung terkirim
    document.querySelectorAll(".quick").forEach(button => {
        button.addEventListener("click", () => {
            if (chatInput.disabled) return;
            chatInput.value = button.dataset.text;
            chatInput.focus();
        });
    });

}

// =====================================================
// 6. FORMAT WAKTU
// =====================================================

function getTime(timestamp) {

    return new Date(timestamp).toLocaleTimeString(
        "id-ID",
        {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit"
        }
    );

}

// =====================================================
// 7. MENAMPILKAN AKTIVITAS SISTEM
// =====================================================

function addActivity(title, detail, timestamp) {

    if (!isAdmin) return;

    const item = document.createElement("div");

    item.className = "activity-item";

    const heading = document.createElement("strong");
    heading.textContent = title;

    const description = document.createElement("p");
    description.textContent = detail;

    const time = document.createElement("small");
    time.textContent = getTime(timestamp);

    item.append(heading, description, time);

    activityHistory.prepend(item);

    if (activityHistory.children.length > 100) {
        activityHistory.lastElementChild.remove();
    }

}

// =====================================================
// 8. MENAMPILKAN PESAN CHAT
// =====================================================


function addChatMessage(message, sender, timestamp) {

    if (chatHistory.querySelector(".empty-message")) {
        chatHistory.innerHTML = "";
    }

    const item = document.createElement("div");

    const role = normalizeRole(sender.role);

    // Posisi bubble berdasarkan role pengirim.
    const isAdminSender =
        role === "admin" || role.includes("administrator");

    const isResidentSender =
        role === "penghuni" || role === "resident";

    // Posisi bubble mengikuti siapa yang membuka halaman:
    // pesan sendiri di kanan, pesan orang lain di kiri.
    const isMine = sender.email && currentUser.email
        ? sender.email === currentUser.email
        : String(sender.id) === String(currentUser.id);

    item.className = isMine ? "chat-item mine" : "chat-item other";

    // Identitas pengirim
    const heading = document.createElement("strong");

    const roleLabel = isAdminSender
        ? "Admin"
        : isResidentSender
            ? "Penghuni"
            : sender.role;

    heading.className = "chat-sender";
    heading.textContent = isMine ? "Anda" : `${roleLabel} · ${sender.email}`;

    // Isi pesan
    const content = document.createElement("p");

    content.className = "chat-text";
    content.textContent = message;

    // Waktu pesan
    const time = document.createElement("small");

    time.className = "chat-time";
    time.textContent = getTime(timestamp);

    item.append(heading, content, time);

    chatHistory.appendChild(item);

    chatHistory.scrollTop = chatHistory.scrollHeight;

    // Batasi riwayat tampilan
    while (chatHistory.children.length > 100) {
        chatHistory.firstElementChild.remove();
    }

}


// =====================================================
// 9. STATUS KONEKSI
// =====================================================

function setConnectionStatus(status, description, connected = false) {

    connectionStatus.textContent = status;

    connectionDescription.textContent = description;

    connectionStatus.classList.toggle(
        "connected",
        connected
    );

}

// =====================================================
// 10. MENGAKTIFKAN FORM CHAT
// =====================================================

function setChatEnabled(enabled) {

    chatInput.disabled = !enabled;
    sendButton.disabled = !enabled;

}

// =====================================================
// 11. AUTENTIKASI WEBSOCKET
// =====================================================

function connectWebSocket() {

    if (manuallyClosed || authRejected) return;

    if (!window.Auth?.getToken()) {
        window.location.replace("login.html");
        return;
    }

    if (
        socket &&
        (
            socket.readyState === WebSocket.OPEN ||
            socket.readyState === WebSocket.CONNECTING
        )
    ) {
        return;
    }

    setConnectionStatus(
        "Menghubungkan",
        "Menghubungkan ke server WebSocket..."
    );

    setChatEnabled(false);

    socket = new WebSocket(WS_URL);

    socket.onopen = () => {

        setConnectionStatus(
            "Mengautentikasi",
            "Memvalidasi identitas pengguna..."
        );

        socket.send(JSON.stringify({
            type: "authenticate",
            token: window.Auth.getToken()
        }));

    };

    // =================================================
    // 12. MENERIMA PESAN SERVER
    // =================================================

    socket.onmessage = (event) => {

        let data;

        try {
            data = JSON.parse(event.data);
        } catch {
            console.error("Format pesan server tidak valid.");
            return;
        }

        // AUTENTIKASI BERHASIL

        if (data.type === "auth_success") {

            authenticated = true;
            reconnectAttempts = 0;

            setConnectionStatus(
                "Terhubung",
                `Login sebagai ${data.user.email} (${data.user.role})`,
                true
            );

            setChatEnabled(true);

            addActivity(
                "Autentikasi berhasil",
                `${data.user.email} | Role: ${data.user.role} | ID: ${data.user.id}`,
                data.timestamp
            );

            return;
        }

        // AUTENTIKASI DITOLAK

        if (data.type === "auth_error") {

            authRejected = true;
            authenticated = false;

            setChatEnabled(false);

            setConnectionStatus(
                "Ditolak",
                data.message
            );

            addActivity(
                "Autentikasi gagal",
                data.message,
                new Date().toISOString()
            );

            window.Auth.clearSession();

            socket.close();

            setTimeout(() => {
                window.location.replace("login.html");
            }, 1500);

            return;
        }

        // PENGGUNA ONLINE

        if (data.type === "online_users") {

            if (isAdmin) {

                onlineCount.textContent = data.count;

                addActivity(
                    "Pengguna online diperbarui",
                    `Jumlah pengguna online: ${data.count}`,
                    data.timestamp
                );

            }

            return;
        }

        // PESAN CHAT

        if (data.type === "chat") {

            messageCount++;

            if (isAdmin) {
                messageCountElement.textContent = messageCount;
            }

            addChatMessage(
                data.message,
                data.sender,
                data.timestamp
            );

            addActivity(
                "Pesan diterima",
                `${data.sender.email}: ${data.message}`,
                data.timestamp
            );

            return;
        }

        // UPDATE OTOMATIS

        if (data.type === "automatic_update") {

            if (isAdmin) {

                updateCount++;

                updateCountElement.textContent = updateCount;

                addActivity(
                    "Update otomatis",
                    data.message,
                    data.timestamp
                );

            }

            return;
        }

        // ERROR SERVER

        if (data.type === "error") {

            addActivity(
                "Kesalahan",
                data.message,
                new Date().toISOString()
            );

        }

    };

    // =================================================
    // 13. KONEKSI TERPUTUS
    // =================================================

    socket.onclose = () => {

        authenticated = false;

        setChatEnabled(false);

        setConnectionStatus(
            "Terputus",
            "Koneksi WebSocket terputus."
        );

        if (isAdmin) {
            onlineCount.textContent = "0";
        }

        if (manuallyClosed || authRejected) return;

        if (!window.Auth?.getToken()) {
            window.location.replace("login.html");
            return;
        }

        if (reconnectAttempts >= MAX_RECONNECT_ATTEMPTS) {

            setConnectionStatus(
                "Gagal Terhubung",
                "Batas percobaan koneksi ulang tercapai."
            );

            return;
        }

        reconnectAttempts++;

        addActivity(
            "Koneksi terputus",
            `Percobaan koneksi ulang ke-${reconnectAttempts}.`,
            new Date().toISOString()
        );

        reconnectTimer = setTimeout(() => {
            connectWebSocket();
        }, 3000);

    };

    socket.onerror = (error) => {

        console.error("WebSocket error:", error);

    };

}

// =====================================================
// 14. MENGIRIM PESAN CHAT
// =====================================================

chatForm.addEventListener("submit", (event) => {

    event.preventDefault();

    const message = chatInput.value.trim();

    if (
        !message ||
        !socket ||
        socket.readyState !== WebSocket.OPEN ||
        !authenticated
    ) {
        return;
    }

    socket.send(JSON.stringify({
        type: "chat",
        message: message
    }));

    chatInput.value = "";

    chatInput.focus();

});

// =====================================================
// 15. LOGOUT
// =====================================================

logoutButton.addEventListener("click", () => {

    manuallyClosed = true;

    clearTimeout(reconnectTimer);

    authenticated = false;

    setChatEnabled(false);

    if (socket) {
        socket.close();
    }

    window.Auth.logout();

});

// =====================================================
// 16. INISIALISASI
// =====================================================

if (token && currentUser && (isAdmin || isResident)) {

    setupProfile();

    setupRoleFeatures();

    connectWebSocket();

}
