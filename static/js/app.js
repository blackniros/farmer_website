// Main App Entrypoint & Router
let currentLang = localStorage.getItem("agri_lang") || "en";
let currentView = "home";

document.addEventListener("DOMContentLoaded", () => {
    try { if (window.lucide) lucide.createIcons(); } catch (e) { console.warn("Lucide init:", e); }
    try { initLanguage(); } catch (e) { console.warn("initLanguage:", e); }
    try { initAuthUI(); } catch (e) { console.warn("initAuthUI:", e); }
    try { loadDashboardStats(); } catch (e) { console.warn("loadDashboardStats:", e); }
    try { loadWeather("Trichy, Tamil Nadu"); } catch (e) { console.warn("loadWeather:", e); }
    try { loadMandiPrices(); } catch (e) { console.warn("loadMandiPrices:", e); }
    try { loadMarketplace(); } catch (e) { console.warn("loadMarketplace:", e); }
    try { loadSchemes(); } catch (e) { console.warn("loadSchemes:", e); }
    try { loadMarketIntel(); } catch (e) { console.warn("loadMarketIntel:", e); }
    try { loadBuyerDemands(); } catch (e) { console.warn("loadBuyerDemands:", e); }
    try { loadFpoPools(); } catch (e) { console.warn("loadFpoPools:", e); }
    try { loadExportDemands(); } catch (e) { console.warn("loadExportDemands:", e); }
    try { loadFpoExportLots(); } catch (e) { console.warn("loadFpoExportLots:", e); }
    try { loadStorageFacilities(); } catch (e) { console.warn("loadStorageFacilities:", e); }
    try { setupEventListeners(); } catch (e) { console.warn("setupEventListeners:", e); }
    
    window.addEventListener("hashchange", handleHashChange);
    if (window.location.hash) {
        handleHashChange();
    } else {
        navigateTo("home");
    }
});

function handleHashChange() {
    const hash = window.location.hash.replace("#", "");
    if (hash) navigateTo(hash);
}

function initLanguage() {
    const langSelect = document.getElementById("language-selector");
    if (langSelect) {
        langSelect.value = currentLang;
        langSelect.addEventListener("change", (e) => setLanguage(e.target.value));
    }
    applyTranslations();
}

function setLanguage(lang) {
    const trans = window.TRANSLATIONS || (typeof TRANSLATIONS !== "undefined" ? TRANSLATIONS : null);
    if (trans && trans[lang]) {
        currentLang = lang;
        localStorage.setItem("agri_lang", lang);
        applyTranslations();

        // Refresh views to immediately apply regional translations
        try { if (typeof loadWeather === "function") loadWeather(); } catch(e) { console.warn("loadWeather:", e); }
        try { if (typeof loadMarketplace === "function") loadMarketplace(); } catch(e) { console.warn("loadMarketplace:", e); }
        try { if (typeof loadMandiPrices === "function") loadMandiPrices(); } catch(e) { console.warn("loadMandiPrices:", e); }
        try { if (typeof loadMarketIntel === "function") loadMarketIntel(); } catch(e) { console.warn("loadMarketIntel:", e); }
        try { if (typeof loadBuyerDemands === "function") loadBuyerDemands(); } catch(e) { console.warn("loadBuyerDemands:", e); }
        try { if (typeof loadExportDemands === "function") loadExportDemands(); } catch(e) { console.warn("loadExportDemands:", e); }
        try { if (typeof loadFpoExportLots === "function") loadFpoExportLots(); } catch(e) { console.warn("loadFpoExportLots:", e); }
        try { if (typeof loadFpoPools === "function") loadFpoPools(); } catch(e) { console.warn("loadFpoPools:", e); }
        try { if (typeof loadSchemes === "function") loadSchemes(); } catch(e) { console.warn("loadSchemes:", e); }

        showToast("Language changed to " + getLangName(lang), "info");
    }
}

function getLangName(code) {
    const names = { en: "English", hi: "हिंदी (Hindi)", pa: "ਪੰਜਾਬੀ (Punjabi)", mr: "मराठी (Marathi)", ta: "தமிழ் (Tamil)", kn: "ಕನ್ನಡ (Kannada)" };
    return names[code] || code;
}

