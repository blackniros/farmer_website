// Market Intelligence, Buyer Demand, FPO Pooling & Storage Module
let currentIntelCrop = "Wheat";

function loadMarketIntel() {
    const crop = document.getElementById("intel-crop-select")?.value || currentIntelCrop;
    const distance = document.getElementById("intel-distance-slider")?.value || 25;
    const qty = document.getElementById("intel-qty-input")?.value || 50;

    currentIntelCrop = crop;
    const distDisplay = document.getElementById("intel-dist-display");
    if (distDisplay) distDisplay.textContent = `${distance} km`;

    fetch(`/api/market-intelligence?crop=${encodeURIComponent(crop)}&distance_km=${distance}&quantity=${qty}`)
    .then(res => res.json())
    .then(data => {
        renderChannelComparison(data);
        renderQualitySpecs(data.quality_specs);
    })
    .catch(err => console.error("Error loading market intelligence:", err));
}

function renderChannelComparison(data) {
    const container = document.getElementById("channels-comparison-grid");
    if (!container) return;

    if (!data.channels || data.channels.length === 0) {
        container.innerHTML = `<div class="col-span-full py-8 text-center text-slate-400">No channel price comparison available for this crop.</div>`;
        return;
    }

    const maxNetPrice = Math.max(...data.channels.map(c => c.net_price));

    container.innerHTML = data.channels.map((ch, idx) => {
        const isBest = ch.net_price === maxNetPrice;
        return `
            <div class="agri-card rounded-2xl p-5 border ${isBest ? 'bg-gradient-to-b from-emerald-50/70 to-white border-emerald-500 shadow-md ring-2 ring-emerald-500/20' : 'bg-white border-slate-200 shadow-sm'} flex flex-col justify-between relative overflow-hidden">
                ${isBest ? `
                    <div class="absolute top-0 right-0 bg-emerald-600 text-white text-[10px] font-black uppercase tracking-wider px-3 py-1 rounded-bl-xl shadow-sm flex items-center gap-1">
                        <i data-lucide="award" class="w-3 h-3"></i> ${t('intel_best_realization')}
                    </div>
                ` : ''}

                <div>
                    <span class="text-xs font-bold px-2 py-0.5 rounded-full ${
                        ch.channel_type.includes('Processor') ? 'bg-purple-100 text-purple-800' :
                        ch.channel_type.includes('Terminal') ? 'bg-blue-100 text-blue-800' :
                        ch.channel_type.includes('Digital') ? 'bg-amber-100 text-amber-800' :
                        'bg-slate-100 text-slate-700'
                    }">
                        ${ch.channel_type}
                    </span>

                    <h4 class="font-bold text-base text-slate-900 mt-2">${ch.market_name}</h4>
                    <p class="text-xs text-slate-500 flex items-center gap-1 mt-0.5">
                        <i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-400"></i> ${ch.location}
                    </p>

                    <!-- Breakdown Table -->
                    <div class="mt-4 pt-3 border-t border-slate-100 space-y-1.5 text-xs">
                        <div class="flex justify-between text-slate-600">
                            <span>${t('intel_gross_rate')}:</span>
                            <span class="font-bold text-slate-900">₹${ch.gross_price} / Q</span>
                        </div>
                        <div class="flex justify-between text-rose-600">
                            <span>- ${t('intel_freight')} (${data.input_distance_km} km):</span>
                            <span>- ₹${ch.calculated_freight}</span>
                        </div>
                        <div class="flex justify-between text-rose-600">
                            <span>- ${t('intel_unloading')}:</span>
                            <span>- ₹${ch.unloading_per_q}</span>
                        </div>
                        ${ch.calculated_cess > 0 ? `
                        <div class="flex justify-between text-rose-600">
                            <span>- ${t('intel_cess')} (2%):</span>
                            <span>- ₹${ch.calculated_cess}</span>
                        </div>
                        ` : `
                        <div class="flex justify-between text-emerald-600 font-medium">
                            <span>${t('intel_cess')}:</span>
                            <span>₹0 (Zero Cess)</span>
                        </div>
                        `}
                    </div>
                </div>

                <div class="mt-4 pt-3 border-t border-slate-200">
                    <div class="flex items-baseline justify-between">
                        <div>
                            <span class="text-[10px] text-slate-400 font-bold block uppercase tracking-wider">${t('intel_net_cash')}</span>
                            <span class="text-2xl font-black ${isBest ? 'text-emerald-700' : 'text-slate-800'}">₹${ch.net_price}</span>
                            <span class="text-xs text-slate-500 font-bold">/ ${t('mandi_per_quintal')}</span>
                        </div>
                        <div class="text-right">
                            <span class="text-[10px] text-slate-400 block font-medium uppercase tracking-wider">${t('intel_total_lot')}</span>
                            <span class="text-sm font-black text-slate-900">₹${ch.total_net_realization.toLocaleString()}</span>
                        </div>
                    </div>

                    <div class="mt-3 flex items-center justify-between text-[11px] bg-slate-50 p-2 rounded-xl border border-slate-100">
                        <span class="text-slate-600 flex items-center gap-1">
                            <i data-lucide="shield-check" class="w-3.5 h-3.5 text-emerald-600"></i> ${ch.payment_terms}
                        </span>
                        <span class="font-bold text-amber-600">★ ${ch.reliability_rating}</span>
                    </div>
                </div>
            </div>
        `;
    }).join("");
    lucide.createIcons();
}

