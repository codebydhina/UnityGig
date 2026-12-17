// UnityGig Central Frontend API Configuration

const API_BASE_URL =
    window.UNITYGIG_API_URL ||
    "https://unity-gig-backend.vercel.app/api";

const authStorage = {
    getToken() {
        return localStorage.getItem("unitygig_token");
    },

    getUser() {
        try {
            const raw = localStorage.getItem("unitygig_user");
            return raw ? JSON.parse(raw) : null;
        } catch {
            return null;
        }
    },

    setSession(token, user) {
        localStorage.setItem("unitygig_token", token);
        localStorage.setItem("unitygig_user", JSON.stringify(user));
    },

    clearSession() {
        localStorage.removeItem("unitygig_token");
        localStorage.removeItem("unitygig_user");
    },

    requireAuth(allowedRoles = null) {
        const token = this.getToken();
        const user = this.getUser();

        if (!token || !user) {
            window.location.href = "login.html";
            return null;
        }

        if (allowedRoles && !allowedRoles.includes(user.role)) {
            const roleHome = {
                customer: "customer-dashboard.html",
                worker: "worker-dashboard.html",
                admin: "admin-dashboard.html",
            };

            window.location.href = roleHome[user.role] || "index.html";
            return null;
        }

        return user;
    },
};

async function apiRequest(endpoint, options = {}) {
    const token = authStorage.getToken();

    const headers = {
        ...(options.headers || {}),
    };

    // Add JSON content type for JSON requests.
    if (!(options.body instanceof FormData)) {
        headers["Content-Type"] = "application/json";
    }

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    let response;

    try {
        response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers,
        });
    } catch (networkErr) {
        throw new Error(
            "Unable to connect to UnityGig server. Please check your internet connection or try again later."
        );
    }

    let data = {};

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (response.status === 401 && !options.skipAuthRedirect) {
        authStorage.clearSession();

        if (
            !window.location.pathname.endsWith("login.html") &&
            !window.location.pathname.endsWith("index.html")
        ) {
            window.location.href = "login.html?expired=1";
        }

        throw new Error(data.error || "Session expired. Please log in again.");
    }

    if (!response.ok) {
        throw new Error(
            data.error || `Request failed (${response.status})`
        );
    }

    return data;
}
