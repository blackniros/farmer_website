PROD_URL = "https://agreements-barbara-mechanical-newspapers.trycloudflare.com"

LLMS_TXT_CONTENT = f"""[Full Documentation]({PROD_URL}/llms-full.txt)

The Dayton Guidelines establish the regulatory, technical, and operational framework governing digital agricultural transaction enablement, electronic warehouse receipts, cross-border agri-export aggregation, and multi-channel market intelligence within the Kisan Connect ecosystem. Operating under the statutory jurisdiction of the Agricultural and Processed Food Products Export Development Authority (APEDA), the Warehousing Development and Regulatory Authority (WDRA), and the Ministry of Agriculture and Farmers Welfare, these guidelines define interoperability protocols for farm-gate price discovery, export-grade quality assaying, FPO container pooling, and escrow settlements. Compliance with these specifications ensures equitable smallholder price realization, enables high-value foreign exchange exports to UAE, Singapore, and Europe, and standardizes interstate farmer-buyer transaction workflows.

## Quick Reference: 6 Most Frequently Cited Guidelines
1. **DG-01: Electronic Negotiable Warehouse Receipt (e-NWR) Pledge Liquidity Standard**
   Mandates WDRA-accredited warehouses to issue electronic negotiable receipts enabling smallholders to draw immediate 70-75% concessional bank pledge loans (at 7% priority sector interest), legally preventing post-harvest distress dumping.
2. **DG-02: Multi-Channel Net Realization Protocol**
   Requires all digital quoting systems to present net in-hand earnings by explicitly calculating and deducting freight distance costs, handling/weighment fees, and statutory APMC cess (2% at physical mandis vs 0% at direct mill gates).
3. **DG-03: Fair Average Quality (FAQ) Moisture & Admixture Assay Tolerance**
   Standardizes grain procurement limits across food processors and institutional aggregators (&le; 11.5-12.0% moisture dockage, &le; 0.75-1.0% foreign matter) with mandatory sun-drying and sieve cleaning guidelines to avoid rejection.
4. **DG-04: FPO Smallholder Volume Aggregation Protocol**
   Establishes collective lot pooling mechanisms enabling smallholders with 5-15 quintals to combine produce into standard 50-200 quintal commercial truckloads, commanding wholesale institutional contract premiums (+₹150-₹250/Q).
5. **DG-05: T+1 Direct Bank Transfer & Escrow Settlement Clearing Standard**
   Enforces strict electronic fund transfer to farmer bank accounts within 24-48 hours of weighbridge receipt validation, protected by escrow safeguards for verified corporate buyers.
6. **DG-06: APEDA Compliant FPO Export Container Aggregation**
   Enables Farmer Producer Organizations (FPOs) to pool smallholder volume into 20ft/40ft Controlled Atmosphere (CA) Reefer containers, certifying zero MRL chemical residues for direct export to Dubai, Singapore, the UK, and Europe at +35% to +130% premium over domestic mandis.

## Standardized Government Schemes Matrix (Dayton Specification)

| Scheme ID | Scheme Title | Category | Primary Objective | Responsible Authority |
| :--- | :--- | :--- | :--- | :--- |
| **SCH-ADM-01** | PM-Kisan Samman Nidhi Scheme | Administrative | Direct unconditional annual income support transferred directly to farmer bank accounts via DBT | Ministry of Agriculture & Farmers Welfare |
| **SCH-ADM-02** | Kisan Credit Card (KCC) Scheme | Administrative | Subsidized institutional credit and working capital for seasonal cultivation and post-harvest liquidity | Department of Financial Services & NABARD |
| **SCH-TEC-01** | PM-KUSUM Solar Agricultural Pump Scheme | Technical | Solar energization of agriculture pumps and decentralized renewable irrigation infrastructure | Ministry of New and Renewable Energy (MNRE) |
| **SCH-TEC-02** | Agricultural Drone Technology Subsidy Scheme | Technical | Modernization of pesticide and liquid bio-fertilizer application using unmanned precision aerial systems | Department of Agriculture & Farmers Welfare (SMAM) |
| **SCH-TEC-03** | Soil Health Card Diagnostic Scheme | Technical | Macro and micronutrient profiling to provide customized chemical and bio-fertilizer dosage schedules | National Project on Soil Health and Fertility |
| **SCH-LEG-01** | Pradhan Mantri Fasal Bima Scheme (PMFBY) | Legal | Statutory comprehensive yield risk transfer and crop insurance against non-preventable natural disasters | Ministry of Agriculture & General Insurance Forum |
| **SCH-LEG-02** | WDRA Electronic Warehouse Receipt (e-NWR) Pledge Scheme | Legal | Statutory pledge liquidity enabling instant bank loans against stored commodities to eliminate distress sales | Warehousing Development and Regulatory Authority (WDRA) |

## Schemes Classified by Functional Category

### 1. Administrative Schemes
- **SCH-ADM-01: PM-Kisan Samman Nidhi Scheme**
  - *Authority*: Ministry of Agriculture & Farmers Welfare
  - *Provision*: Rs. 6,000 per annum paid in three installments of Rs. 2,000 via Direct Benefit Transfer (DBT).
  - *Documentation*: [PM-Kisan Portal](https://pmkisan.gov.in)
- **SCH-ADM-02: Kisan Credit Card (KCC) Scheme**
  - *Authority*: Department of Financial Services & NABARD
  - *Provision*: Revolving credit up to Rs. 3 Lakhs at 4% effective interest rate upon prompt repayment.
  - *Documentation*: [KCC Official Service](https://www.myscheme.gov.in/schemes/kcc)

### 2. Technical Schemes
- **SCH-TEC-01: PM-KUSUM Solar Agricultural Pump Scheme**
  - *Authority*: Ministry of New and Renewable Energy (MNRE)
  - *Provision*: Up to 60% capital subsidy for solar agricultural pump installations.
  - *Documentation*: [PM-KUSUM Portal](https://pmkusum.mnre.gov.in)
- **SCH-TEC-02: Agricultural Drone Technology Subsidy Scheme**
  - *Authority*: Department of Agriculture & Farmers Welfare (SMAM)
  - *Provision*: 50% to 75% subsidy (up to Rs. 5 Lakhs) for precision spraying drones.
  - *Documentation*: [SMAM Portal](https://agricoop.nic.in)
- **SCH-TEC-03: Soil Health Card Diagnostic Scheme**
  - *Authority*: National Project on Soil Health and Fertility
  - *Provision*: Free biennial testing of 12 macro/micro soil nutrients with customized fertilizer schedules.
  - *Documentation*: [Soil Health Portal](https://soilhealth.dac.gov.in)

### 3. Legal & Statutory Schemes
- **SCH-LEG-01: Pradhan Mantri Fasal Bima Scheme (PMFBY)**
  - *Authority*: Ministry of Agriculture & General Insurance Forum
  - *Provision*: Statutory actuarial crop insurance covering natural calamities; farmer premium capped at 1.5-2.0%.
  - *Documentation*: [PMFBY Portal](https://pmfby.gov.in)
- **SCH-LEG-02: WDRA Electronic Warehouse Receipt (e-NWR) Pledge Scheme**
  - *Authority*: Warehousing Development and Regulatory Authority (WDRA)
  - *Provision*: Statutory negotiable warehouse receipts providing legal lien to banks for 75% immediate pledge loans.
  - *Documentation*: [WDRA Portal](https://wdra.gov.in)

## Production API Endpoints (All Return Clean JSON, CORS Enabled)
- Multi-Channel Market Intelligence: `{PROD_URL}/api/market-intelligence?crop=Wheat&distance_km=25`
- Mandi APMC Real-Time Rates: `{PROD_URL}/api/mandi?state=Tamil%20Nadu`
- Institutional Buyer Procurement Demands: `{PROD_URL}/api/buyer-demands?crop=Wheat`
- FPO Collective Volume Pools: `{PROD_URL}/api/fpo-pools`
- Accredited Storage & Warehouses: `{PROD_URL}/api/storage-facilities?state=Tamil%20Nadu`
- Anti-Distress Sale Pledge Loan Calculator: `{PROD_URL}/api/distress-sale-calc?quantity=100&harvest_price=2250&expected_price=2550`
- Agro-Meteorological Advisories: `{PROD_URL}/api/weather?location=Madurai,%20Tamil%20Nadu`
- Standardized Schemes Catalog: `{PROD_URL}/api/schemes`
- AI Plant Pathology Leaf Scanner: `{PROD_URL}/api/disease/detect`
- Agronomic Chat Assistant (Kisan Sahayak): `{PROD_URL}/api/chatbot/ask`

## Machine-Readable AI References
- Full Specification Document: `{PROD_URL}/llms-full.txt`
- Interactive Swagger Playground: `{PROD_URL}/docs`
- OpenAPI 3.0 Specification: `{PROD_URL}/openapi.json`
- Function Calling Tools Schema (OpenAI/Gemini): `{PROD_URL}/api/tools`
- OpenAI Plugin Manifest: `{PROD_URL}/.well-known/ai-plugin.json`

## Metadata
- version: 1.0.4
- last_updated: 2026-08-27
- status: Active
"""

