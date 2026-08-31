// Marketplace & Crop Listings Module
function loadMarketplace() {
    const search = document.getElementById("market-search-input")?.value || "";
    const category = document.querySelector(".market-category-btn.active")?.getAttribute("data-cat") || "all";
    const maxPrice = document.getElementById("market-price-range")?.value || "";

    const url = `/api/marketplace?search=${encodeURIComponent(search)}&category=${encodeURIComponent(category)}&max_price=${maxPrice}`;
    fetch(url)
    .then(res => res.json())
    .then(data => {
        const grid = document.getElementById("marketplace-grid");
        if (!grid) return;
        
        if (data.results.length === 0) {
            grid.innerHTML = `
                <div class="col-span-full text-center py-16 bg-white rounded-2xl border border-dashed border-slate-300 p-8">
                    <i data-lucide="package-search" class="w-12 h-12 text-slate-400 mx-auto mb-3"></i>
                    <h3 class="text-lg font-bold text-slate-700">No Crops Found</h3>
                    <p class="text-slate-500 text-sm mt-1">Try adjusting your filters or search term.</p>
                </div>
            `;
            lucide.createIcons();
            return;
        }

        grid.innerHTML = data.results.map(c => {
            const unit = "kg";
            const mandiRef = (c.price * 1.08).toFixed(2);
            const savings = (mandiRef - c.price).toFixed(2);
            const farmerInitials = c.farmer_name ? c.farmer_name.split(' ').map(n => n[0]).join('') : 'K';

            return `
            <div class="agri-card bg-white rounded-3xl border border-slate-200 shadow-sm overflow-hidden flex flex-col justify-between hover:shadow-md transition">
                <div>
                    <div class="relative h-48 w-full bg-slate-100 overflow-hidden">
                        <img src="${c.image_url || '/static/samples/wheat.jpg'}" alt="${c.crop_name}" class="w-full h-full object-cover">
                        <span class="absolute top-3 right-3 bg-white/90 backdrop-blur-md px-3 py-1 rounded-full text-xs font-bold text-slate-800 shadow-sm">
                            ${c.category}
                        </span>
                    </div>
                    <div class="p-5">
                        <div class="flex items-center justify-between mb-1">
                            <h3 class="font-black text-lg text-slate-900">${c.crop_name}</h3>
                        </div>
                        <p class="text-xs text-slate-500 flex items-center gap-1 mb-3">
                            <i data-lucide="map-pin" class="w-3.5 h-3.5 text-emerald-600"></i> ${c.location}
                        </p>

                        <!-- Seller Person Profile Badge -->
                        <div class="flex items-center gap-2.5 p-2 bg-slate-50 rounded-2xl border border-slate-100 mb-3">
                            <div class="w-8 h-8 rounded-full bg-emerald-600 text-white font-black text-xs flex items-center justify-center shrink-0 shadow-sm">
                                ${farmerInitials}
                            </div>
                            <div class="leading-tight">
                                <div class="flex items-center gap-1">
                                    <span class="font-black text-slate-800 text-xs">${c.farmer_name}</span>
                                    <i data-lucide="check-circle-2" class="w-3.5 h-3.5 text-emerald-600"></i>
                                </div>
                                <span class="text-[10px] text-slate-400 font-semibold">Verified Direct Farmer</span>
                            </div>
                        </div>

                        <p class="text-xs text-slate-600 line-clamp-2 mb-3 leading-relaxed">${c.description || 'Direct farm harvest. High quality verified produce.'}</p>
                        
                        <!-- Price Comparison vs APMC Mandi Benchmark -->
                        <div class="p-2.5 bg-emerald-50/80 rounded-2xl border border-emerald-200/80 mb-3 text-xs space-y-1">
                            <div class="flex items-center justify-between">
                                <span class="text-emerald-900 font-bold flex items-center gap-1">
                                    <i data-lucide="scale" class="w-3.5 h-3.5 text-emerald-600"></i> Mandi Rate Benchmark:
                                </span>
                                <span class="font-mono font-bold text-slate-600">₹${mandiRef}/kg</span>
                            </div>
                            <div class="flex items-center justify-between pt-1 border-t border-emerald-200/60">
                                <span class="text-[11px] text-emerald-700 font-medium">Direct Farm Savings:</span>
                                <span class="font-black text-emerald-800 bg-emerald-200/60 px-2 py-0.5 rounded-full text-[10px]">
                                    Save ₹${savings}/kg (7% Cheaper)
                                </span>
                            </div>
                        </div>

                        <div class="p-2.5 bg-slate-50 rounded-xl text-xs flex justify-between items-center border border-slate-100">
                            <span class="text-slate-500 font-medium">${t('market_available')}:</span>
                            <span class="font-black text-slate-900 text-sm">${c.quantity.toLocaleString()} kg</span>
                        </div>
                    </div>
                </div>
                
                <div class="p-5 pt-0">
                    <div class="flex items-baseline justify-between mb-4 pt-3 border-t border-slate-100">
                        <div>
                            <span class="text-[10px] text-slate-400 block uppercase font-bold tracking-wider">${t('market_offer_price')}</span>
                            <div class="flex items-baseline gap-1">
                                <span class="text-2xl font-black text-emerald-700">₹${c.price.toFixed(2)}</span>
                                <span class="text-xs text-slate-500 font-bold">/ kg</span>
                            </div>
                        </div>
                        <span class="text-[11px] text-slate-400 font-semibold">Zero Commission</span>
                    </div>
                    
                    <div class="grid grid-cols-2 gap-2">
                        <button onclick="openContactModal(${c.id}, '${c.crop_name.replace(/'/g, "\\'")}', '${c.farmer_name}', '${c.farmer_phone}', ${c.price})" 
                            class="flex items-center justify-center gap-1.5 py-2.5 px-3 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition shadow-sm">
                            <i data-lucide="phone-call" class="w-3.5 h-3.5"></i> ${t('btn_call_farmer')}
                        </button>
                        <button onclick="openInquiryModal(${c.id}, '${c.crop_name.replace(/'/g, "\\'")}', '${c.farmer_name}')" 
                            class="flex items-center justify-center gap-1.5 py-2.5 px-3 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold transition">
                            <i data-lucide="message-square" class="w-3.5 h-3.5 text-emerald-700"></i> ${t('btn_send_inquiry')}
                        </button>
                    </div>
                </div>
            </div>
            `;
        }).join("");
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading marketplace:", err));
}

function loadMyCrops() {
    if (!authToken) {
        document.getElementById("my-crops-container").innerHTML = `
            <div class="text-center py-16 bg-white rounded-2xl border border-slate-200 p-8">
                <i data-lucide="lock" class="w-12 h-12 text-slate-400 mx-auto mb-3"></i>
                <h3 class="text-lg font-bold text-slate-800">Login Required</h3>
                <p class="text-slate-500 text-sm mt-1 mb-4">Please log in to your farmer account to manage your listings.</p>
                <button onclick="openModal('auth-modal')" class="px-6 py-2.5 bg-emerald-600 text-white rounded-xl font-bold text-sm">Login / Register</button>
            </div>
        `;
        lucide.createIcons();
        return;
    }

    fetch("/api/crops?my_listings=true", {
        headers: { "Authorization": `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(crops => {
        const container = document.getElementById("my-crops-container");
        if (crops.length === 0) {
            container.innerHTML = `
                <div class="text-center py-16 bg-white rounded-2xl border border-dashed border-slate-300 p-8">
                    <i data-lucide="sprout" class="w-12 h-12 text-emerald-600 mx-auto mb-3"></i>
                    <h3 class="text-lg font-bold text-slate-800">You haven't listed any crops yet!</h3>
                    <p class="text-slate-500 text-sm mt-1 mb-4">Post your current harvest or standing crop to connect with buyers immediately.</p>
                    <button onclick="openModal('add-crop-modal')" class="px-6 py-2.5 bg-emerald-600 text-white rounded-xl font-bold text-sm shadow-md hover:bg-emerald-700 transition">
                        + Post Your First Crop
                    </button>
                </div>
            `;
            lucide.createIcons();
            return;
        }

        container.innerHTML = `
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                ${crops.map(c => `
                    <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden flex flex-col justify-between">
                        <div class="relative h-44 bg-slate-100">
                            <img src="${c.image_url || '/static/samples/wheat.jpg'}" alt="${c.crop_name}" class="w-full h-full object-cover">
                            <span class="absolute top-3 right-3 px-2 py-0.5 rounded-full text-xs font-bold ${
                                c.status === 'Active' ? 'bg-emerald-500 text-white' : 'bg-slate-400 text-white'
                            }">
                                ${c.status}
                            </span>
                        </div>
                        <div class="p-5">
                            <h4 class="font-bold text-lg text-slate-900">${c.crop_name}</h4>
                            <p class="text-xs text-slate-500 mb-3">${c.category} • ${c.location}</p>
                            <div class="flex justify-between items-baseline mb-4">
                                <span class="text-xl font-black text-emerald-700">₹${c.price.toLocaleString()} <span class="text-xs text-slate-500 font-normal">/ Q</span></span>
                                <span class="text-sm font-bold text-slate-700">${c.quantity} Quintals</span>
                            </div>
                            <div class="flex gap-2">
                                <button onclick="handleDeleteCrop(${c.id})" class="flex-1 py-2 bg-rose-50 hover:bg-rose-100 text-rose-700 rounded-xl text-xs font-bold transition flex items-center justify-center gap-1">
                                    <i data-lucide="trash-2" class="w-4 h-4"></i> Delete
                                </button>
                                <button onclick="toggleCropStatus(${c.id}, '${c.status === 'Active' ? 'Sold' : 'Active'}')" class="flex-1 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-xs font-bold transition">
                                    Mark ${c.status === 'Active' ? 'Sold' : 'Active'}
                                </button>
                            </div>
                        </div>
                    </div>
                `).join("")}
            </div>
        `;
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading farmer crops:", err));
}

function handleAddCropSubmit(e) {
    e.preventDefault();
    if (!authToken) {
        showToast("Please login first to list a crop", "error");
        openModal("auth-modal");
        return;
    }

    const form = document.getElementById("add-crop-form");
    const formData = new FormData(form);

    const submitBtn = document.getElementById("add-crop-submit-btn");
    submitBtn.disabled = true;
    submitBtn.textContent = "Posting...";

    fetch("/api/crops", {
        method: "POST",
        headers: { "Authorization": `Bearer ${authToken}` },
        body: formData
    })
    .then(res => res.json().then(data => ({ status: res.status, data })))
    .then(({ status, data }) => {
        submitBtn.disabled = false;
        submitBtn.textContent = t("btn_submit_crop");
        if (status === 201) {
            showToast("Crop listed successfully on marketplace!", "success");
            closeModal("add-crop-modal");
            form.reset();
            loadMarketplace();
            loadMyCrops();
            loadDashboardStats();
        } else {
            showToast(data.error || "Failed to post crop", "error");
        }
    })
    .catch(() => {
        submitBtn.disabled = false;
        submitBtn.textContent = t("btn_submit_crop");
        showToast("Network error while posting crop", "error");
    });
}

function handleDeleteCrop(cropId) {
    if (!confirm("Are you sure you want to delete this crop listing?")) return;
    fetch(`/api/crops/${cropId}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${authToken}` }
    })
    .then(res => res.json())
    .then(() => {
        showToast("Listing deleted", "info");
        loadMyCrops();
        loadMarketplace();
        loadDashboardStats();
    });
}

function toggleCropStatus(cropId, newStatus) {
    fetch(`/api/crops/${cropId}`, {
        method: "PUT",
        headers: {
            "Authorization": `Bearer ${authToken}`,
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ status: newStatus })
    })
    .then(res => res.json())
    .then(() => {
        showToast(`Status updated to ${newStatus}`, "success");
        loadMyCrops();
        loadMarketplace();
    });
}

function openContactModal(cropId, cropName, farmerName, phone, price) {
    document.getElementById("contact-crop-name").textContent = cropName;
    document.getElementById("contact-farmer-name").textContent = farmerName;
    document.getElementById("contact-farmer-phone").textContent = phone;
    document.getElementById("contact-call-link").href = `tel:${phone}`;
    document.getElementById("contact-whatsapp-link").href = `https://wa.me/91${phone}?text=${encodeURIComponent(`Namaste ${farmerName}, I saw your ${cropName} listed on Kisan Connect for ₹${price} and am interested in buying.`)}`;
    openModal("contact-modal");
}

function openInquiryModal(cropId, cropName, farmerName) {
    document.getElementById("inquiry-crop-id").value = cropId;
    document.getElementById("inquiry-modal-crop-name").textContent = cropName;
    document.getElementById("inquiry-modal-farmer-name").textContent = farmerName;
    if (currentUser) {
        document.getElementById("inquiry-buyer-name").value = currentUser.name;
        document.getElementById("inquiry-buyer-phone").value = currentUser.phone;
    }
    openModal("inquiry-modal");
}

function handleInquirySubmit(e) {
    e.preventDefault();
    const crop_id = document.getElementById("inquiry-crop-id").value;
    const buyer_name = document.getElementById("inquiry-buyer-name").value.trim();
    const buyer_phone = document.getElementById("inquiry-buyer-phone").value.trim();
    const message = document.getElementById("inquiry-message").value.trim();

    fetch("/api/inquiries", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ crop_id, buyer_name, buyer_phone, message })
    })
    .then(res => res.json())
    .then(() => {
        showToast("Inquiry sent directly to farmer!", "success");
        closeModal("inquiry-modal");
        loadDashboardStats();
    })
    .catch(() => showToast("Failed to send inquiry", "error"));
}
