import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'agri.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT "farmer",
        language_pref TEXT DEFAULT "en",
        location TEXT DEFAULT "Punjab",
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS crops (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        crop_name TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity REAL NOT NULL,
        unit TEXT DEFAULT "kg",
        price REAL NOT NULL,
        location TEXT NOT NULL,
        image_url TEXT,
        status TEXT DEFAULT "Active",
        description TEXT,
        harvest_date TEXT,
        date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS mandi_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT NOT NULL,
        category TEXT NOT NULL,
        state TEXT NOT NULL,
        district TEXT NOT NULL,
        market_name TEXT NOT NULL,
        min_price REAL NOT NULL,
        max_price REAL NOT NULL,
        modal_price REAL NOT NULL,
        change_pct REAL DEFAULT 0.0,
        date_str TEXT NOT NULL
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS schemes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scheme_code TEXT UNIQUE,
        title TEXT NOT NULL,
        title_hi TEXT,
        category TEXT NOT NULL,
        primary_objective TEXT NOT NULL,
        responsible_authority TEXT NOT NULL,
        description TEXT NOT NULL,
        eligibility TEXT NOT NULL,
        benefits TEXT NOT NULL,
        apply_link TEXT
    )
    ''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_id INTEGER NOT NULL,
        buyer_name TEXT NOT NULL,
        buyer_phone TEXT NOT NULL,
        message TEXT,
        date_sent TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT "Pending",
        FOREIGN KEY (crop_id) REFERENCES crops (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS disease_scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        crop_name TEXT NOT NULL,
        disease_detected TEXT NOT NULL,
        confidence REAL NOT NULL,
        severity TEXT NOT NULL,
        remedy TEXT NOT NULL,
        chemical_control TEXT,
        image_url TEXT,
        scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS channel_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT NOT NULL,
        variety TEXT NOT NULL,
        channel_type TEXT NOT NULL,
        market_name TEXT NOT NULL,
        location TEXT NOT NULL,
        gross_price REAL NOT NULL,
        typical_freight_per_q REAL NOT NULL DEFAULT 30.0,
        unloading_per_q REAL NOT NULL DEFAULT 15.0,
        payment_terms TEXT NOT NULL,
        reliability_rating REAL DEFAULT 4.5,
        notes TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS buyer_demands (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        buyer_name TEXT NOT NULL,
        buyer_type TEXT NOT NULL,
        crop_name TEXT NOT NULL,
        variety TEXT NOT NULL,
        quantity_required REAL NOT NULL,
        unit TEXT DEFAULT "Quintals",
        offered_price REAL NOT NULL,
        moisture_max_pct REAL NOT NULL,
        foreign_matter_max_pct REAL NOT NULL,
        delivery_location TEXT NOT NULL,
        payment_terms TEXT NOT NULL,
        trust_score REAL DEFAULT 4.8,
        deals_completed INTEGER DEFAULT 50,
        verified_badge TEXT DEFAULT "Verified Institutional",
        contact_phone TEXT,
        status TEXT DEFAULT "Open"
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS fpo_pools (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fpo_name TEXT NOT NULL,
        crop_name TEXT NOT NULL,
        variety TEXT NOT NULL,
        target_quantity REAL NOT NULL,
        current_quantity REAL NOT NULL DEFAULT 0.0,
        target_price REAL NOT NULL,
        location TEXT NOT NULL,
        farmer_count INTEGER DEFAULT 0,
        cutoff_date TEXT NOT NULL,
        buyer_partner TEXT,
        status TEXT DEFAULT "Open"
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS fpo_pool_contributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pool_id INTEGER NOT NULL,
        farmer_id INTEGER,
        farmer_name TEXT NOT NULL,
        farmer_phone TEXT NOT NULL,
        quantity_contributed REAL NOT NULL,
        date_joined TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (pool_id) REFERENCES fpo_pools (id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS storage_facilities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        facility_name TEXT NOT NULL,
        facility_type TEXT NOT NULL,
        district TEXT NOT NULL,
        state TEXT NOT NULL,
        available_capacity REAL NOT NULL,
        total_capacity REAL NOT NULL,
        unit TEXT DEFAULT "Quintals",
        rate_per_month REAL NOT NULL,
        pledge_loan_pct REAL DEFAULT 75.0,
        bank_partners TEXT,
        contact_phone TEXT NOT NULL
    )
    ''')
    

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS export_demands (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        buyer_company TEXT NOT NULL,
        country TEXT NOT NULL,
        flag_emoji TEXT DEFAULT "🌍",
        commodity TEXT NOT NULL,
        variety TEXT NOT NULL,
        container_type TEXT NOT NULL,
        volume_mt REAL NOT NULL,
        price_usd_per_mt REAL NOT NULL,
        price_inr_equivalent_per_kg REAL NOT NULL,
        destination_port TEXT NOT NULL,
        origin_port_india TEXT NOT NULL,
        quality_spec TEXT NOT NULL,
        payment_terms TEXT NOT NULL,
        apeda_code TEXT NOT NULL,
        status TEXT DEFAULT "Active Bidding"
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS fpo_export_lots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fpo_name TEXT NOT NULL,
        fpo_reg_no TEXT NOT NULL,
        commodity TEXT NOT NULL,
        variety TEXT NOT NULL,
        target_container_mt REAL NOT NULL,
        current_tonnage REAL DEFAULT 0.0,
        export_price_per_kg REAL NOT NULL,
        mandi_domestic_price_per_kg REAL NOT NULL,
        export_destination TEXT NOT NULL,
        origin_hub TEXT NOT NULL,
        departure_port TEXT NOT NULL,
        container_spec TEXT NOT NULL,
        participating_farmers INTEGER DEFAULT 0,
        inspection_agency TEXT NOT NULL,
        shipment_date TEXT NOT NULL,
        status TEXT DEFAULT "Booking Open"
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS fpo_export_contributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lot_id INTEGER NOT NULL,
        farmer_id INTEGER,
        farmer_name TEXT NOT NULL,
        farmer_phone TEXT NOT NULL,
        village_district TEXT NOT NULL,
        quantity_kg REAL NOT NULL,
        batch_trace_id TEXT NOT NULL,
        pesticide_tested_status TEXT DEFAULT "Compliant",
        date_pledged TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (lot_id) REFERENCES fpo_export_lots (id)
    )
    ''')

    conn.commit()
    conn.close()

def seed_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Seed Distinct Farmers and Buyers
    cursor.execute('DELETE FROM users')
    default_users = [
        (1, "Ramesh Patel", "9876543210", generate_password_hash("kisan123"), "farmer", "en", "Ludhiana, Punjab"),
        (2, "Selvam Ramanathan", "9840223344", generate_password_hash("kisan123"), "farmer", "ta", "Trichy, Tamil Nadu"),
        (3, "Murugan Sundaram", "9840123456", generate_password_hash("kisan123"), "farmer", "ta", "Madurai, Tamil Nadu"),
        (4, "Anitha Krishnan", "9840556677", generate_password_hash("kisan123"), "farmer", "ta", "Dindigul, Tamil Nadu"),
        (5, "Kailash Shinde", "9822334455", generate_password_hash("kisan123"), "farmer", "mr", "Nashik, Maharashtra"),
        (6, "Sunita Verma", "9812345678", generate_password_hash("kisan123"), "farmer", "hi", "Indore, Madhya Pradesh"),
        (7, "Gurpreet Singh", "9898989898", generate_password_hash("kisan123"), "farmer", "pa", "Amritsar, Punjab"),
        (8, "Basavaraj Gowda", "9845098765", generate_password_hash("kisan123"), "farmer", "kn", "Shimoga, Karnataka"),
        (9, "Govindbhai Patel", "9825112233", generate_password_hash("kisan123"), "farmer", "en", "Rajkot, Gujarat"),
        (10, "Kisan Mandi Traders", "9123456789", generate_password_hash("buyer123"), "buyer", "en", "Delhi Wholesale Market"),
        (11, "AgriFresh Exports", "9234567890", generate_password_hash("buyer123"), "buyer", "en", "Chennai Port Hub")
    ]
    cursor.executemany(
        'INSERT INTO users (id, name, phone, password_hash, role, language_pref, location) VALUES (?, ?, ?, ?, ?, ?, ?)',
        default_users
    )

    # Seed Crops in KILOGRAMS (kg) with DIFFERENT FARMER NAMES and NO DUPLICATES
    cursor.execute('DELETE FROM crops')
    default_crops = [
        (1, "Sharbati Golden Wheat", "Grains", 5000.0, "kg", 24.50, "Ludhiana, Punjab", "/static/samples/wheat.jpg", "Active", "High-grade Sharbati wheat, direct farm fresh, moisture < 11%, zero pesticide residue.", "2026-03-25"),
        (2, "Grand Naine Cavendish Bananas", "Fruits", 3500.0, "kg", 21.00, "Trichy, Tamil Nadu", "/static/samples/banana.jpg", "Active", "Fresh harvested Cauvery riverbank Grand Naine bananas. Export-grade uniform hands.", "2026-04-10"),
        (3, "Thanjavur Ponni Raw Rice", "Grains", 8000.0, "kg", 42.00, "Madurai, Tamil Nadu", "/static/samples/rice.jpg", "Active", "Cauvery delta aged fine grain Ponni paddy, naturally sun-dried, moisture 11.5%.", "2026-04-05"),
        (4, "Sambar Small Shallots", "Vegetables", 1800.0, "kg", 32.50, "Dindigul, Tamil Nadu", "/static/samples/onion.jpg", "Active", "Premium shallots (chinna vengayam), high pungency, cured with dried necks.", "2026-04-02"),
        (5, "Nasik Export Red Onions", "Vegetables", 6000.0, "kg", 18.50, "Nashik, Maharashtra", "/static/samples/onion.jpg", "Active", "Medium-sized export quality red onions (45-55mm). High shelf life, shade cured.", "2026-04-01"),
        (6, "Kufri Jyoti Table Potatoes", "Vegetables", 7500.0, "kg", 12.50, "Indore, Madhya Pradesh", "/static/samples/potato.jpg", "Active", "Grade A table potatoes, cold-storage ready, unwashed dry skin.", "2026-03-30"),
        (7, "Basmati Rice 1121 Super", "Grains", 6500.0, "kg", 38.00, "Amritsar, Punjab", "/static/samples/rice.jpg", "Active", "Aromatic 1121 Basmati paddy, average grain length 8.4mm, zero broken dockage.", "2026-04-08"),
        (8, "Organic Yellow Soybean", "Pulses", 4200.0, "kg", 46.00, "Shimoga, Karnataka", "/static/samples/soybean.jpg", "Active", "High-protein clean yellow soybean seed. 98% germination rate.", "2026-04-04"),
        (9, "Shankar-6 Long Staple Cotton", "Cash Crops", 3000.0, "kg", 71.00, "Rajkot, Gujarat", "/static/samples/cotton.jpg", "Active", "Hand-picked Shankar-6 cotton, low trash content (<2.5%), high micronaire.", "2026-03-28"),
        (2, "Desi Hybrid Table Tomatoes", "Vegetables", 2200.0, "kg", 16.00, "Trichy, Tamil Nadu", "/static/samples/tomato.jpg", "Active", "Freshly plucked firm red tomatoes from Cauvery delta farm, long transit endurance.", "2026-04-12")
    ]
    cursor.executemany(
        'INSERT INTO crops (user_id, crop_name, category, quantity, unit, price, location, image_url, status, description, harvest_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_crops
    )

    # Seed Mandi Prices (Including Tamil Nadu and Trichy)
    cursor.execute('DELETE FROM mandi_prices')
    default_mandis = [
        ("Ponni Paddy", "Grains", "Tamil Nadu", "Madurai", "Madurai APMC", 2450.0, 2750.0, 2620.0, 1.4, "2026-04-14"),
        ("Banana (Grand Naine)", "Fruits", "Tamil Nadu", "Tiruchirappalli", "Trichy Wholesale Market", 1800.0, 2300.0, 2100.0, 1.1, "2026-04-14"),
        ("Small Shallot Onion", "Vegetables", "Tamil Nadu", "Dindigul", "Dindigul Market", 2900.0, 3500.0, 3250.0, 2.2, "2026-04-14"),
        ("Tomato (Hybrid)", "Vegetables", "Tamil Nadu", "Tiruchirappalli", "Trichy Gandhi Market", 1400.0, 1800.0, 1600.0, -0.8, "2026-04-14"),
        ("Coconut (Medium)", "Cash Crops", "Tamil Nadu", "Coimbatore", "Pollachi Coconut Market", 2800.0, 3200.0, 3050.0, 0.8, "2026-04-14"),
        ("Red Onion", "Vegetables", "Tamil Nadu", "Chennai", "Koyambedu Wholesale", 2100.0, 2600.0, 2400.0, 1.8, "2026-04-14"),
        ("Wheat (Sharbati)", "Grains", "Punjab", "Ludhiana", "Khanna Grain Market", 2325.0, 2520.0, 2460.0, 1.8, "2026-04-14"),
        ("Wheat (Standard)", "Grains", "Madhya Pradesh", "Indore", "Indore Mandi", 2150.0, 2380.0, 2275.0, -0.5, "2026-04-14"),
        ("Basmati Paddy 1121", "Grains", "Haryana", "Karnal", "Karnal Mandi", 3600.0, 4100.0, 3890.0, 2.4, "2026-04-14"),
        ("Red Onion", "Vegetables", "Maharashtra", "Nashik", "Lasalgaon APMC", 1600.0, 2100.0, 1880.0, -2.1, "2026-04-14"),
        ("Potato (Jyoti)", "Vegetables", "Uttar Pradesh", "Agra", "Agra Mandi", 1100.0, 1350.0, 1260.0, 0.8, "2026-04-14"),
        ("Soybean Yellow", "Pulses", "Madhya Pradesh", "Ujjain", "Ujjain Mandi", 4400.0, 4780.0, 4620.0, 1.1, "2026-04-14"),
        ("Cotton Shankar-6", "Cash Crops", "Gujarat", "Rajkot", "Rajkot Mandi", 6850.0, 7350.0, 7150.0, -1.2, "2026-04-14")
    ]
    cursor.executemany(
        'INSERT INTO mandi_prices (crop_name, category, state, district, market_name, min_price, max_price, modal_price, change_pct, date_str) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_mandis
    )

    # Seed Schemes with Standardized "Scheme" nomenclature, IDs, and 3 Categories
    cursor.execute('DELETE FROM schemes')
    standardized_schemes = [
        (
            "SCH-ADM-01",
            "PM-Kisan Samman Nidhi Scheme",
            "प्रधानमंत्री किसान सम्मान निधि योजना",
            "Administrative",
            "Direct unconditional annual income support transferred directly to farmer bank accounts via DBT.",
            "Ministry of Agriculture & Farmers Welfare",
            "Income support of Rs. 6,000 per year in three equal four-monthly installments to ensure liquidity for operational cultivation inputs.",
            "All cultivable landholding farmer families across all Indian States and Union Territories.",
            "Rs. 2,000 transferred every 4 months directly into Aadhaar-seeded bank accounts.",
            "https://pmkisan.gov.in"
        ),
        (
            "SCH-ADM-02",
            "Kisan Credit Card (KCC) Scheme",
            "किसान क्रेडिट कार्ड योजना",
            "Administrative",
            "Subsidized institutional credit and working capital for seasonal cultivation and post-harvest liquidity.",
            "Department of Financial Services & NABARD",
            "Flexible revolving credit up to Rs. 3 Lakhs at an effective concessional interest rate of 4% per annum upon prompt repayment.",
            "All individual farmers, joint borrowers, tenant cultivators, oral lessees, and Self-Help Groups (SHGs).",
            "Collateral-free working capital loan up to Rs. 1.6 Lakhs with 3% prompt repayment incentive.",
            "https://www.myscheme.gov.in/schemes/kcc"
        ),
        (
            "SCH-TEC-01",
            "PM-KUSUM Solar Agricultural Pump Scheme",
            "पीएम कुसुम सौर कृषि पंप योजना",
            "Technical",
            "Solar energization of agriculture pumps and decentralized renewable irrigation infrastructure.",
            "Ministry of New and Renewable Energy (MNRE)",
            "Financial support and capital subsidy up to 60% for installing standalone off-grid solar pumps and solarizing grid-connected tube-wells.",
            "Individual farmers, water user associations, Panchayats, and Farmer Producer Organizations (FPOs).",
            "60% government subsidy (30% Central + 30% State), 30% bank loan; farmer contributes only 10% equity.",
            "https://pmkusum.mnre.gov.in"
        ),
        (
            "SCH-TEC-02",
            "Agricultural Drone Technology Subsidy Scheme",
            "कृषि ड्रोन सब्सिडी योजना",
            "Technical",
            "Modernization of pesticide and liquid bio-fertilizer application using unmanned precision aerial systems.",
            "Department of Agriculture & Farmers Welfare (SMAM)",
            "Capital grants to FPOs and Custom Hiring Centers (CHCs) to purchase agricultural drones to reduce input wastage and exposure risks.",
            "Registered FPOs, Custom Hiring Centers, rural entrepreneurs, and small/marginal/women farmers.",
            "Up to 50% capital subsidy (maximum Rs. 5 Lakhs) for individual progressive farmers and 75% for FPOs.",
            "https://agricoop.nic.in"
        ),
        (
            "SCH-TEC-03",
            "Soil Health Card Diagnostic Scheme",
            "मृदा स्वास्थ्य कार्ड योजना",
            "Technical",
            "Macro and micronutrient profiling to provide customized chemical and bio-fertilizer dosage schedules.",
            "National Project on Soil Health and Fertility",
            "Geo-referenced field sampling every 2 years measuring 12 soil parameters (N, P, K, S, Zn, Fe, Cu, Mn, Bo, pH, EC, Organic Carbon).",
            "All landholders with cultivable agricultural land across all agro-climatic zones.",
            "Free laboratory soil fertility diagnostic report preventing excess urea expenditure and soil degradation.",
            "https://soilhealth.dac.gov.in"
        ),
        (
            "SCH-LEG-01",
            "Pradhan Mantri Fasal Bima Scheme (PMFBY)",
            "प्रधानमंत्री फसल बीमा योजना",
            "Legal",
            "Statutory comprehensive yield risk transfer and crop insurance against non-preventable natural disasters.",
            "Ministry of Agriculture & General Insurance Forum",
            "Actuarial insurance shielding farmers from pre-sowing failure, mid-season localized damage, standing crop loss, and post-harvest cyclonic damage.",
            "All farmers growing notified crops in notified areas including sharecroppers and tenant cultivators.",
            "Farmer premium capped at 1.5% for Rabi, 2% for Kharif, and 5% for commercial/horticultural crops; balance 100% subsidized.",
            "https://pmfby.gov.in"
        ),
        (
            "SCH-LEG-02",
            "WDRA Electronic Warehouse Receipt (e-NWR) Pledge Scheme",
            "ई-एनडब्ल्यूआर गोदाम रसीद गिरवी योजना",
            "Legal",
            "Statutory pledge liquidity enabling instant bank loans against stored commodities to eliminate distress sales.",
            "Warehousing Development and Regulatory Authority (WDRA)",
            "Legal negotiability under the Warehousing (Development and Regulation) Act, allowing farmers to deposit harvest in accredited godowns and draw 75% cash loan.",
            "Any farmer or FPO depositing produce in WDRA-registered certified warehouses and rural silos.",
            "Subsidized priority sector credit up to 75% of commodity value without selling produce during seasonal harvest gluts.",
            "https://wdra.gov.in"
        )
    ]
    cursor.executemany(
        'INSERT INTO schemes (scheme_code, title, title_hi, category, primary_objective, responsible_authority, description, eligibility, benefits, apply_link) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        standardized_schemes
    )

    # Seed Channel Comparative Prices
    cursor.execute('DELETE FROM channel_prices')
    default_channel_prices = [
        ("Wheat", "Sharbati", "Local APMC Mandi", "Ludhiana Local APMC", "Ludhiana (12 km)", 2380.0, 25.0, 15.0, "Same Day Cash", 4.3, "Requires physical queue; 2% cess & weighment cut"),
        ("Wheat", "Sharbati", "Regional Terminal Mandi", "Khanna Terminal Hub", "Khanna (48 km)", 2480.0, 65.0, 15.0, "T+1 Bank Transfer", 4.7, "Higher trading volume; competitive institutional bids"),
        ("Wheat", "Sharbati", "Food Processor / Mill", "Punjab Agro Flour Mills", "Doraha (28 km)", 2550.0, 45.0, 10.0, "T+2 Direct DBT", 4.9, "Requires moisture <11.5%; zero commission; direct mill gate"),
        ("Wheat", "Sharbati", "Digital e-NAM Channel", "National e-NAM Trade", "Online Delivery Hub", 2520.0, 40.0, 10.0, "100% Escrow Protected", 4.8, "Assayed quality certification; interstate buyer network"),

        ("Basmati Paddy", "1121 Super", "Local APMC Mandi", "Karnal APMC", "Karnal (15 km)", 3750.0, 30.0, 18.0, "Cash / Cheque", 4.2, "Arhatiya deduction applies; high market rush"),
        ("Basmati Paddy", "1121 Super", "Regional Terminal Mandi", "Amritsar Rice Exchange", "Amritsar (85 km)", 3950.0, 110.0, 18.0, "T+1 Direct Transfer", 4.8, "Export grade bidding; premium for unbroken long grain"),
        ("Basmati Paddy", "1121 Super", "Food Processor / Exporter", "Kohinoor Modern Rice Mill", "Karnal Industrial Area (22 km)", 4050.0, 45.0, 12.0, "T+1 RTGS Transfer", 4.9, "Moisture <13%, grain length >8.2mm, direct gate entry"),
        ("Basmati Paddy", "1121 Super", "Digital e-NAM Channel", "Haryana e-Trading Portal", "Karnal Hub", 3980.0, 35.0, 12.0, "100% Escrow Protected", 4.7, "Instant weight bridge assaying; online settlement"),

        ("Red Onion", "Nasik Medium", "Local APMC Mandi", "Pimpalgaon APMC", "Pimpalgaon (8 km)", 1750.0, 20.0, 12.0, "Same Day Cash", 4.1, "Volatile intraday bids; heavy seasonal arrival pressure"),
        ("Red Onion", "Nasik Medium", "Regional Terminal Mandi", "Lasalgaon Central Mandi", "Lasalgaon (35 km)", 1920.0, 50.0, 12.0, "T+1 Bank Transfer", 4.6, "Benchmark national rate; strong institutional presence"),
        ("Red Onion", "Nasik Medium", "Food Processor / Dehydration", "Jain Dehydration Plant", "Jalgaon (75 km)", 2100.0, 95.0, 10.0, "T+2 Direct DBT", 4.8, "High dry matter content required; fixed forward contract"),
        ("Red Onion", "Nasik Medium", "Retail Chain Digital Direct", "Reliance Fresh Direct Sourcing", "Nashik Collection Center (18 km)", 2050.0, 35.0, 10.0, "T+1 Bank Transfer", 4.9, "Graded medium size (45-55mm); no arhatiya commission"),

        ("Ponni Paddy", "Thanjavur Fine", "Local APMC Mandi", "Trichy Gandhi Market", "Trichy (10 km)", 2550.0, 20.0, 12.0, "Same Day Cash", 4.4, "Local arhatiya deductions; direct mandi auction"),
        ("Ponni Paddy", "Thanjavur Fine", "Food Processor / Modern Mill", "Cauvery Modern Rice Mill", "Manachanallur (18 km)", 2720.0, 35.0, 10.0, "T+1 Bank Transfer", 4.9, "Moisture <12.0%; zero arhatiya cut; direct mill gate rate")
    ]
    cursor.executemany(
        'INSERT INTO channel_prices (crop_name, variety, channel_type, market_name, location, gross_price, typical_freight_per_q, unloading_per_q, payment_terms, reliability_rating, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_channel_prices
    )

    # Seed Buyer Demands
    cursor.execute('DELETE FROM buyer_demands')
    default_buyer_demands = [
        (
            "ITC Agri-Business Division", "Food Processor / Conglomerate", "Wheat", "Sharbati Premium", 500.0, "Quintals", 2580.0,
            11.5, 0.8, "ITC Sourcing Hub, Khanna", "T+1 Direct Bank Transfer", 4.9, 180, "Gold Verified Corporate", "0161-2854900", "Open"
        ),
        (
            "AgriFresh Tamil Nadu Exports", "Produce Exporter", "Banana", "Grand Naine Cavendish", 400.0, "Quintals", 2250.0,
            14.0, 1.0, "Trichy Export Packhouse", "T+1 RTGS Payment", 4.9, 110, "Gold Verified Corporate", "0431-2481900", "Open"
        ),
        (
            "KRBL Ltd (India Gate Basmati)", "Basmati Rice Exporter", "Basmati Paddy", "1121 Super Extra Long", 800.0, "Quintals", 4120.0,
            12.5, 0.5, "Murthal Procurement Yard, Sonipat", "T+2 Direct DBT via Escrow", 4.9, 210, "Export Certified Buyer", "0130-2483200", "Open"
        ),
        (
            "Mother Dairy Fruit & Vegetable (Safal)", "Retail & Institutional Sourcing", "Red Onion", "Grade A Export Medium", 250.0, "Quintals", 2080.0,
            10.0, 1.0, "Nashik Collection Center", "T+1 Instant Bank Settlement", 4.8, 95, "PSU Institutional Buyer", "0253-2391000", "Open"
        ),
        (
            "Godrej Agrovet Feeds", "Feed & Protein Processor", "Yellow Soybean", "Clean Oilseed Grade", 400.0, "Quintals", 4750.0,
            10.5, 1.5, "Dewas Processing Plant, MP", "T+2 Direct RTGS", 4.7, 75, "Verified Corporate", "07272-258100", "Open"
        )
    ]
    cursor.executemany(
        'INSERT INTO buyer_demands (buyer_name, buyer_type, crop_name, variety, quantity_required, unit, offered_price, moisture_max_pct, foreign_matter_max_pct, delivery_location, payment_terms, trust_score, deals_completed, verified_badge, contact_phone, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_buyer_demands
    )

    # Seed FPO Aggregation Pools
    cursor.execute('DELETE FROM fpo_pools')
    default_fpo_pools = [
        (
            "Cauvery Delta Farmers Producer Co.", "Ponni Paddy", "Thanjavur Fine Grade", 120.0, 78.0, 2720.0,
            "Trichy & Thanjavur, Tamil Nadu", 9, "2026-05-18", "AgriFresh Exports Consortium", "Open"
        ),
        (
            "Trichy Banana Farmers Collective", "Banana", "Grand Naine Export", 150.0, 95.0, 2200.0,
            "Tiruchirappalli & Karur, Tamil Nadu", 12, "2026-05-12", "Safal Retail Sourcing", "Open"
        ),
        (
            "Malwa Kisan Producer Company (FPO)", "Wheat", "Sharbati Premium", 100.0, 68.0, 2560.0,
            "Ludhiana & Khanna Belt", 7, "2026-05-15", "ITC Agri-Business Contract", "Open"
        ),
        (
            "Sahyadri Farmer Producer Co.", "Red Onion", "Nashik Medium Export", 120.0, 45.0, 2050.0,
            "Lasalgaon & Niphad", 6, "2026-05-10", "Mother Dairy Safal Batch", "Open"
        )
    ]
    cursor.executemany(
        'INSERT INTO fpo_pools (fpo_name, crop_name, variety, target_quantity, current_quantity, target_price, location, farmer_count, cutoff_date, buyer_partner, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_fpo_pools
    )

    # Seed Storage & Cold Chain Directory
    cursor.execute('DELETE FROM storage_facilities')
    default_storage = [
        (
            "Tamil Nadu Warehousing Corp (TNWC) Trichy", "WDRA Certified Warehouse", "Tiruchirappalli", "Tamil Nadu",
            4200.0, 12000.0, "Quintals", 22.0, 75.0, "Indian Bank, Canara Bank, SBI (e-NWR Pledge)", "0431-2460800"
        ),
        (
            "Madurai Integrated Agro Cold Storage Hub", "Multi-Commodity Cold Chain", "Madurai", "Tamil Nadu",
            2500.0, 8000.0, "Quintals", 58.0, 70.0, "Indian Overseas Bank, NABARD", "0452-2421800"
        ),
        (
            "Central Warehousing Corp (CWC) Ludhiana", "WDRA Certified Warehouse", "Ludhiana", "Punjab",
            4500.0, 15000.0, "Quintals", 22.0, 75.0, "SBI, PNB, HDFC Bank (e-NWR Pledge Loans)", "0161-2678120"
        ),
        (
            "Sahyadri Cold Storage & Pre-Cooling Hub", "Multi-Commodity Cold Storage", "Nashik", "Maharashtra",
            1200.0, 6000.0, "Quintals", 65.0, 70.0, "Bank of Maharashtra, NABARD", "0253-2789123"
        )
    ]
    cursor.executemany(
        'INSERT INTO storage_facilities (facility_name, facility_type, district, state, available_capacity, total_capacity, unit, rate_per_month, pledge_loan_pct, bank_partners, contact_phone) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_storage
    )


    # Seed International Export Demands
    cursor.execute('DELETE FROM export_demands')
    default_export_demands = [
        (
            "Al-Dahra Global Foods LLC", "United Arab Emirates", "🇦🇪", "Banana", "Grand Naine Cavendish Class 1",
            "40ft CA Reefer (20 MT)", 40.0, 580.0, 48.50, "Jebel Ali Port, Dubai", "Chennai / Tuticorin Port",
            "MRL pesticide compliant, crown fungicide dip, ethylene-scrubbed", "100% Irrevocable Confirmed LC at Sight", "APEDA/HOR/2026/UAE-091", "Active Bidding"
        ),
        (
            "Singapore Asian Agri-Trading Pte", "Singapore", "🇸🇬", "Ponni Paddy", "Aged 1-Yr Delta Fine Grain",
            "20ft Dry Box FCL (24 MT)", 48.0, 920.0, 77.00, "Port of Singapore", "Chennai Port",
            "Moisture <12%, sorting accuracy >99.5%, zero chalky dockage", "Escrow Bank Guarantee (T+1 on BL)", "APEDA/CER/2026/SGP-044", "Active Bidding"
        ),
        (
            "Crown Food Imports UK Ltd", "United Kingdom", "🇬🇧", "Basmati Paddy", "1121 Super Extra Long (8.4mm)",
            "20ft Dry Box Container (20 MT)", 40.0, 1450.0, 121.00, "Port of Felixstowe, UK", "JNPT Mumbai",
            "DNA purity >95%, tricyclazole residue <0.01 mg/kg", "Confirmed Letter of Credit (LC)", "APEDA/BAS/2026/GBR-078", "Active Bidding"
        ),
        (
            "EuroFresh Organic Wholesalers B.V.", "Netherlands", "🇳🇱", "Wheat", "Sharbati Certified Non-GMO",
            "40ft Heavy FCL (26 MT)", 52.0, 450.0, 37.50, "Port of Rotterdam", "Mundra Port, Gujarat",
            "EU residue standard (zero organophosphates), protein >13.5%", "LC 30 Days after Bill of Lading", "APEDA/ORG/2026/NLD-112", "Active Bidding"
        ),
        (
            "Gulf Wholesale Produce Mart", "Saudi Arabia", "🇸🇦", "Red Onion", "Grade 1 Export (45-55 mm)",
            "40ft Ventilated Reefer (28 MT)", 56.0, 420.0, 35.00, "Jeddah Islamic Port", "JNPT Nhava Sheva",
            "Thick papery neck, zero black mold, packed in 10kg red mesh bags", "T/T 50% Advance + 50% on BL copy", "APEDA/VEG/2026/SAU-315", "Active Bidding"
        )
    ]
    cursor.executemany(
        'INSERT INTO export_demands (buyer_company, country, flag_emoji, commodity, variety, container_type, volume_mt, price_usd_per_mt, price_inr_equivalent_per_kg, destination_port, origin_port_india, quality_spec, payment_terms, apeda_code, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_export_demands
    )

    # Seed FPO Export Container Lots
    cursor.execute('DELETE FROM fpo_export_lots')
    default_export_lots = [
        (
            "Cauvery Delta Banana & Paddy FPO Consortium", "FPO/TN/TRI/2022/041", "Banana", "Grand Naine Cavendish",
            20.0, 14.5, 48.50, 21.00, "Dubai (UAE) - Jebel Ali Port", "Trichy Cold Aggregation Center, Tamil Nadu",
            "Tuticorin Port", "40ft High Cube Controlled Atmosphere (CA) Reefer (20 MT)", 18, "APEDA & SGS India", "2026-05-20", "Booking Open"
        ),
        (
            "Thanjavur Ponni Rice Growers Producer Co.", "FPO/TN/TNJ/2023/108", "Ponni Paddy", "Thanjavur Delta Fine",
            24.0, 18.0, 77.00, 42.00, "Singapore - Port of Singapore", "Manachanallur Processing Cluster, Trichy",
            "Chennai Port", "20ft Heavy Dry Freight Container (24 MT)", 14, "TNAU Certified Assay & Phytosanitary Bureau", "2026-05-28", "Booking Open"
        ),
        (
            "Sahyadri Onion Farmers Export Producer Co.", "FPO/MH/NSK/2021/089", "Red Onion", "Nashik Export Grade 1",
            28.0, 21.5, 35.00, 18.50, "Jeddah (Saudi Arabia) - Islamic Port", "Lasalgaon Packhouse, Nashik",
            "JNPT Mumbai", "40ft Continuous Forced Air Ventilated Container (28 MT)", 22, "APEDA Authorized Agri-Export Lab", "2026-05-15", "Booking Open"
        ),
        (
            "Malwa Organic Cereal Producers Association", "FPO/PB/LDH/2022/194", "Wheat", "Sharbati Organic Golden",
            25.0, 16.0, 37.50, 24.50, "Rotterdam (Netherlands)", "Khanna Export Processing Hub, Ludhiana",
            "Mundra Port", "20ft Food-Grade Dry Container (25 MT)", 11, "ECOCERT & APEDA NPOP Certification", "2026-06-05", "Booking Open"
        )
    ]
    cursor.executemany(
        'INSERT INTO fpo_export_lots (fpo_name, fpo_reg_no, commodity, variety, target_container_mt, current_tonnage, export_price_per_kg, mandi_domestic_price_per_kg, export_destination, origin_hub, departure_port, container_spec, participating_farmers, inspection_agency, shipment_date, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        default_export_lots
    )

    # Seed Sample FPO Export Contributions
    cursor.execute('DELETE FROM fpo_export_contributions')
    default_contributions = [
        (1, 2, "Selvam Ramanathan", "9840223344", "Tiruchirappalli, Tamil Nadu", 1200.0, "TRC-BAN-EXP-2026-01", "Compliant"),
        (1, 3, "Murugan Sundaram", "9840123456", "Madurai, Tamil Nadu", 1500.0, "MDU-BAN-EXP-2026-02", "Compliant"),
        (2, 2, "Selvam Ramanathan", "9840223344", "Tiruchirappalli, Tamil Nadu", 2000.0, "TNJ-RICE-EXP-2026-05", "Compliant"),
        (3, 5, "Kailash Shinde", "9822334455", "Nashik, Maharashtra", 2500.0, "NSK-ONION-EXP-2026-11", "Compliant")
    ]
    cursor.executemany(
        'INSERT INTO fpo_export_contributions (lot_id, farmer_id, farmer_name, farmer_phone, village_district, quantity_kg, batch_trace_id, pesticide_tested_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        default_contributions
    )

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    seed_db()
    print("Database reseeded successfully with kg units, diverse farmers, Trichy, and zero duplicates!")
