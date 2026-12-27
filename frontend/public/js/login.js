
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const loginForm = document.getElementById("loginForm");
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const loginButton = document.getElementById("loginButton");
    const loginMessage = document.getElementById("loginMessage");
    const togglePassword = document.getElementById("togglePassword");

    // =================================================
    // REDIRECT BERDASARKAN ROLE
    // =================================================

    function redirectByRole(role) {
        if (role === "admin") {
            window.location.replace("dashboard.html");
            return;
        }

        if (role === "penghuni") {
            window.location.replace("resident.html");
            return;
        }

        Auth.clearSession();

        showMessage("Role pengguna tidak dikenali.");
    }

    // Jika sesi sebelumnya masih tersedia
    if (Auth.isAuthenticated()) {
        const user = Auth.getUser();

        if (user) {
            redirectByRole(user.role);
            return;
        }
    }

    // =================================================
    // MESSAGE
    // =================================================

    function showMessage(message, type = "error") {
        loginMessage.textContent = message;
        loginMessage.className = `login-message ${type}`;
    }

    function clearMessage() {
        loginMessage.textContent = "";
        loginMessage.className = "login-message";
    }

    // =================================================
    // TOGGLE PASSWORD
    // =================================================

    togglePassword.addEventListener("click", () => {

        const show = passwordInput.type === "password";

        passwordInput.type = show ? "text" : "password";

        togglePassword.textContent =
            show ? "Sembunyikan" : "Lihat";

        togglePassword.setAttribute(
            "aria-label",
            show ? "Sembunyikan password" : "Tampilkan password"
        );
    });

    // =================================================
    // LOGIN PROCESS
    // =================================================

    loginForm.addEventListener("submit", async (event) => {

        event.preventDefault();
        clearMessage();

        const email = emailInput.value.trim();
        const password = passwordInput.value;

        if (!email || !password) {
            showMessage("Email dan password wajib diisi.");
            return;
        }

        loginButton.disabled = true;
        loginButton.textContent = "Memproses login...";

        try {

            const formData = new URLSearchParams();

            formData.append("username", email);
            formData.append("password", password);

            // CSR
            const response = await fetch(
                `${API_BASE_URL}/auth/login`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/x-www-form-urlencoded",
                        "Accept": "application/json"
                    },
                    credentials: "include",
                    body: formData.toString()
                }
            );


            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Email atau password salah."
                );
            }

            if (!result.access_token) {
                throw new Error("Token login tidak ditemukan.");
            }

            // Simpan token sementara untuk verifikasi identitas
            sessionStorage.setItem(
                "access_token",
                result.access_token
            );

            // Verifikasi identitas melalui backend
            const meResponse = await Auth.apiFetch("/auth/me");

            const meResult = await meResponse.json();

            if (!meResponse.ok || !meResult.success) {
                throw new Error(
                    meResult.detail ||
                    "Gagal memverifikasi identitas."
                );
            }

            const user = meResult.data;

            if (!user || !["admin", "penghuni"].includes(user.role)) {
                throw new Error("Role pengguna tidak valid.");
            }

            // Simpan sesi berdasarkan identitas dari backend
            Auth.saveSession({
                access_token: result.access_token,
                user: user
            });

            showMessage(
                "Login berhasil. Mengarahkan ke dashboard...",
                "success"
            );

            // Redirect
            setTimeout(() => {
                redirectByRole(user.role);
            }, 500);

        } catch (error) {

            Auth.clearSession();

            showMessage(
                error.message || "Terjadi kesalahan saat login."
            );

            loginButton.disabled = false;
            loginButton.textContent = "Masuk ke OneKost";
        }
    });

});