function renderQualitySpecs(specs) {
    const container = document.getElementById("quality-specs-container");
    if (!container || !specs) return;

    container.innerHTML = `
        <div class="bg-amber-50/70 border border-amber-200 rounded-2xl p-5">
            <div class="flex items-center gap-2 mb-2">
                <i data-lucide="check-square" class="w-5 h-5 text-amber-700"></i>
                <h4 class="font-bold text-amber-900 text-sm">Quality Specification Standards: ${specs.standard}</h4>
            </div>
            <p class="text-xs text-amber-800 mb-3">${specs.tips}</p>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs font-bold text-slate-700">
                ${specs.moisture_max ? `<div class="bg-white p-2.5 rounded-xl border border-amber-200 text-center"><span class="text-[10px] text-slate-400 block font-normal">Max Moisture</span>${specs.moisture_max}</div>` : ''}
                ${specs.foreign_matter_max ? `<div class="bg-white p-2.5 rounded-xl border border-amber-200 text-center"><span class="text-[10px] text-slate-400 block font-normal">Foreign Matter</span>${specs.foreign_matter_max}</div>` : ''}
                ${specs.damaged_grains_max ? `<div class="bg-white p-2.5 rounded-xl border border-amber-200 text-center"><span class="text-[10px] text-slate-400 block font-normal">Max Damaged</span>${specs.damaged_grains_max}</div>` : ''}
                ${specs.minimum_length ? `<div class="bg-white p-2.5 rounded-xl border border-amber-200 text-center"><span class="text-[10px] text-slate-400 block font-normal">Grain Length</span>${specs.minimum_length}</div>` : ''}
                ${specs.oil_content_min ? `<div class="bg-white p-2.5 rounded-xl border border-amber-200 text-center"><span class="text-[10px] text-slate-400 block font-normal">Min Oil %</span>${specs.oil_content_min}</div>` : ''}
            </div>
        </div>
    `;
    lucide.createIcons();
}

