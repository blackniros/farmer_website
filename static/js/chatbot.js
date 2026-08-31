// Kisan Sahayak (Chatbot) & Schemes Module
function toggleChatbot() {
    const drawer = document.getElementById("chatbot-drawer");
    drawer.classList.toggle("hidden");
    if (!drawer.classList.contains("hidden")) {
        document.getElementById("chatbot-input")?.focus();
    }
}

function sendChatMessage(presetText) {
    const input = document.getElementById("chatbot-input");
    const query = presetText || input.value.trim();
    if (!query) return;

    appendChatMessage("user", query);
    if (!presetText) input.value = "";

    const typingId = "typing-" + Date.now();
    const chatBody = document.getElementById("chatbot-messages");
    chatBody.innerHTML += `
        <div id="${typingId}" class="flex gap-2 items-start my-2">
            <div class="w-7 h-7 rounded-full bg-emerald-600 text-white flex items-center justify-center shrink-0 text-xs font-bold">KS</div>
            <div class="p-3 bg-slate-100 rounded-2xl rounded-tl-none text-xs text-slate-500 animate-pulse">Thinking...</div>
        </div>
    `;
    chatBody.scrollTop = chatBody.scrollHeight;

    fetch("/api/chatbot/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: query })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById(typingId)?.remove();
        appendChatMessage("bot", data.reply);
    })
    .catch(() => {
        document.getElementById(typingId)?.remove();
        appendChatMessage("bot", "Network connection lost. Please retry.");
    });
}

function appendChatMessage(sender, text) {
    const chatBody = document.getElementById("chatbot-messages");
    const isUser = sender === "user";
    const msgHTML = `
        <div class="flex gap-2 items-start my-2 ${isUser ? 'justify-end' : ''}">
            ${!isUser ? '<div class="w-7 h-7 rounded-full bg-emerald-600 text-white flex items-center justify-center shrink-0 text-xs font-bold">KS</div>' : ''}
            <div class="p-3 rounded-2xl text-xs max-w-[80%] ${
                isUser ? 'bg-emerald-600 text-white rounded-tr-none' : 'bg-slate-100 text-slate-800 rounded-tl-none'
            }">
                ${text}
            </div>
        </div>
    `;
    chatBody.innerHTML += msgHTML;
    chatBody.scrollTop = chatBody.scrollHeight;
}

function loadSchemes(category) {
    const cat = category || "all";
    fetch(`/api/schemes?category=${encodeURIComponent(cat)}`)
    .then(res => res.json())
    .then(schemes => {
        const grid = document.getElementById("schemes-grid");
        if (grid) {
            grid.innerHTML = schemes.map(s => {
                const badgeColor = s.category === 'Administrative' ? 'bg-blue-100 text-blue-800' :
                                   s.category === 'Technical' ? 'bg-purple-100 text-purple-800' :
                                   'bg-emerald-100 text-emerald-800';
                return `
                    <div class="agri-card bg-white rounded-3xl border border-slate-200 p-6 shadow-sm flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-3">
                                <div class="flex items-center gap-1.5">
                                    <span class="px-2.5 py-0.5 text-[11px] font-black rounded-lg ${badgeColor}">${s.category}</span>
                                    <span class="text-[11px] font-mono font-bold text-slate-400">${s.scheme_code || ''}</span>
                                </div>
                                <i data-lucide="shield-check" class="w-5 h-5 text-emerald-600"></i>
                            </div>
                            <h3 class="font-black text-lg text-slate-900 mb-1">${currentLang === 'hi' && s.title_hi ? s.title_hi : s.title}</h3>
                            <p class="text-xs text-slate-500 font-semibold mb-2">Authority: <span class="text-slate-700 font-bold">${s.responsible_authority}</span></p>
                            <p class="text-sm text-slate-600 mb-4">${s.description}</p>
                            
                            <div class="space-y-2 text-xs bg-slate-50 p-4 rounded-2xl mb-4 border border-slate-100">
                                <div>
                                    <span class="font-bold text-slate-700 block mb-0.5">Primary Objective:</span>
                                    <span class="text-slate-600">${s.primary_objective}</span>
                                </div>
                                <div class="pt-2 border-t border-slate-200">
                                    <span class="font-bold text-emerald-800 block mb-0.5">Key Benefit:</span>
                                    <span class="text-emerald-700 font-semibold">${s.benefits}</span>
                                </div>
                            </div>
                        </div>
                        
                        <a href="${s.apply_link}" target="_blank" rel="noopener noreferrer" 
                           class="w-full py-2.5 px-4 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold text-center flex items-center justify-center gap-1.5 transition shadow-sm">
                           Apply on Official Portal <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
                        </a>
                    </div>
                `;
            }).join("");
        }

        // Render Dayton Schemes Matrix Table
        const tableBody = document.getElementById("schemes-matrix-table-body");
        if (tableBody) {
            tableBody.innerHTML = schemes.map(s => `
                <tr class="border-b border-slate-100 hover:bg-slate-50/80 transition text-xs">
                    <td class="py-3 px-4 font-mono font-bold text-emerald-700">${s.scheme_code || 'SCH-01'}</td>
                    <td class="py-3 px-4 font-bold text-slate-900">${s.title}</td>
                    <td class="py-3 px-4">
                        <span class="px-2 py-0.5 text-[10px] font-black rounded ${
                            s.category === 'Administrative' ? 'bg-blue-100 text-blue-800' :
                            s.category === 'Technical' ? 'bg-purple-100 text-purple-800' :
                            'bg-emerald-100 text-emerald-800'
                        }">
                            ${s.category}
                        </span>
                    </td>
                    <td class="py-3 px-4 text-slate-600 leading-relaxed max-w-xs">${s.primary_objective}</td>
                    <td class="py-3 px-4 font-semibold text-slate-700">${s.responsible_authority}</td>
                    <td class="py-3 px-4 text-right">
                        <a href="${s.apply_link}" target="_blank" class="text-emerald-700 hover:text-emerald-800 font-bold flex items-center justify-end gap-1">
                            Portal <i data-lucide="external-link" class="w-3 h-3"></i>
                        </a>
                    </td>
                </tr>
            `).join("");
        }
        lucide.createIcons();
    })
    .catch(err => console.error("Error loading schemes:", err));
}
