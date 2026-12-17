// UnityGig Shared UI Utilities, Navbar, Footer & Toast Notifications

function renderNavbar(activePage = "") {
    const navEl = document.getElementById("ug-navbar-container");
    if (!navEl) return;

    const user = authStorage.getUser();
    const dashboardLink = user
        ? user.role === "admin"
            ? "admin-dashboard.html"
            : user.role === "worker"
            ? "worker-dashboard.html"
            : "customer-dashboard.html"
        : "login.html";

    const authButtons = user
        ? `
        <div class="d-flex align-items-center gap-2">
            <a href="${dashboardLink}" class="btn btn-ug-ivory btn-sm">
                <i class="bi bi-grid-1x2 me-1"></i>${escapeHtml(user.full_name.split(" ")[0])} (${user.role})
            </a>
            <button onclick="logoutUser()" class="btn btn-ug-outline btn-sm">Logout</button>
        </div>`
        : `
        <div class="d-flex align-items-center gap-2">
            <a href="login.html" class="btn btn-ug-outline btn-sm">Login</a>
            <a href="register.html" class="btn btn-ug-primary btn-sm">Register</a>
        </div>`;

    navEl.innerHTML = `
    <nav class="navbar navbar-expand-lg ug-navbar sticky-top">
        <div class="container">
            <a class="navbar-brand d-flex align-items-center gap-2" href="index.html">
                <img src="assets/images/logo.svg" alt="UnityGig" width="34" height="34">
                <span>UnityGig</span>
            </a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#ugMainNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="ugMainNav">
                <ul class="navbar-nav mx-auto mb-2 mb-lg-0 gap-lg-1">
                    <li class="nav-item"><a class="nav-link ${activePage === 'home' ? 'active' : ''}" href="index.html">Home</a></li>
                    <li class="nav-item"><a class="nav-link ${activePage === 'services' ? 'active' : ''}" href="services.html">Services</a></li>
                    <li class="nav-item"><a class="nav-link ${activePage === 'pooling' ? 'active' : ''}" href="community-pooling.html">Community Pooling</a></li>
                    <li class="nav-item"><a class="nav-link ${activePage === 'earnings' ? 'active' : ''}" href="earnings.html">FairPay</a></li>
                    <li class="nav-item"><a class="nav-link ${activePage === 'skillup' ? 'active' : ''}" href="skill-development.html">SkillUp</a></li>
                    <li class="nav-item"><a class="nav-link ${activePage === 'booking' ? 'active' : ''}" href="booking.html">Book Now</a></li>
                </ul>
                ${authButtons}
            </div>
        </div>
    </nav>`;
}

function renderFooter() {
    const footerEl = document.getElementById("ug-footer-container");
    if (!footerEl) return;

    footerEl.innerHTML = `
    <footer class="ug-footer mt-5">
        <div class="container">
            <div class="row g-4">
                <div class="col-lg-4">
                    <div class="d-flex align-items-center gap-2 mb-3">
                        <img src="assets/images/logo.svg" alt="UnityGig" width="32" height="32">
                        <h5 class="text-white mb-0">UnityGig</h5>
                    </div>
                    <p class="small opacity-75">
                        A community-owned cooperative gig platform connecting neighborhoods with verified local professionals through FairPay, Community Task Pooling, and SmartSkill matching.
                    </p>
                </div>
                <div class="col-6 col-lg-2">
                    <h6 class="text-white mb-3">Platform</h6>
                    <ul class="list-unstyled small d-grid gap-2">
                        <li><a href="services.html">Services</a></li>
                        <li><a href="community-pooling.html">Task Pooling</a></li>
                        <li><a href="earnings.html">FairPay</a></li>
                        <li><a href="skill-development.html">SkillUp</a></li>
                    </ul>
                </div>
                <div class="col-6 col-lg-3">
                    <h6 class="text-white mb-3">Accounts</h6>
                    <ul class="list-unstyled small d-grid gap-2">
                        <li><a href="login.html">Login</a></li>
                        <li><a href="register.html">Join as Customer</a></li>
                        <li><a href="register.html?role=worker">Become a Worker</a></li>
                        <li><a href="booking.html">Book a Service</a></li>
                    </ul>
                </div>
                <div class="col-lg-3">
                    <h6 class="text-white mb-3">Cooperative Support</h6>
                    <p class="small opacity-75 mb-1"><i class="bi bi-envelope me-2"></i>support@unitygig.org</p>
                    <p class="small opacity-75 mb-3"><i class="bi bi-geo-alt me-2"></i>Indiranagar, Bengaluru</p>
                    <div class="d-flex gap-3 fs-5">
                        <a href="#" aria-label="Twitter"><i class="bi bi-twitter-x"></i></a>
                        <a href="#" aria-label="LinkedIn"><i class="bi bi-linkedin"></i></a>
                        <a href="#" aria-label="Instagram"><i class="bi bi-instagram"></i></a>
                    </div>
                </div>
            </div>
            <hr class="border-secondary opacity-25 my-4">
            <div class="d-flex flex-wrap justify-content-between small opacity-75">
                <span>&copy; 2026 UnityGig Cooperative Platform. All rights reserved.</span>
                <span>Local Services. Fair Opportunities. Stronger Communities.</span>
            </div>
        </div>
    </footer>`;
}

function logoutUser() {
    authStorage.clearSession();
    window.location.href = "login.html";
}

function showToast(message, type = "success") {
    let container = document.getElementById("ug-toast-container");
    if (!container) {
        container = document.createElement("div");
        container.id = "ug-toast-container";
        container.className = "toast-container position-fixed bottom-0 end-0 p-3";
        container.style.zIndex = "1080";
        document.body.appendChild(container);
    }

    const bgMap = {
        success: "bg-success text-white",
        error: "bg-danger text-white",
        warning: "bg-warning text-dark",
    };

    const toastEl = document.createElement("div");
    toastEl.className = `toast align-items-center border-0 ${bgMap[type] || bgMap.success}`;
    toastEl.setAttribute("role", "alert");
    toastEl.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${escapeHtml(message)}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>`;
    container.appendChild(toastEl);
    const toast = new bootstrap.Toast(toastEl, { delay: 3800 });
    toast.show();
    toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
}

function statusBadge(status) {
    const s = String(status || "").toLowerCase();
    if (["completed", "verified", "paid", "available", "resolved", "finalized"].includes(s)) {
        return `<span class="badge badge-ug-success px-2 py-1 rounded-pill">${escapeHtml(status)}</span>`;
    }
    if (["pending", "in progress", "in_progress", "open", "busy", "in_review"].includes(s)) {
        return `<span class="badge badge-ug-warning px-2 py-1 rounded-pill">${escapeHtml(status)}</span>`;
    }
    if (["rejected", "cancelled", "failed", "offline", "dismissed"].includes(s)) {
        return `<span class="badge badge-ug-error px-2 py-1 rounded-pill">${escapeHtml(status)}</span>`;
    }
    return `<span class="badge badge-ug-sage px-2 py-1 rounded-pill">${escapeHtml(status)}</span>`;
}

function formatINR(amount) {
    const num = Number(amount || 0);
    return `₹${num.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

function escapeHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}