// ----------------- INSTITUTIONAL BUYER DEMAND BOARD -----------------
function loadBuyerDemands(crop, buyerType) {
    const cropParam = crop || document.getElementById("buyer-demand-crop-filter")?.value || "all";
    const typeParam = buyerType || document.getElementById("buyer-demand-type-filter")?.value || "all";

    fetch(`/api/buyer-demands?crop=${encodeURIComponent(cropParam)}&buyer_type=${encodeURIComponent(typeParam)}`)
    .then(res => res.json())
    .then(demands => {
        const container = document.getElementById("buyer-demands-grid");
        if (!container) return;

        if (demands.length === 0) {
            container.innerHTML = `<div class="col-span-full py-12 text-center text-slate-400">No active procurement contracts matching this filter.</div>`;
            return;
        }

        container.innerHTML = demands.map(d => `
            <div class="agri-card bg-white rounded-2xl border border-slate-200 p-6 shadow-sm flex flex-col justify-between">
                <div>
                    <div class="flex items-center justify-between mb-2">
                        <span class="px-2.5 py-0.5 text-[11px] font-bold rounded-full bg-emerald-100 text-emerald-800 flex items-center gap-1">
                            <i data-lucide="shield-check" class="w-3.5 h-3.5"></i> ${d.verified_badge}
                        </span>
                        <span class="text-xs font-bold text-amber-600">★ ${d.trust_score} (${d.deals_completed} deals)</span>
                    </div>

                    <h3 class="font-black text-lg text-slate-900">${d.buyer_name}</h3>
                    <span class="text-xs text-slate-500 font-medium block">${d.buyer_type}</span>

                    <div class="mt-4 p-3 bg-slate-50 rounded-xl border border-slate-100 text-xs space-y-1.5">
                        <div class="flex justify-between">
                            <span class="text-slate-500">${t('intel_procuring')}:</span>
                            <span class="font-bold text-slate-800">${d.crop_name} (${d.variety})</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-500">${t('intel_volume_req')}:</span>
                            <span class="font-bold text-slate-800">${d.quantity_required} ${d.unit}</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-500">${t('intel_max_moisture')}:</span>
                            <span class="font-bold text-emerald-700">&le; ${d.moisture_max_pct}%</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-500">${t('intel_payment_terms')}:</span>
                            <span class="font-bold text-emerald-700">${d.payment_terms}</span>
                        </div>
                    </div>
                </div>

                <div class="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between">
                    <div>
                        <span class="text-[10px] text-slate-400 block uppercase font-bold tracking-wider">${t('intel_contract_rate')}</span>
                        <span class="text-2xl font-black text-emerald-700">₹${d.offered_price.toLocaleString()}</span>
                        <span class="text-xs text-slate-500 font-bold">/ ${d.unit}</span>
                    </div>
                    <button onclick="openSupplyContractModal(${d.id}, '${d.buyer_name.replace(/'/g, "\\'")}', '${d.crop_name}', ${d.offered_price})" 
                        class="py-2.5 px-4 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold shadow-sm transition flex items-center gap-1.5">
                        <i data-lucide="handshake" class="w-4 h-4"></i> ${t('intel_commit_lot')}
                    </button>
                </div>
            </div>
        `).join("");
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading buyer demands:", err));
}

// ----------------- FPO SMALLHOLDER AGGREGATION POOLS -----------------
function loadFpoPools() {
    fetch("/api/fpo-pools")
    .then(res => res.json())
    .then(pools => {
        const container = document.getElementById("fpo-pools-grid");
        if (!container) return;

        if (pools.length === 0) {
            container.innerHTML = `<div class="col-span-full py-12 text-center text-slate-400">No active FPO aggregation pools at this moment.</div>`;
            return;
        }

        container.innerHTML = pools.map(p => `
            <div class="agri-card bg-white rounded-3xl border border-slate-200 p-6 shadow-sm flex flex-col justify-between">
                <div>
                    <div class="flex items-center justify-between mb-2">
                        <span class="px-2.5 py-1 text-xs font-bold rounded-lg bg-purple-100 text-purple-800">
                            FPO Collective Lot
                        </span>
                        <span class="text-xs font-bold text-slate-500 flex items-center gap-1">
                            <i data-lucide="users" class="w-3.5 h-3.5 text-emerald-600"></i> ${p.farmer_count} Farmers Joined
                        </span>
                    </div>

                    <h3 class="font-black text-lg text-slate-900 mt-2">${p.fpo_name}</h3>
                    <p class="text-xs text-slate-500 flex items-center gap-1 mt-0.5">
                        <i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-400"></i> ${p.location}
                    </p>

                    <div class="my-4 p-3 bg-purple-50/60 rounded-2xl border border-purple-100">
                        <div class="flex justify-between text-xs font-bold mb-1">
                            <span class="text-purple-900">${p.crop_name} (${p.variety})</span>
                            <span class="text-purple-700">Target: ₹${p.target_price}/Q</span>
                        </div>
                        <p class="text-[11px] text-purple-700">Direct Contract: <strong>${p.buyer_partner || 'Corporate Sourcing'}</strong></p>
                    </div>

                    <!-- Progress Bar -->
                    <div class="space-y-1.5 my-4">
                        <div class="flex justify-between text-xs font-bold text-slate-700">
                            <span>Pooled: ${p.current_quantity} / ${p.target_quantity} Q</span>
                            <span class="text-emerald-700 font-black">${p.progress_pct}%</span>
                        </div>
                        <div class="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
                            <div class="h-full bg-gradient-to-r from-emerald-500 to-green-600 rounded-full transition-all duration-500" style="width: ${p.progress_pct}%"></div>
                        </div>
                        <span class="text-[11px] text-slate-400 block">${p.remaining_quantity} Quintals remaining to complete bulk lot</span>
                    </div>
                </div>

                <div class="mt-4 pt-4 border-t border-slate-100 flex items-center justify-between">
                    <span class="text-xs text-slate-500 font-medium">Cutoff: <strong>${p.cutoff_date}</strong></span>
                    <button onclick="openJoinPoolModal(${p.id}, '${p.fpo_name.replace(/'/g, "\\'")}', '${p.crop_name}', ${p.target_price})" 
                        class="py-2.5 px-4 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-xs font-bold shadow-sm transition flex items-center gap-1.5">
                        <i data-lucide="plus-circle" class="w-4 h-4"></i> Pool My Harvest
                    </button>
                </div>
            </div>
        `).join("");
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading FPO pools:", err));
}

// ----------------- STORAGE & ANTI-DISTRESS SALE -----------------
function loadStorageFacilities() {
    fetch("/api/storage-facilities")
    .then(res => res.json())
    .then(facilities => {
        const container = document.getElementById("storage-facilities-grid");
        if (!container) return;

        container.innerHTML = facilities.map(s => `
            <div class="agri-card bg-white rounded-2xl border border-slate-200 p-6 shadow-sm flex flex-col justify-between">
                <div>
                    <div class="flex items-center justify-between mb-2">
                        <span class="px-2.5 py-0.5 text-xs font-bold rounded-full ${s.facility_type.includes('Cold') ? 'bg-blue-100 text-blue-800' : 'bg-emerald-100 text-emerald-800'}">
                            ${s.facility_type}
                        </span>
                        <span class="text-xs font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                            e-NWR ${s.pledge_loan_pct}% Loan Eligible
                        </span>
                    </div>

                    <h3 class="font-bold text-base text-slate-900 mt-2">${s.facility_name}</h3>
                    <p class="text-xs text-slate-500 flex items-center gap-1 mt-0.5">
                        <i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-400"></i> ${s.district}, ${s.state}
                    </p>

                    <div class="mt-4 p-3 bg-slate-50 rounded-xl text-xs space-y-1.5 border border-slate-100">
                        <div class="flex justify-between">
                            <span class="text-slate-500">Available Space:</span>
                            <span class="font-bold text-slate-800">${s.available_capacity.toLocaleString()} / ${s.total_capacity.toLocaleString()} Q</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-500">Monthly Rent:</span>
                            <span class="font-bold text-emerald-700">₹${s.rate_per_month} / Q / month</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-500">Bank Partners:</span>
                            <span class="font-semibold text-slate-700 text-right">${s.bank_partners}</span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between">
                    <a href="tel:${s.contact_phone}" class="w-full py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl text-xs font-bold text-center flex items-center justify-center gap-1.5 transition">
                        <i data-lucide="phone" class="w-3.5 h-3.5 text-emerald-600"></i> Book Space (${s.contact_phone})
                    </a>
                </div>
            </div>
        `).join("");
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading storage facilities:", err));
}

function calculateDistressSale() {
    const qty = document.getElementById("distress-calc-qty")?.value || 100;
    const pNow = document.getElementById("distress-calc-pnow")?.value || 2250;
    const pFuture = document.getElementById("distress-calc-pfuture")?.value || 2550;

    fetch(`/api/distress-sale-calc?quantity=${qty}&harvest_price=${pNow}&expected_price=${pFuture}`)
    .then(res => res.json())
    .then(res => {
        document.getElementById("distress-res-immediate").textContent = `₹${res.distress_sale_amount.toLocaleString()}`;
        document.getElementById("distress-res-loan").textContent = `₹${res.immediate_liquidity_via_enwr_loan.toLocaleString()}`;
        document.getElementById("distress-res-future").textContent = `₹${res.future_value_after_3_months.toLocaleString()}`;
        document.getElementById("distress-res-netgain").textContent = `+₹${res.net_gain_by_storing.toLocaleString()} (+${res.gain_percent}%)`;
    })
    .catch(err => console.error("Error calculating distress sale:", err));
}

// ----------------- MODALS FOR CONTRACT & POOLING -----------------
function openSupplyContractModal(demandId, buyerName, cropName, price) {
    document.getElementById("contract-demand-id").value = demandId;
    document.getElementById("contract-modal-buyer-name").textContent = buyerName;
    document.getElementById("contract-modal-crop-info").textContent = `${cropName} at ₹${price}/Quintal`;
    if (currentUser) {
        document.getElementById("contract-farmer-name").value = currentUser.name;
        document.getElementById("contract-farmer-phone").value = currentUser.phone;
    }
    openModal("supply-contract-modal");
}

function handleContractCommitSubmit(e) {
    e.preventDefault();
    const demand_id = document.getElementById("contract-demand-id").value;
    const farmer_name = document.getElementById("contract-farmer-name").value.trim();
    const farmer_phone = document.getElementById("contract-farmer-phone").value.trim();
    const quantity = document.getElementById("contract-quantity").value;

    fetch("/api/buyer-demands/commit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ demand_id, farmer_name, farmer_phone, quantity })
    })
    .then(res => res.json())
    .then(data => {
        showToast(data.message || "Commitment registered successfully!", "success");
        closeModal("supply-contract-modal");
    })
    .catch(() => showToast("Failed to register commitment", "error"));
}

function openJoinPoolModal(poolId, fpoName, cropName, price) {
    document.getElementById("join-pool-id").value = poolId;
    document.getElementById("join-pool-fpo-name").textContent = fpoName;
    document.getElementById("join-pool-crop-info").textContent = `${cropName} at target ₹${price}/Quintal`;
    if (currentUser) {
        document.getElementById("join-pool-farmer-name").value = currentUser.name;
        document.getElementById("join-pool-farmer-phone").value = currentUser.phone;
    }
    openModal("join-pool-modal");
}

function handleJoinPoolSubmit(e) {
    e.preventDefault();
    const pool_id = document.getElementById("join-pool-id").value;
    const farmer_name = document.getElementById("join-pool-farmer-name").value.trim();
    const farmer_phone = document.getElementById("join-pool-farmer-phone").value.trim();
    const quantity = document.getElementById("join-pool-quantity").value;

    fetch("/api/fpo-pools/join", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pool_id, farmer_name, farmer_phone, quantity })
    })
    .then(res => res.json().then(data => ({ status: res.status, data })))
    .then(({ status, data }) => {
        if (status === 200) {
            showToast(data.message, "success");
            closeModal("join-pool-modal");
            loadFpoPools();
        } else {
            showToast(data.error || "Failed to join pool", "error");
        }
    })
    .catch(() => showToast("Network error while joining pool", "error"));
}

// ----------------- GLOBAL AGRI-EXPORTS & FPO HUB FUNCTIONS -----------------
function loadExportDemands() {
    const container = document.getElementById("export-demands-grid");
    if (!container) return;

    fetch("/api/exports/demands")
        .then(res => res.json())
        .then(demands => {
            if (!demands || demands.length === 0) {
                container.innerHTML = `<div class="col-span-full py-8 text-center text-slate-500 font-medium">No active export orders found.</div>`;
                return;
            }

            container.innerHTML = demands.map(d => `
                <div class="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm hover:shadow-md transition flex flex-col justify-between">
                    <div>
                        <div class="flex items-start justify-between gap-3 mb-3">
                            <div class="flex items-center gap-2.5">
                                <span class="text-2xl">${d.flag_emoji || '🌍'}</span>
                                <div>
                                    <h4 class="font-black text-slate-900 leading-tight">${d.buyer_company}</h4>
                                    <span class="text-xs font-semibold text-slate-500">${d.country} • ${d.destination_port}</span>
                                </div>
                            </div>
                            <span class="px-2.5 py-1 rounded-full text-[10px] font-black uppercase tracking-wider bg-emerald-100 text-emerald-800 border border-emerald-200">
                                ${d.status}
                            </span>
                        </div>

                        <div class="p-4 rounded-2xl bg-gradient-to-br from-purple-50 to-slate-50 border border-purple-100 mb-4">
                            <div class="flex justify-between items-baseline mb-1">
                                <span class="text-xs font-bold text-slate-600">${d.commodity} (${d.variety})</span>
                                <span class="text-xs font-black text-purple-700 bg-purple-100 px-2 py-0.5 rounded-md">${d.container_type}</span>
                            </div>
                            <div class="flex justify-between items-baseline pt-2 border-t border-purple-200/60 mt-2">
                                <div>
                                    <span class="text-[10px] text-slate-500 uppercase font-bold block">Target USD Price:</span>
                                    <span class="text-base font-black text-slate-900">$${d.price_usd_per_mt} <span class="text-xs font-normal text-slate-500">/ MT</span></span>
                                </div>
                                <div class="text-right">
                                    <span class="text-[10px] text-emerald-600 uppercase font-bold block">Farm Payout (INR):</span>
                                    <span class="text-lg font-black text-emerald-700">₹${d.price_inr_equivalent_per_kg} <span class="text-xs font-normal text-slate-500">/ kg</span></span>
                                </div>
                            </div>
                        </div>

                        <div class="space-y-2 text-xs text-slate-600 mb-4">
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">Origin Port (India):</span>
                                <span class="font-bold text-slate-800">${d.origin_port_india}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">Volume Required:</span>
                                <span class="font-bold text-slate-800">${d.volume_mt} Metric Tons</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">Payment Protocol:</span>
                                <span class="font-bold text-emerald-700">${d.payment_terms}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">APEDA Code:</span>
                                <span class="font-mono font-bold text-slate-700 bg-slate-100 px-1.5 py-0.5 rounded">${d.apeda_code}</span>
                            </div>
                        </div>
                    </div>

                    <div class="pt-4 border-t border-slate-100 flex items-center gap-2">
                        <button onclick="openJoinExportModal(${d.id}, '${d.buyer_company.replace(/'/g, "\\'")}', '${d.country.replace(/'/g, "\\'")}', '${d.commodity.replace(/'/g, "\\'")}', ${d.price_inr_equivalent_per_kg})" class="w-full py-2.5 px-3 rounded-xl bg-purple-700 hover:bg-purple-800 text-white font-bold text-xs flex items-center justify-center gap-1.5 shadow-sm transition">
                            <i data-lucide="ship" class="w-4 h-4"></i>
                            <span data-i18n="btn_join_export">${t('btn_join_export')}</span>
                        </button>
                    </div>
                </div>
            `).join("");

            if (window.lucide) lucide.createIcons();
        })
        .catch(err => console.error("Error loading export demands:", err));
}

function loadFpoExportLots() {
    const container = document.getElementById("fpo-export-lots-grid");
    if (!container) return;

    fetch("/api/fpo-exports/lots")
        .then(res => res.json())
        .then(lots => {
            if (!lots || lots.length === 0) {
                container.innerHTML = `<div class="col-span-full py-8 text-center text-slate-500 font-medium">No active FPO export lots found.</div>`;
                return;
            }

            container.innerHTML = lots.map(l => `
                <div class="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm hover:shadow-md transition flex flex-col justify-between">
                    <div>
                        <div class="flex items-start justify-between gap-2 mb-3">
                            <div>
                                <span class="text-[10px] font-black uppercase tracking-wider text-purple-700 bg-purple-50 px-2 py-0.5 rounded-full border border-purple-200">
                                    ${l.fpo_reg_no}
                                </span>
                                <h4 class="font-black text-slate-900 text-base mt-1.5 leading-snug">${l.fpo_name}</h4>
                                <span class="text-xs text-slate-500 font-medium">${l.origin_hub}</span>
                            </div>
                            <span class="px-2 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-emerald-50 text-emerald-700 border border-emerald-200 shrink-0">
                                ${l.status}
                            </span>
                        </div>

                        <!-- Commodity & Premium Highlight -->
                        <div class="p-3.5 rounded-2xl bg-slate-50 border border-slate-100 mb-4">
                            <div class="flex justify-between items-center mb-1">
                                <span class="font-bold text-slate-800 text-xs">${l.commodity} (${l.variety})</span>
                                <span class="text-xs font-black text-emerald-600 bg-emerald-100 px-2 py-0.5 rounded-md">
                                    +${l.export_premium_pct}% ${t('export_premium')}
                                </span>
                            </div>
                            <div class="flex items-baseline justify-between pt-2 border-t border-slate-200/60 mt-1">
                                <span class="text-xs text-slate-500">Domestic Mandi: <del>₹${l.mandi_domestic_price_per_kg}/kg</del></span>
                                <span class="text-base font-black text-emerald-700">₹${l.export_price_per_kg} / kg</span>
                            </div>
                        </div>

                        <!-- Container Fill Progress Bar -->
                        <div class="mb-4">
                            <div class="flex justify-between text-xs font-bold mb-1">
                                <span class="text-slate-600">${t('container_fill')}: ${l.current_tonnage} / ${l.target_container_mt} MT</span>
                                <span class="text-purple-700 font-black">${l.fill_percentage}%</span>
                            </div>
                            <div class="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
                                <div class="h-full bg-gradient-to-r from-purple-600 to-emerald-500 rounded-full transition-all duration-500" style="width: ${l.fill_percentage}%"></div>
                            </div>
                            <span class="text-[11px] text-slate-500 mt-1 block font-medium">📦 ${l.container_spec}</span>
                        </div>

                        <div class="space-y-1.5 text-xs text-slate-600 mb-4">
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">${t('export_dest')}:</span>
                                <span class="font-bold text-slate-800">${l.export_destination}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">${t('export_origin')}:</span>
                                <span class="font-bold text-slate-800">${l.departure_port}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">Inspection Bureau:</span>
                                <span class="font-bold text-purple-700">${l.inspection_agency}</span>
                            </div>
                            <div class="flex justify-between">
                                <span class="text-slate-500 font-medium">${t('farmers_joined')}:</span>
                                <span class="font-bold text-slate-800">${l.participating_farmers} smallholders</span>
                            </div>
                        </div>
                    </div>

                    <div class="pt-4 border-t border-slate-100 flex items-center gap-2">
                        <button onclick="openJoinExportModal(${l.id}, '${l.fpo_name.replace(/'/g, "\\'")}', '${l.export_destination.replace(/'/g, "\\'")}', '${l.commodity.replace(/'/g, "\\'")}', ${l.export_price_per_kg})" class="flex-1 py-2.5 px-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs flex items-center justify-center gap-1.5 shadow-sm transition">
                            <i data-lucide="package-plus" class="w-4 h-4"></i>
                            <span data-i18n="btn_join_export">${t('btn_join_export')}</span>
                        </button>
                        <button onclick="openCertificateModal(${l.id}, '${l.fpo_name.replace(/'/g, "\\'")}', '${l.commodity.replace(/'/g, "\\'")}', '${l.inspection_agency.replace(/'/g, "\\'")}', '${l.export_destination.replace(/'/g, "\\'")}')" class="py-2.5 px-3 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs flex items-center justify-center gap-1 transition" title="View APEDA Phytosanitary Clearance">
                            <i data-lucide="file-check" class="w-4 h-4 text-purple-600"></i>
                        </button>
                    </div>
                </div>
            `).join("");

            if (window.lucide) lucide.createIcons();
        })
        .catch(err => console.error("Error loading FPO export lots:", err));
}

function openJoinExportModal(lotId, fpoName, destination, commodity, exportPrice) {
    document.getElementById("join-export-lot-id").value = lotId;
    document.getElementById("join-export-fpo-title").textContent = fpoName;
    document.getElementById("join-export-dest-info").textContent = `${destination} • ${commodity}`;
    document.getElementById("join-export-price-info").textContent = `₹${exportPrice} / kg (Export FOB Settlement)`;
    
    if (currentUser) {
        document.getElementById("join-export-farmer-name").value = currentUser.name;
        document.getElementById("join-export-farmer-phone").value = currentUser.phone;
        document.getElementById("join-export-farmer-village").value = currentUser.location || "Tiruchirappalli, Tamil Nadu";
    }
    openModal("join-fpo-export-modal");
}

function handleJoinExportSubmit(e) {
    e.preventDefault();
    const lot_id = document.getElementById("join-export-lot-id").value;
    const farmer_name = document.getElementById("join-export-farmer-name").value.trim();
    const farmer_phone = document.getElementById("join-export-farmer-phone").value.trim();
    const village_district = document.getElementById("join-export-farmer-village").value.trim();
    const quantity_kg = document.getElementById("join-export-quantity-kg").value;

    fetch("/api/fpo-exports/join", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lot_id, farmer_name, farmer_phone, village_district, quantity_kg })
    })
    .then(res => res.json().then(data => ({ status: res.status, data })))
    .then(({ status, data }) => {
        if (status === 200) {
            showToast(`Batch Allocated: ${data.batch_trace_id}! Projected Realization: ₹${data.projected_payout_inr.toLocaleString()}`, "success");
            closeModal("join-fpo-export-modal");
            loadFpoExportLots();
        } else {
            showToast(data.error || "Failed to commit export lot", "error");
        }
    })
    .catch(() => showToast("Network error while submitting export commitment", "error"));
}

function openCertificateModal(lotId, fpoName, commodity, agency, destination) {
    document.getElementById("cert-fpo-name").textContent = fpoName;
    document.getElementById("cert-commodity").textContent = commodity;
    document.getElementById("cert-agency").textContent = agency;
    document.getElementById("cert-destination").textContent = destination;
    document.getElementById("cert-doc-id").textContent = `APEDA/EXP-2026/0${lotId}-FCL`;
    openModal("export-certificate-modal");
}
