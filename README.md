# 🌾 Kisan Connect - Smart Farmer Portal & Global Agri-Export Platform

An all-in-one digital agricultural marketplace and intelligence platform built to eliminate distress sales, connect smallholders with Farmer Producer Organizations (FPOs), provide real-time mandi price discovery (in kg), and unlock APEDA-certified global export opportunities (Dubai, Singapore, UK, EU, Saudi Arabia).

---

## 🏗️ Architecture Overview

```
agri_connect/
├── 📱 FRONTEND
│   ├── templates/
│   │   └── index.html                # Single Page Application UI & Modals
│   └── static/
│       ├── css/                      # Custom styles & Tailwind CSS CDN
│       └── js/
│           ├── app.js                # Core App Router, Navigation & i18n
│           ├── translations.js       # 6-Language Regional Translations (EN, HI, PA, MR, TA, KN)
│           ├── marketplace.js        # Direct Crop Marketplace, Search, Filters & Price Comparison
│           ├── market_intel.js       # Channel Price Comparison, FPO Aggregation & Export Demands
│           ├── disease.js            # AI Crop Disease Detection Doctor
│           ├── chatbot.js            # Kisan Sahayak Multilingual AI Assistant
│           ├── weather_mandi.js      # Weather Forecasts & Live Mandi Prices (₹/kg)
│           └── auth.js               # Farmer & Buyer Authentication Modal Logic
│
├── ⚙️ BACKEND (REST API)
│   ├── app.py                        # Flask API Application, Routes & Controller Handlers
│   ├── run.py                        # WSGI Production Server Entrypoint
│   ├── database.py                   # SQLite Schema, Models & Pre-seeded Sample Data
│   ├── auth.py                       # JWT Authentication & Password Hashing
│   └── services/
│       ├── ai_tools_service.py       # OpenAPI 3.0, Gemini/OpenAI Tool Specs & Dayton Guidelines (llms.txt)
│       ├── export_service.py         # APEDA Export Contracts, FPO Reefer Pools & CSV Streaming
│       ├── market_intel_service.py   # Multi-Channel Price Engine & Distress Sale Calculator
│       ├── mandi_service.py          # State/District APMC Mandi Rates & Price Trends (₹/kg)
│       ├── schemes_service.py        # Central & State Government Agricultural Schemes
│       ├── weather_service.py        # Agro-meteorological Weather & Advisory Data
│       ├── chatbot_service.py        # Natural Language FAQ & Agricultural Advice Engine
│       └── disease_service.py        # Image Disease Diagnosis Simulator
│
├── 🗄️ DATABASE & CONFIG
│   ├── agri.db                       # Pre-seeded SQLite Database
│   ├── requirements.txt              # Python Dependencies (Flask, Gunicorn, Pillow, Requests)
│   ├── Procfile                      # Cloud Hosting Deployment Process (web: gunicorn app:app)
│   └── test_api.py                   # Automated Test Suite (29/29 Integration Tests)
```

---

## ✨ Key Features

1. **Multilingual Regional Access**: Complete real-time translation across 6 languages (**English, Hindi, Punjabi, Marathi, Tamil, Kannada**).
2. **Tamil Nadu & Trichy District Integration**: District-level mandi pricing, weather advisories, and Cauvery Delta FPO integration.
3. **Global Agri-Exports & APEDA Hub**: Direct international trade contracts with verified buyers in UAE, Singapore, UK, Netherlands, and Saudi Arabia.
4. **FPO Reefer Container Aggregation**: Smallholders pool kg-level harvests into 20ft/40ft export containers to earn +35% to +130% premiums over domestic mandis.
5. **One-Click CSV Data Downloads**: Export live APMC mandi rates and FPO export consignment manifests directly to Excel/Sheets.
6. **AI Disease Doctor & Kisan Sahayak**: Instant leaf diagnosis and multilingual chat assistance for farming inquiries and government schemes.
7. **Interoperable AI & LLM Standards**: Implements OpenAPI 3.0, OpenAI/Gemini function schemas, and Dayton Guidelines `llms.txt`.

---

## 🚀 Quickstart (Run Locally)

```bash
# 1. Clone the repository
git clone https://github.com/your-username/kisan-connect.git
cd kisan-connect

# 2. Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python run.py
```
Open your browser at `http://127.0.0.1:5000`.

---

## ☁️ 1-Click Cloud Deployment (Render.com)

1. Connect your repository to [Render.com](https://render.com).
2. Set:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
3. Click **Deploy**!
