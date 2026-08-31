// Weather & Mandi Module
function loadWeather(location) {
    const loc = location || (currentUser ? currentUser.location : "Ludhiana, Punjab");
    fetch(`/api/weather?location=${encodeURIComponent(loc)}`)
    .then(res => res.json())
    .then(data => {
        const locLabel = document.getElementById("weather-loc-label");
        if (locLabel) locLabel.textContent = data.location;
        document.getElementById("weather-temp-val").textContent = `${data.temperature}°C`;
        document.getElementById("weather-condition-val").textContent = data.condition;
        document.getElementById("weather-humidity-val").textContent = `${data.humidity}%`;
        document.getElementById("weather-wind-val").textContent = `${data.wind_speed} km/h`;
        document.getElementById("weather-rain-val").textContent = `${data.rain_probability}%`;
        
        // Render Advisories
        const advisoryContainer = document.getElementById("weather-advisories-list");
        if (advisoryContainer) {
            advisoryContainer.innerHTML = data.advisories.map(adv => `
                <div class="flex items-start gap-3 p-3 rounded-lg ${
                    adv.type === 'warning' ? 'bg-amber-50 border border-amber-200 text-amber-900' :
                    adv.type === 'alert' ? 'bg-rose-50 border border-rose-200 text-rose-900' :
                    adv.type === 'info' ? 'bg-blue-50 border border-blue-200 text-blue-900' :
                    'bg-emerald-50 border border-emerald-200 text-emerald-900'
                }">
                    <i data-lucide="${adv.type === 'warning' || adv.type === 'alert' ? 'alert-triangle' : 'check-circle'}" class="w-5 h-5 mt-0.5 shrink-0"></i>
                    <div>
                        <span class="font-bold text-xs uppercase tracking-wide px-1.5 py-0.5 rounded bg-white/70 mr-1">${adv.category}</span>
                        <span class="text-sm font-medium">${adv.text}</span>
                    </div>
                </div>
            `).join("");
            lucide.createIcons();
        }
        
        // Render 3-Day Forecast
        const forecastContainer = document.getElementById("weather-forecast-list");
        if (forecastContainer) {
            forecastContainer.innerHTML = data.forecast.map(f => `
                <div class="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-100 text-sm">
                    <span class="font-semibold text-slate-700">${f.day}</span>
                    <span class="text-slate-500">${f.condition}</span>
                    <span class="font-bold text-emerald-700">${f.temp}°C</span>
                    <span class="text-xs text-blue-600 flex items-center gap-1"><i data-lucide="cloud-rain" class="w-3.5 h-3.5"></i> ${f.rain_prob}%</span>
                </div>
            `).join("");
            lucide.createIcons();
        }
    })
    .catch(err => console.error("Error loading weather:", err));
}

function loadMandiPrices() {
    const crop = document.getElementById("mandi-filter-crop")?.value || "";
    const state = document.getElementById("mandi-filter-state")?.value || "";
    const search = document.getElementById("mandi-search-input")?.value || "";

    const url = `/api/mandi?crop=${encodeURIComponent(crop)}&state=${encodeURIComponent(state)}&search=${encodeURIComponent(search)}`;
    fetch(url)
    .then(res => res.json())
    .then(data => {
        renderMandiMarquee(data.prices);
        renderMandiTable(data.prices);
    })
    .catch(err => console.error("Error loading mandi prices:", err));
}

function renderMandiMarquee(prices) {
    const marquee = document.getElementById("mandi-ticker-content");
    if (!marquee) return;
    const tickerItems = prices.map(p => `
        <span class="inline-flex items-center gap-2 mx-5 text-sm font-medium text-slate-800">
            <span class="font-bold text-emerald-800">${p.crop_name}</span>
            <span class="text-xs text-slate-500">(${p.market_name}, ${p.state})</span>:
            <span class="font-semibold">₹${p.modal_price.toLocaleString()}/Q</span>
            <span class="text-xs font-bold ${p.change_pct >= 0 ? 'text-emerald-600' : 'text-rose-600'}">
                ${p.change_pct >= 0 ? '▲ +' : '▼ '}${p.change_pct}%
            </span>
        </span>
    `).join("");
    marquee.innerHTML = tickerItems + tickerItems;
}

function renderMandiTable(prices) {
    const grid = document.getElementById("mandi-grid");
    if (!grid) return;
    
    if (prices.length === 0) {
        grid.innerHTML = `<div class="col-span-full text-center py-12 text-slate-400 font-bold">${t('mandi_no_results') || 'No mandi market rates match your search.'}</div>`;
        return;
    }

    grid.innerHTML = prices.map(p => `
        <div class="agri-card bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between hover:shadow-md transition">
            <div>
                <div class="flex items-center justify-between mb-2">
                    <span class="px-2.5 py-0.5 text-xs font-bold rounded-full bg-emerald-100 text-emerald-800">${p.category}</span>
                    <span class="text-xs font-bold px-2 py-0.5 rounded ${p.change_pct >= 0 ? 'bg-emerald-50 text-emerald-600' : 'bg-rose-50 text-rose-600'}">
                        ${p.change_pct >= 0 ? '▲ +' : '▼ '}${p.change_pct}%
                    </span>
                </div>
                <h4 class="font-black text-lg text-slate-900">${p.crop_name}</h4>
                <p class="text-xs text-slate-500 flex items-center gap-1 mt-1">
                    <i data-lucide="map-pin" class="w-3.5 h-3.5 text-slate-400"></i> ${p.market_name}, ${p.state}
                </p>
            </div>
            <div class="mt-4 pt-4 border-t border-slate-100 flex items-end justify-between">
                <div>
                    <span class="text-[10px] text-slate-400 block uppercase font-bold tracking-wider">${t('mandi_modal_rate')}</span>
                    <span class="text-2xl font-black text-emerald-700">₹${p.modal_price.toLocaleString()}</span>
                    <span class="text-xs text-slate-500 font-bold">/ ${t('mandi_per_quintal')}</span>
                </div>
                <div class="text-right text-xs text-slate-500 font-medium space-y-0.5">
                    <div>${t('mandi_min')}: <span class="font-bold text-slate-700">₹${p.min_price}</span></div>
                    <div>${t('mandi_max')}: <span class="font-bold text-slate-700">₹${p.max_price}</span></div>
                </div>
            </div>
        </div>
    `).join("");
    lucide.createIcons();
}
