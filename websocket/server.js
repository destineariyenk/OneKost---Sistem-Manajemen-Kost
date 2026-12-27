
const WebSocket = require("ws");

const PORT = 8080;
const API_BASE_URL = "http://127.0.0.1:8000";

const server = new WebSocket.Server({
    port: PORT
});

// Hanya menyimpan pengguna yang sudah terautentikasi.
const clients = new Map();

console.log(`WebSocket server berjalan di port ${PORT}`);

function send(socket, data) {
    if (socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify(data));
    }
}

function broadcast(data) {
    clients.forEach((user, socket) => {
        send(socket, data);
    });
}

function broadcastOnlineUsers() {
    broadcast({
        type: "online_users",
        count: clients.size,
        timestamp: new Date().toISOString()
    });
}

async function authenticateUser(token) {
    const response = await fetch(`${API_BASE_URL}/auth/me`, {
        method: "GET",
        headers: {
            Authorization: `Bearer ${token}`,
            Accept: "application/json"
        }
    });

    if (!response.ok) {
        throw new Error("Autentikasi gagal.");
    }

    const result = await response.json();

    if (
        !result.success ||
        !result.data ||
        !result.data.id ||
        !result.data.email ||
        !result.data.role
    ) {
        throw new Error("Identitas pengguna tidak valid.");
    }

    return result.data;
}

server.on("connection", (socket) => {
    console.log("Koneksi WebSocket baru.");

    let authenticated = false;
    let authenticating = false;

    // Pengguna harus melakukan autentikasi segera setelah koneksi.
    const authTimeout = setTimeout(() => {
        if (!authenticated) {
            socket.close(1008, "Autentikasi diperlukan.");
        }
    }, 10000);

    socket.on("message", async (rawMessage) => {
        let data;

        try {
            data = JSON.parse(rawMessage.toString());
        } catch {
            send(socket, {
                type: "error",
                message: "Format pesan tidak valid."
            });
            return;
        }

        // AUTENTIKASI
        if (data.type === "authenticate") {
            if (authenticated || authenticating) {
                return;
            }

            authenticating = true;

            try {
                if (
                    typeof data.token !== "string" ||
                    !data.token.trim()
                ) {
                    throw new Error("Token tidak tersedia.");
                }

                const user = await authenticateUser(data.token);

                if (socket.readyState !== WebSocket.OPEN) {
                    return;
                }

                authenticated = true;
                clients.set(socket, user);

                clearTimeout(authTimeout);

                console.log(
                    `Terautentikasi: ${user.email} (${user.role}), ID: ${user.id}`
                );

                send(socket, {
                    type: "auth_success",
                    user: {
                        id: user.id,
                        email: user.email,
                        role: user.role
                    },
                    timestamp: new Date().toISOString()
                });

                broadcastOnlineUsers();

            } catch (error) {
                console.log("Autentikasi ditolak:", error.message);

                send(socket, {
                    type: "auth_error",
                    message: "Token tidak valid atau sesi sudah berakhir."
                });

                socket.close(1008, "Autentikasi gagal.");
            }

            return;
        }

        // Pesan hanya boleh dikirim pengguna terautentikasi.
        if (!authenticated) {
            socket.close(1008, "Silakan autentikasi terlebih dahulu.");
            return;
        }

        if (data.type === "chat") {
            const text = String(data.message || "").trim();

            if (!text || text.length > 500) {
                return;
            }

            const user = clients.get(socket);

            broadcast({
                type: "chat",
                message: text,
                sender: {
                    id: user.id,
                    email: user.email,
                    role: user.role
                },
                timestamp: new Date().toISOString()
            });
        }
    });

    socket.on("close", () => {
        clearTimeout(authTimeout);

        if (clients.has(socket)) {
            const user = clients.get(socket);

            console.log(
                `Pengguna terputus: ${user.email}`
            );

            clients.delete(socket);

            broadcastOnlineUsers();
        }
    });

    socket.on("error", (error) => {
        console.error("WebSocket error:", error.message);
    });
});

// Update otomatis setiap 5 detik.
setInterval(() => {
    broadcast({
        type: "automatic_update",
        message: "Data monitoring otomatis OneKost.",
        timestamp: new Date().toISOString()
    });
}, 5000);
