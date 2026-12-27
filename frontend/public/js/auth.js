
const API_BASE_URL = "http://127.0.0.1:8000";

const Auth = {
    // Menyimpan token dan identitas pengguna
    saveSession(data) {
        if (!data.access_token || !data.user) {
            throw new Error("Respons login tidak lengkap.");
        }

        sessionStorage.setItem("access_token", data.access_token);
        sessionStorage.setItem("user", JSON.stringify(data.user));
    },

    // Mengambil token
    getToken() {
        return sessionStorage.getItem("access_token");
    },

    // Mengambil identitas pengguna
    getUser() {
        const user = sessionStorage.getItem("user");

        try {
            return user ? JSON.parse(user) : null;
        } catch {
            this.clearSession();
            return null;
        }
    },

    // Memeriksa apakah pengguna sudah login
    isAuthenticated() {
        return Boolean(this.getToken() && this.getUser());
    },

    // Request API dengan JWT
    async apiFetch(endpoint, options = {}) {
        const token = this.getToken();

        const headers = new Headers(options.headers || {});
        headers.set("Accept", "application/json");

        if (token) {
            headers.set("Authorization", `Bearer ${token}`);
        }

        const response = await fetch(
            `${API_BASE_URL}${endpoint}`,
            {
                ...options,
                headers
            }
        );

        if (response.status === 401) {
            this.clearSession();
            window.location.replace("login.html");
            throw new Error("Sesi berakhir. Silakan login kembali.");
        }

        return response;
    },

    // Memastikan pengguna memiliki role yang diizinkan
    requireAuth(allowedRoles = []) {
        if (!this.isAuthenticated()) {
            window.location.replace("login.html");
            return false;
        }

        const user = this.getUser();

        if (
            allowedRoles.length > 0 &&
            !allowedRoles.includes(user.role)
        ) {
            window.location.replace("login.html");
            return false;
        }

        return true;
    },

    // Menghapus sesi
    clearSession() {
        sessionStorage.removeItem("access_token");
        sessionStorage.removeItem("user");
    },

    // Logout
    logout() {
        this.clearSession();
        window.location.replace("login.html");
    }
};

window.Auth = Auth;