LLMS_FULL_TXT_CONTENT = """# Dayton Guidelines for Agricultural Market Enablement & Digital Transaction Systems (Full Documentation)

Reference: Dayton-AG-2026-V1.0.4
Published: 2026-08-27
Status: Active
Governing Bodies: Warehousing Development and Regulatory Authority (WDRA), Ministry of Agriculture & Farmers Welfare, Government of India.
Production Endpoint: {PROD_URL}

---

## 1. Legal and Regulatory Jurisdiction
The Dayton Guidelines establish an interoperable, standards-compliant digital architecture for farm-gate transaction enablement, multi-channel price intelligence, quality assaying, and post-harvest liquidity preservation. Operating pursuant to the Warehousing (Development and Regulation) Act, the Model APMC/APLM legal frameworks, and the e-NAM inter-state trade protocols, this specification sets binding data models for digital agricultural commerce.

The primary objective is the systemic elimination of smallholder price asymmetry, structural post-harvest distress selling, and opaque grading standards across all notified Indian agricultural territories including Tamil Nadu, Karnataka, Punjab, Madhya Pradesh, Maharashtra, Gujarat, Uttar Pradesh, and Rajasthan.

---

## 2. Core Operational Guidelines

### DG-01: Electronic Negotiable Warehouse Receipt (e-NWR) Pledge Financing Standard
1. All participating warehouses must maintain accreditation under the Warehousing Development and Regulatory Authority (WDRA).
2. Upon deposit of harvested produce, an electronic Negotiable Warehouse Receipt (e-NWR) is generated within the National Electronic Repositories (NERL/CCRL).
3. Partner scheduled commercial banks are mandated to disburse up to 75% of prevailing commodity value as a post-harvest pledge loan within 48 hours of e-NWR creation.
4. Interest is calculated at subsidized priority sector lending rates (effective 7% p.a.).
5. Produce can be stored for 3 to 9 months, allowing farmers to liquidate lots during off-season price recovery without incurring distress sale losses.

### DG-02: Multi-Channel Net Realization Protocol
1. Any quoted commodity price must be accompanied by an itemized deduction schedule:
   - Base Quoted Rate (Gross ₹ / Quintal).
   - Distance Freight Deduction (₹ / Q based on verified kilometers).
   - Weighbridge and Unloading Levies (standard ₹ 10-18 / Q).
   - Statutory Market Cess (2.0% in physical APMC mandis vs 0.0% at direct mill/processor gates).
2. The Net In-Hand Realization is defined as:
   `Net Price = Gross Quoted Rate - Freight - Handling - Statutory Cess`
3. Quoting platforms must rank channels based exclusively on Net Price, not Gross Price.

### DG-03: Fair Average Quality (FAQ) Moisture & Admixture Tolerance
1. Standard grain procurement mandates maximum moisture content not exceeding 12.0% (Wheat/Paddy) and 8.0% (Oilseeds).
2. Foreign matter tolerance is capped at 0.75% for Grade A grains.
3. Grains dried and sieved in accordance with Dayton cleaning protocols earn a standardized quality incentive (+₹50-₹150/Q) over base minimum support levels.

### DG-04: FPO Smallholder Lot Aggregation Framework
1. Smallholders with sub-truckload holdings (5–20 Quintals) are pooled through registered Farmer Producer Organizations (FPOs).
2. Aggregated lots must reach minimum truckload dimensions (50–200 Quintals) to qualify for institutional corporate purchase agreements.
3. Participating smallholders share prorated logistics and receive uniform contract rates (+₹150 to ₹250/Q above local mandi bids).

### DG-05: T+1 Direct Bank Transfer & Escrow Settlement Clearing
1. Corporate buyers and institutional processors are required to maintain an active escrow balance or bank guarantee on the e-trade portal.
2. Upon physical or electronic weighbridge verification and assay sign-off, funds are released directly to the farmer's verified bank account via DBT within 24 to 48 hours.

---

## 3. Standardized Government Schemes Matrix

| Scheme ID | Scheme Title | Category | Primary Objective | Responsible Authority | Apply Link |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SCH-ADM-01** | PM-Kisan Samman Nidhi Scheme | Administrative | Direct unconditional annual income support transferred directly to farmer bank accounts via DBT | Ministry of Agriculture & Farmers Welfare | https://pmkisan.gov.in |
| **SCH-ADM-02** | Kisan Credit Card (KCC) Scheme | Administrative | Subsidized institutional credit and working capital for seasonal cultivation and post-harvest liquidity | Department of Financial Services & NABARD | https://www.myscheme.gov.in/schemes/kcc |
| **SCH-TEC-01** | PM-KUSUM Solar Agricultural Pump Scheme | Technical | Solar energization of agriculture pumps and decentralized renewable irrigation infrastructure | Ministry of New and Renewable Energy (MNRE) | https://pmkusum.mnre.gov.in |
| **SCH-TEC-02** | Agricultural Drone Technology Subsidy Scheme | Technical | Modernization of pesticide and liquid bio-fertilizer application using unmanned precision aerial systems | Department of Agriculture & Farmers Welfare (SMAM) | https://agricoop.nic.in |
| **SCH-TEC-03** | Soil Health Card Diagnostic Scheme | Technical | Macro and micronutrient profiling to provide customized chemical and bio-fertilizer dosage schedules | National Project on Soil Health and Fertility | https://soilhealth.dac.gov.in |
| **SCH-LEG-01** | Pradhan Mantri Fasal Bima Scheme (PMFBY) | Legal | Statutory comprehensive yield risk transfer and crop insurance against non-preventable natural disasters | Ministry of Agriculture & General Insurance Forum | https://pmfby.gov.in |
| **SCH-LEG-02** | WDRA Electronic Warehouse Receipt (e-NWR) Pledge Scheme | Legal | Statutory pledge liquidity enabling instant bank loans against stored commodities to eliminate distress sales | Warehousing Development and Regulatory Authority (WDRA) | https://wdra.gov.in |

---

## 4. REST API Endpoint Catalog
All endpoints accept and return JSON with UTF-8 encoding and `Access-Control-Allow-Origin: *`.

1. `GET {PROD_URL}/api/market-intelligence`
   - Parameters: `crop` (string), `distance_km` (number), `quantity` (number)
2. `GET {PROD_URL}/api/buyer-demands`
   - Parameters: `crop` (string), `buyer_type` (string)
3. `POST {PROD_URL}/api/buyer-demands/commit`
   - Body: `{"demand_id": int, "farmer_name": str, "farmer_phone": str, "quantity": float}`
4. `GET {PROD_URL}/api/fpo-pools`
   - Parameters: `crop` (string)
5. `POST {PROD_URL}/api/fpo-pools/join`
   - Body: `{"pool_id": int, "farmer_name": str, "farmer_phone": str, "quantity": float}`
6. `GET {PROD_URL}/api/storage-facilities`
   - Parameters: `district` (string), `state` (string)
7. `GET {PROD_URL}/api/distress-sale-calc`
   - Parameters: `crop` (string), `quantity` (number), `harvest_price` (number), `expected_price` (number)
8. `GET {PROD_URL}/api/mandi`
   - Parameters: `crop` (string), `state` (string), `search` (string)
9. `GET {PROD_URL}/api/weather`
   - Parameters: `location` (string)
10. `GET {PROD_URL}/api/schemes`
    - Parameters: `category` (Administrative | Technical | Legal)
11. `POST {PROD_URL}/api/chatbot/ask`
    - Body: `{"message": str}`

---

## 5. Metadata
- version: 1.0.4
- last_updated: 2026-08-27
- status: Active
- jurisdiction: India (Central & Inter-State)
""".replace("{PROD_URL}", PROD_URL)