function t(key) {
    const trans = window.TRANSLATIONS || (typeof TRANSLATIONS !== "undefined" ? TRANSLATIONS : null);
    if (!trans) return key;
    if (trans[currentLang] && trans[currentLang][key]) return trans[currentLang][key];
    return (trans["en"] && trans["en"][key]) || key;
}

function applyTranslations() {
    const trans = window.TRANSLATIONS || (typeof TRANSLATIONS !== "undefined" ? TRANSLATIONS : null);
    if (!trans) return;

    document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.getAttribute("data-i18n");
        if (key) {
            const val = t(key);
            if (val && val !== key) el.textContent = val;
        }
    });
    
    document.querySelectorAll("[data-i18n-ph]").forEach(el => {
        const key = el.getAttribute("data-i18n-ph");
        if (key) {
            const val = t(key);
            if (val && val !== key) el.setAttribute("placeholder", val);
        }
    });
}

function navigateTo(viewName) {
    currentView = viewName;
    window.location.hash = viewName;
    
    document.querySelectorAll(".page-view").forEach(view => view.classList.add("hidden"));
    
    const target = document.getElementById(`view-${viewName}`);
    if (target) {
        target.classList.remove("hidden");
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
    
    document.querySelectorAll(".nav-link").forEach(link => {
        if (link.getAttribute("data-target") === viewName) {
            link.classList.add("text-emerald-700", "font-bold", "border-b-2", "border-emerald-600");
            link.classList.remove("text-slate-600");
        } else {
            link.classList.remove("text-emerald-700", "font-bold", "border-b-2", "border-emerald-600");
            link.classList.add("text-slate-600");
        }
    });

    if (viewName === "my-crops") {
        loadMyCrops();
    } else if (viewName === "dashboard") {
        loadFarmerInquiries();
    } else if (viewName === "market-intel") {
        loadMarketIntel();
        loadBuyerDemands();
    } else if (viewName === "fpo-storage") {
        loadExportDemands();
        loadFpoExportLots();
        loadFpoPools();
        loadStorageFacilities();
        calculateDistressSale();
    }
}

function loadDashboardStats() {
    fetch("/api/stats")
    .then(res => res.json())
    .then(data => {
        const cropsEl = document.getElementById("stat-val-crops");
        const farmersEl = document.getElementById("stat-val-farmers");
        const mandisEl = document.getElementById("stat-val-mandis");
        const inquiriesEl = document.getElementById("stat-val-inquiries");

        if (cropsEl) cropsEl.textContent = data.active_crops;
        if (farmersEl) farmersEl.textContent = data.registered_farmers;
        if (mandisEl) mandisEl.textContent = data.mandis_covered;
        if (inquiriesEl) inquiriesEl.textContent = data.total_inquiries;
    })
    .catch(err => console.error("Error loading stats:", err));
}

function loadFarmerInquiries() {
    if (!authToken) return;
    fetch("/api/inquiries", {
        headers: { "Authorization": `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(inquiries => {
        const list = document.getElementById("dashboard-inquiries-list");
        if (!list) return;

        if (inquiries.length === 0) {
            list.innerHTML = `<p class="text-xs text-slate-400 py-4 text-center">No buyer inquiries yet. When buyers message your listings, they appear here.</p>`;
            return;
        }

        list.innerHTML = inquiries.map(i => `
            <div class="p-3 bg-slate-50 border border-slate-100 rounded-xl text-xs flex justify-between items-start">
                <div>
                    <span class="font-bold text-slate-800">${i.buyer_name}</span>
                    <span class="text-slate-500">for <strong class="text-emerald-700">${i.crop_name}</strong></span>
                    <p class="text-slate-600 mt-1 italic">"${i.message}"</p>
                    <span class="text-[10px] text-slate-400 block mt-1">${i.date_sent}</span>
                </div>
                <a href="tel:${i.buyer_phone}" class="px-2.5 py-1 bg-emerald-600 text-white rounded-lg font-bold flex items-center gap-1">
                    <i data-lucide="phone" class="w-3 h-3"></i> Call
                </a>
            </div>
        `).join("");
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading inquiries:", err));
}

function openModal(id) {
    document.getElementById(id)?.classList.remove("hidden");
}

function closeModal(id) {
    document.getElementById(id)?.classList.add("hidden");
}

function showToast(message, type = "info") {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const toast = document.createElement("div");
    const bgColors = {
        success: "bg-emerald-600 text-white",
        error: "bg-rose-600 text-white",
        info: "bg-slate-800 text-white"
    };

    toast.className = `px-4 py-3 rounded-xl shadow-lg text-sm font-medium flex items-center gap-2 transition-all transform duration-300 translate-y-4 opacity-0 ${bgColors[type] || bgColors.info}`;
    toast.innerHTML = `<span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => toast.classList.remove("translate-y-4", "opacity-0"), 10);
    setTimeout(() => {
        toast.classList.add("opacity-0", "translate-y-2");
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

function setupEventListeners() {
    document.getElementById("weather-location-select")?.addEventListener("change", (e) => {
        loadWeather(e.target.value);
    });

    document.querySelectorAll(".market-category-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".market-category-btn").forEach(b => {
                b.classList.remove("active", "bg-emerald-600", "text-white");
                b.classList.add("bg-slate-100", "text-slate-700");
            });
            btn.classList.add("active", "bg-emerald-600", "text-white");
            btn.classList.remove("bg-slate-100", "text-slate-700");
            loadMarketplace();
        });
    });

    const marketSearch = document.getElementById("market-search-input");
    if (marketSearch) {
        let debounceTimer;
        marketSearch.addEventListener("input", () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(loadMarketplace, 300);
        });
    }

    const priceRange = document.getElementById("market-price-range");
    const priceDisplay = document.getElementById("market-price-display");
    if (priceRange && priceDisplay) {
        priceRange.addEventListener("input", (e) => {
            priceDisplay.textContent = `₹${parseInt(e.target.value).toLocaleString()}`;
            loadMarketplace();
        });
    }

    const mandiSearch = document.getElementById("mandi-search-input");
    if (mandiSearch) {
        let debounceTimer;
        mandiSearch.addEventListener("input", () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(loadMandiPrices, 300);
        });
    }

    document.getElementById("mandi-filter-crop")?.addEventListener("change", loadMandiPrices);
    document.getElementById("mandi-filter-state")?.addEventListener("change", loadMandiPrices);

    document.querySelectorAll(".scheme-category-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".scheme-category-btn").forEach(b => {
                b.classList.remove("bg-emerald-600", "text-white");
                b.classList.add("bg-slate-100", "text-slate-700");
            });
            btn.classList.add("bg-emerald-600", "text-white");
            btn.classList.remove("bg-slate-100", "text-slate-700");
            loadSchemes(btn.getAttribute("data-category"));
        });
    });

    document.getElementById("chatbot-input")?.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendChatMessage();
    });

    document.getElementById("login-form")?.addEventListener("submit", handleLoginSubmit);
    document.getElementById("register-form")?.addEventListener("submit", handleRegisterSubmit);
    document.getElementById("add-crop-form")?.addEventListener("submit", handleAddCropSubmit);
    document.getElementById("inquiry-form")?.addEventListener("submit", handleInquirySubmit);
    document.getElementById("supply-contract-form")?.addEventListener("submit", handleContractCommitSubmit);
    document.getElementById("join-pool-form")?.addEventListener("submit", handleJoinPoolSubmit);
    document.getElementById("join-fpo-export-form")?.addEventListener("submit", handleJoinExportSubmit);

    // Market Intel interactive listeners
    document.getElementById("intel-crop-select")?.addEventListener("change", loadMarketIntel);
    document.getElementById("intel-distance-slider")?.addEventListener("input", loadMarketIntel);
    document.getElementById("intel-qty-input")?.addEventListener("input", loadMarketIntel);
    document.getElementById("buyer-demand-crop-filter")?.addEventListener("change", () => loadBuyerDemands());
    document.getElementById("buyer-demand-type-filter")?.addEventListener("change", () => loadBuyerDemands());

    // Distress sale calculator inputs
    document.getElementById("distress-calc-qty")?.addEventListener("input", calculateDistressSale);
    document.getElementById("distress-calc-pnow")?.addEventListener("input", calculateDistressSale);
    document.getElementById("distress-calc-pfuture")?.addEventListener("input", calculateDistressSale);

    document.querySelectorAll(".modal-backdrop").forEach(backdrop => {
        backdrop.addEventListener("click", (e) => {
            if (e.target === backdrop) backdrop.classList.add("hidden");
        });
    });
}
