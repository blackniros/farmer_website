// Auth & User Management Module
let authToken = localStorage.getItem("agri_token") || null;
let currentUser = JSON.parse(localStorage.getItem("agri_user") || "null");

function initAuthUI() {
    const userBadge = document.getElementById("user-badge");
    const loginBtn = document.getElementById("nav-login-btn");
    const logoutBtn = document.getElementById("nav-logout-btn");
    const userNameSpan = document.getElementById("user-display-name");

    if (currentUser && authToken) {
        if (userBadge) userBadge.classList.remove("hidden");
        if (loginBtn) loginBtn.classList.add("hidden");
        if (logoutBtn) logoutBtn.classList.remove("hidden");
        if (userNameSpan) userNameSpan.textContent = currentUser.name.split(" ")[0];
    } else {
        if (userBadge) userBadge.classList.add("hidden");
        if (loginBtn) loginBtn.classList.remove("hidden");
        if (logoutBtn) logoutBtn.classList.add("hidden");
    }
}

function handleLoginSubmit(e) {
    e.preventDefault();
    const phone = document.getElementById("login-phone").value.trim();
    const password = document.getElementById("login-password").value;

    fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, password })
    })
    .then(res => res.json().then(data => ({ status: res.status, data })))
    .then(({ status, data }) => {
        if (status === 200) {
            authToken = data.token;
            currentUser = data.user;
            localStorage.setItem("agri_token", authToken);
            localStorage.setItem("agri_user", JSON.stringify(currentUser));
            closeModal("auth-modal");
            initAuthUI();
            showToast(`Welcome back, ${currentUser.name}!`, "success");
            navigateTo("dashboard");
        } else {
            showToast(data.error || "Login failed", "error");
        }
    })
    .catch(() => showToast("Network error during login", "error"));
}

function handleRegisterSubmit(e) {
    e.preventDefault();
    const name = document.getElementById("reg-name").value.trim();
    const phone = document.getElementById("reg-phone").value.trim();
    const password = document.getElementById("reg-password").value;
    const role = document.getElementById("reg-role").value;
    const location = document.getElementById("reg-location").value.trim();

    fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, phone, password, role, location, language_pref: currentLang })
    })
    .then(res => res.json().then(data => ({ status: res.status, data })))
    .then(({ status, data }) => {
        if (status === 201) {
            authToken = data.token;
            currentUser = data.user;
            localStorage.setItem("agri_token", authToken);
            localStorage.setItem("agri_user", JSON.stringify(currentUser));
            closeModal("auth-modal");
            initAuthUI();
            showToast(`Account created! Welcome, ${currentUser.name}!`, "success");
            navigateTo("dashboard");
        } else {
            showToast(data.error || "Registration failed", "error");
        }
    })
    .catch(() => showToast("Network error during registration", "error"));
}

function logout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem("agri_token");
    localStorage.removeItem("agri_user");
    initAuthUI();
    showToast("Logged out successfully", "info");
    navigateTo("home");
}

function demoLogin(type) {
    if (type === "farmer") {
        document.getElementById("login-phone").value = "9876543210";
        document.getElementById("login-password").value = "kisan123";
    } else {
        document.getElementById("login-phone").value = "9123456789";
        document.getElementById("login-password").value = "buyer123";
    }
    const fakeEvt = { preventDefault: () => {} };
    handleLoginSubmit(fakeEvt);
}
