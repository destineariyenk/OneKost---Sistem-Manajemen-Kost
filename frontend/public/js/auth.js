
"use strict";

const API_BASE_URL = "http://127.0.0.1:8000";

const Auth = {
    saveSession(data) {
        if (!data.access_token || !data.user) {
            throw new Error("Respons login tidak lengkap.");
        }

        sessionStorage.setItem("access_token", data.access_token);
        sessionStorage.setItem("user", JSON.stringify(data.user));
    },

    getToken() {
        return sessionStorage.getItem("access_token");
    },

    getUser() {
        const user = sessionStorage.getItem("user");

        try {
            return user ? JSON.parse(user) : null;
        } catch {
            this.clearSession();
            return null;
        }
    },

    isAuthenticated() {
        return Boolean(this.getToken() && this.getUser());
    },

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
                headers,
                credentials: "include"
            }
        );

        if (response.status === 401) {
            this.clearSession();
            window.location.replace("login.html");
            throw new Error("Sesi berakhir. Silakan login kembali.");
        }

        return response;
    },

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

    clearSession() {
        sessionStorage.removeItem("access_token");
        sessionStorage.removeItem("user");

        fetch(`${API_BASE_URL}/auth/logout`, {
            method: "POST",
            credentials: "include"
        }).catch(() => {});
    },

    logout() {
        this.clearSession();
        window.location.replace("login.html");
    }
};

window.Auth = Auth;
