
// Menu sidebar OneKost: satu sumber untuk semua halaman, sesuai role
(() => {
    "use strict";

    const ADMIN = [
        ["Dashboard", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>', "dashboard.html"],

        ["Manajemen Kamar", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V4a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v17"/><path d="M3 21h18"/><circle cx="15" cy="12" r="1"/></svg>', "rooms.html"],

        ["Data Penghuni", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16 4a4 4 0 0 1 0 8"/><path d="M18 14.5a7 7 0 0 1 4 6.5"/></svg>', "penghuni.html"],

        ["Penyewaan", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="15" r="5"/><path d="m11.5 11.5 9-9"/><path d="m17 6 3 3"/><path d="m14 9 2 2"/></svg>', "rentals.html"],

        ["Pembayaran", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18"/><path d="M6 6l10-3 1 3"/><circle cx="17" cy="15" r="1"/></svg>', "payments.html"],

        ["Pengaduan", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 2 20h20z"/><path d="M12 10v4"/><path d="M12 17h.01"/></svg>', "complaints.html"],

        ["Chat & Monitoring", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12.5 12h.01M16.5 12h.01"/></svg>', "monitoring.html"]
    ];

    const RESIDENT = [
        ["Dashboard", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>', "resident.html"],

        ["Pengaduan", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 2 20h20z"/><path d="M12 9v5"/><path d="M12 17h.01"/></svg>', "resident.html#pengaduan"],

        ["Chat Kost", '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.5 7.2L4 21l1.8-5A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12.5 12h.01M16.5 12h.01"/></svg>', "monitoring.html"]
    ];

    const nav = document.querySelector(".sidebar .nav-menu");

    if (!nav) return;

    const role = String(
        window.Auth?.getUser()?.role || ""
    ).toLowerCase();

    const page = location.pathname.split("/").pop();

    const menus = role === "penghuni"
        ? RESIDENT
        : ADMIN;

    nav.replaceChildren(
        ...menus.map(([label, icon, href]) => {

            const link = document.createElement("a");

            link.href = href;

            const targetPage = href.split("#")[0];

            link.className =
                targetPage === page
                    ? "nav-link active"
                    : "nav-link";

            link.title = label;

            const iconElement = document.createElement("span");

            iconElement.className = "nav-icon";

            // SVG berasal dari daftar ikon internal.
            iconElement.innerHTML = icon;

            const text = document.createElement("span");

            text.textContent = label;

            link.append(iconElement, text);

            return link;
        })
    );

})();
