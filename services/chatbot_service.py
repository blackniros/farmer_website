import re

RESPONSES = [
    {
        "keywords": ["urea", "fertilizer", "dap", "npk", "dose", "खाद", "यूरिया"],
        "answer": "For balanced nutrition, adhere to the recommended N:P:K ratio (typically 4:2:1 for cereals). Apply all DAP/Potash at final land preparation as basal dose. Split Urea into 2-3 applications (at tillering and panicle initiation) to reduce nitrogen leaching. Always test soil using the Soil Health Card scheme before high dose application."
    },
    {
        "keywords": ["pm kisan", "installment", "pm-kisan", "6000", "सम्मान निधि", "किस्त"],
        "answer": "Under PM-Kisan Samman Nidhi, eligible farmers receive ₹6,000 annually in 3 equal installments of ₹2,000 via direct DBT. To check your status or complete e-KYC, ensure your Aadhaar is linked to your bank account and visit pmkisan.gov.in or consult your local CSC centre."
    },
    {
        "keywords": ["yellow", "rust", "wheat", "रतुआ", "पीला"],
        "answer": "Yellow Rust shows powdery yellow stripes on wheat leaves. Immediately spray Propiconazole 25% EC (Tilt) @ 1ml/liter of water (approx 200ml per acre in 200 liters of water) during clear weather. Avoid excess irrigation."
    },
    {
        "keywords": ["pest", "insect", "aphid", "spray", "कीट", "माहू", "सुंडी"],
        "answer": "For sucking pests like aphids, jassids, and whiteflies, use 5% Neem Seed Kernel Extract (NSKE) or spray Imidacloprid 17.8% SL @ 0.5ml/liter water. Always spray in the early morning or late afternoon to protect pollinator bees."
    },
    {
        "keywords": ["price", "mandi", "rate", "msp", "भाव", "मंडी"],
        "answer": "You can check real-time mandi prices across all major APMC markets directly in the 'Mandi Rates' tab of this portal! Current Wheat modal rates are trending around ₹2,400-₹2,520/quintal, and Basmati Paddy is around ₹3,800-₹4,100/quintal."
    },
    {
        "keywords": ["sell", "list", "buyer", "crop", "बेचना", "खरीदार"],
        "answer": "To sell your harvest directly to verified wholesale buyers without middleman cuts: 1) Click 'Sell Crop' or go to 'My Listings'. 2) Enter crop name, quantity (in Quintals), expected price, and upload a clear photo. 3) Buyers across India can immediately contact you via phone or WhatsApp!"
    },
    {
        "keywords": ["weather", "rain", "forecast", "मौसम", "बारिश"],
        "answer": "Check the Live Weather Advisory on your Dashboard! We calculate daily farming recommendations including whether today is favorable for spraying pesticides, drying grains, or scheduled irrigation."
    },
    {
        "keywords": ["organic", "jeevamrut", "natural", "जैविक"],
        "answer": "To prepare 200 Liters of Jeevamrutha: Mix 10kg fresh desi cow dung, 10 liters cow urine, 2kg jaggery, 2kg besan (gram flour), and a handful of fertile farm soil in 200 liters water. Stir clockwise twice daily and let ferment for 4-5 days in the shade before applying with irrigation."
    },
    {
        "keywords": ["export", "apeda", "dubai", "singapore", "foreign", "reefer", "container", "निर्यात", "ஏற்றுமதி", "ರಫ್ತು"],
        "answer": "Through Kisan Connect's 'FPO & Exports' portal, smallholders can pool harvest with local FPOs into 20ft/40ft Reefer containers for direct export to Dubai, Singapore, the UK, and Europe! Export consignments adhere to APEDA phytosanitary and MRL pesticide limits, unlocking premiums of +35% to +130% over local APMC rates. You can also download official APEDA packing manifests and inspection specifications directly in CSV format."
    },
    {
        "keywords": ["fpo", "collective", "pool", "consortium", "एफपीओ", "உழவர் உற்பத்தியாளர்", "ಸಂಘ"],
        "answer": "Farmer Producer Organizations (FPOs) empower smallholders through collective bargaining. By pooling crops together, FPOs aggregate 20-50 Metric Ton lots, bypassing village middlemen, sharing refrigerated transport, and unlocking institutional corporate and export contracts. Visit the 'FPO & Exports' tab to view open aggregation pools or commit your harvest."
    }
]

DEFAULT_ANSWER = "Namaste Kisan Bhai! I am your AI Agri-Assistant. You can ask me about crop diseases, fertilizer calculations (Urea/DAP/NPK), PM-Kisan and subsidy schemes, mandi prices, or how to list and sell your crops on this platform."

def get_bot_response(query):
    if not query:
        return DEFAULT_ANSWER
    
    q_lower = query.lower()
    for item in RESPONSES:
        for kw in item["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r'\b', q_lower) or kw in q_lower:
                return item["answer"]
                
    return "Thank you for asking! For this specific crop inquiry, we recommend verifying local Krishi Vigyan Kendra (KVK) guidelines or using our 'Crop Disease Detection' tool if you notice symptoms on your leaves. How else can I assist your farming today?"