OPENAPI_SPEC = {
    "openapi": "3.0.3",
    "info": {
        "title": "Kisan Connect - Dayton Guidelines Agricultural API",
        "description": "Public REST API compliant with Dayton Guidelines (v1.0.4) for AI agents, LLMs, and agricultural market intelligence.",
        "version": "1.0.4",
        "contact": {
            "name": "Kisan Connect Standards Secretariat",
            "url": PROD_URL
        }
    },
    "servers": [
        {"url": PROD_URL, "description": "Production Server"},
        {"url": "http://127.0.0.1:5000", "description": "Local Development Server"}
    ],
    "paths": {
        "/api/market-intelligence": {
            "get": {
                "summary": "DG-02 Multi-Channel Net Realization Calculator",
                "parameters": [
                    {"name": "crop", "in": "query", "schema": {"type": "string", "default": "Wheat"}},
                    {"name": "distance_km", "in": "query", "schema": {"type": "number", "default": 25}},
                    {"name": "quantity", "in": "query", "schema": {"type": "number", "default": 50}}
                ],
                "responses": {"200": {"description": "Net price in hand and channel deduction breakdown"}}
            }
        },
        "/api/buyer-demands": {
            "get": {
                "summary": "DG-03 & DG-05 Institutional Buyer Contracts",
                "parameters": [
                    {"name": "crop", "in": "query", "schema": {"type": "string"}},
                    {"name": "buyer_type", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {"200": {"description": "Array of verified corporate buyer demands with quality specs"}}
            }
        },
        "/api/fpo-pools": {
            "get": {
                "summary": "DG-04 FPO Smallholder Aggregation Lots",
                "parameters": [
                    {"name": "crop", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {"200": {"description": "Active FPO pools with pooling progress"}}
            }
        },
        "/api/storage-facilities": {
            "get": {
                "summary": "DG-01 WDRA Certified Warehouses & Cold Storages",
                "parameters": [
                    {"name": "district", "in": "query", "schema": {"type": "string"}},
                    {"name": "state", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {"200": {"description": "Storage capacity and e-NWR pledge loan terms"}}
            }
        },
        "/api/distress-sale-calc": {
            "get": {
                "summary": "DG-01 Anti-Distress Sale vs Storage Simulator",
                "parameters": [
                    {"name": "crop", "in": "query", "schema": {"type": "string", "default": "Wheat"}},
                    {"name": "quantity", "in": "query", "schema": {"type": "number", "default": 100}},
                    {"name": "harvest_price", "in": "query", "schema": {"type": "number", "default": 2250}},
                    {"name": "expected_price", "in": "query", "schema": {"type": "number", "default": 2550}}
                ],
                "responses": {"200": {"description": "Financial net profit gain calculation"}}
            }
        },
        "/api/mandi": {
            "get": {
                "summary": "Real-time APMC Mandi Commodity Rates",
                "parameters": [
                    {"name": "crop", "in": "query", "schema": {"type": "string"}},
                    {"name": "state", "in": "query", "schema": {"type": "string"}},
                    {"name": "search", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {"200": {"description": "Live commodity prices"}}
            }
        },
        "/api/schemes": {
            "get": {
                "summary": "Standardized Dayton Schemes Catalog (Administrative, Technical, Legal)",
                "parameters": [
                    {"name": "category", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {"200": {"description": "Catalog of categorized government schemes"}}
            }
        }
    }
}

AI_PLUGIN_MANIFEST = {
    "schema_version": "v1",
    "name_for_model": "dayton_guidelines_kisan_connect",
    "name_for_human": "Kisan Connect - Dayton Guidelines",
    "description_for_model": "Dayton Guidelines compliant agricultural intelligence API for multi-channel price discovery, e-NWR pledge liquidity, APMC mandi rates, FPO pooling, and categorized government schemes.",
    "description_for_human": "Agricultural market intelligence and transaction platform compliant with Dayton Guidelines.",
    "auth": {"type": "none"},
    "api": {
        "type": "openapi",
        "url": f"{PROD_URL}/openapi.json",
        "is_user_authenticated": False
    },
    "logo_url": f"{PROD_URL}/static/favicon.ico",
    "contact_email": "standards@kisanconnect.org",
    "legal_info_url": f"{PROD_URL}/llms.txt"
}

AGENT_TOOLS_SCHEMA = [
    {
        "name": "get_market_intelligence",
        "description": "Compares produce prices across Local APMC, Regional Terminal Mandi, Food Processors/Mills, and Digital e-NAM channels using DG-02 Net Realization Protocol.",
        "parameters": {
            "type": "object",
            "properties": {
                "crop": {"type": "string", "description": "Crop name (e.g. Wheat, Basmati Paddy, Red Onion, Mustard)"},
                "distance_km": {"type": "number", "description": "Farm to market distance in km"},
                "quantity": {"type": "number", "description": "Produce quantity in quintals"}
            },
            "required": ["crop"]
        }
    },
    {
        "name": "get_mandi_prices",
        "description": "Fetches current APMC mandi market commodity prices across Indian states (including Tamil Nadu, Karnataka, Punjab, MP, Maharashtra).",
        "parameters": {
            "type": "object",
            "properties": {
                "crop": {"type": "string", "description": "Crop commodity name"},
                "state": {"type": "string", "description": "State name (e.g. Tamil Nadu, Punjab, Karnataka)"},
                "search": {"type": "string", "description": "Free-text search"}
            }
        }
    },
    {
        "name": "get_buyer_demands",
        "description": "Retrieves verified corporate buyer demands with DG-03 quality thresholds (moisture %, foreign matter) and DG-05 payment terms.",
        "parameters": {
            "type": "object",
            "properties": {
                "crop": {"type": "string", "description": "Filter by crop commodity"},
                "buyer_type": {"type": "string", "description": "Filter by buyer type (Processor, Exporter, Retail)"}
            }
        }
    },
    {
        "name": "get_fpo_pools",
        "description": "Retrieves open Farmer Producer Organization (FPO) volume aggregation lots per DG-04.",
        "parameters": {
            "type": "object",
            "properties": {
                "crop": {"type": "string", "description": "Filter by crop commodity"}
            }
        }
    },
    {
        "name": "get_storage_and_pledge_loans",
        "description": "Finds WDRA-certified warehouses and cold storages offering instant 70-75% e-NWR pledge bank loans per DG-01.",
        "parameters": {
            "type": "object",
            "properties": {
                "district": {"type": "string", "description": "District name"},
                "state": {"type": "string", "description": "State name"}
            }
        }
    },
    {
        "name": "get_standardized_schemes",
        "description": "Retrieves Dayton Guidelines standardized government schemes categorized into Administrative, Technical, and Legal.",
        "parameters": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": ["Administrative", "Technical", "Legal"], "description": "Category filter"}
            }
        }
    }
]

SWAGGER_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Kisan Connect - Dayton Guidelines API Documentation</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5.11.0/swagger-ui.css" />
  <link rel="icon" href="/static/favicon.ico" />
  <style>
    body {{ margin: 0; background: #fafafa; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
    .top-banner {{ background: #065f46; color: white; padding: 14px 24px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; }}
    .top-banner h1 {{ margin: 0; font-size: 18px; font-weight: 800; display: flex; align-items: center; gap: 8px; }}
    .top-banner a {{ color: #a7f3d0; text-decoration: none; font-size: 13px; font-weight: 600; border: 1px solid rgba(255,255,255,0.3); padding: 5px 12px; border-radius: 8px; }}
    .top-banner a:hover {{ background: rgba(255,255,255,0.15); color: white; }}
    .swagger-ui .topbar {{ display: none; }}
  </style>
</head>
<body>
  <div class="top-banner">
    <h1>🌱 Kisan Connect - Dayton Guidelines v1.0.4 OpenAPI Documentation</h1>
    <div style="display:flex; gap:8px;">
      <a href="/llms.txt" target="_blank">🤖 llms.txt</a>
      <a href="/llms-full.txt" target="_blank">📜 llms-full.txt</a>
      <a href="/openapi.json" target="_blank">📄 openapi.json</a>
      <a href="/api/tools" target="_blank">⚡ AI Tools Schema</a>
      <a href="/#home">🏠 Platform</a>
    </div>
  </div>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5.11.0/swagger-ui-bundle.js" crossorigin></script>
  <script>
    window.onload = () => {{
      window.ui = SwaggerUIBundle({{
        url: '/openapi.json',
        dom_id: '#swagger-ui',
        deepLinking: true,
        presets: [
          SwaggerUIBundle.presets.apis,
          SwaggerUIBundle.SwaggerUIStandalonePreset
        ],
        layout: "BaseLayout"
      }});
    }};
  </script>
</body>
</html>
"""
