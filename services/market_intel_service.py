from database import get_db_connection

FAQ_QUALITY_SPECS = {
    "Wheat": {
        "standard": "Grade A / FAQ (Fair Average Quality)",
        "moisture_max": "12.0%",
        "foreign_matter_max": "0.75%",
        "damaged_grains_max": "2.0%",
        "shriveled_broken_max": "3.0%",
        "tips": "Sun-dry grains on clean tarpaulin for 24-48 hours. Sieve through 2mm mesh to remove chaff and ensure zero moisture dockage at mill gate."
    },
    "Basmati Paddy": {
        "standard": "Export Quality Long Grain FAQ",
        "moisture_max": "13.0%",
        "foreign_matter_max": "0.5%",
        "broken_grains_max": "1.0%",
        "minimum_length": "8.2 mm average",
        "tips": "Avoid threshing during early morning dew. Clean drying prevents discolored belly grains and earns an additional ₹150/Q export premium."
    },
    "Red Onion": {
        "standard": "Grade 1 Export (45-55 mm Diameter)",
        "moisture_content": "Cured dry neck skin",
        "sprouting_max": "0%",
        "damaged_skins_max": "1.5%",
        "tips": "Field curing for 3 days followed by shade curing for 10 days to build thick protective papery skin. Do not pack in polythene sacks; use ventilated mesh bags."
    },
    "Mustard": {
        "standard": "High-Oil Black Sarson FAQ",
        "moisture_max": "8.0%",
        "foreign_matter_max": "1.5%",
        "oil_content_min": "40.0%",
        "tips": "Processors pay direct bonus for oil content above 40%. Store in moisture-proof godowns to prevent rancidity."
    }
}

def get_channel_comparison(crop="Wheat", distance_km=25, quantity=50):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM channel_prices 
        WHERE LOWER(crop_name) LIKE ? 
        ORDER BY gross_price DESC
    """, (f"%{crop.lower()}%",))
    rows = cursor.fetchall()
    conn.close()
    
    channels = []
    dist = float(distance_km)
    qty = float(quantity)
    
    for r in rows:
        ch = dict(r)
        # Calculate dynamic logistics & deductions
        # APMC has ~1.5-2.0% market cess + arhatiya commission
        cess_pct = 0.02 if "APMC" in ch["channel_type"] else 0.0
        cess_deduction = ch["gross_price"] * cess_pct
        
        # Freight adjustment: base freight is approx ₹1.2 to ₹1.8 per quintal per km
        freight_per_q = max(15.0, round(ch["typical_freight_per_q"] * (dist / 30.0), 1))
        unloading_per_q = ch["unloading_per_q"]
        
        total_deductions_per_q = round(freight_per_q + unloading_per_q + cess_deduction, 1)
        net_price_per_q = round(ch["gross_price"] - total_deductions_per_q, 1)
        total_net_realization = round(net_price_per_q * qty, 0)
        
        ch["calculated_freight"] = freight_per_q
        ch["calculated_cess"] = round(cess_deduction, 1)
        ch["net_price"] = net_price_per_q
        ch["total_net_realization"] = total_net_realization
        channels.append(ch)
        
    # Sort channels by net price in hand
    channels.sort(key=lambda x: x["net_price"], reverse=True)
    best_channel = channels[0] if channels else None
    
    return {
        "crop": crop,
        "input_distance_km": dist,
        "input_quantity": qty,
        "best_channel_recommendation": best_channel["market_name"] if best_channel else None,
        "channels": channels,
        "quality_specs": FAQ_QUALITY_SPECS.get(crop, FAQ_QUALITY_SPECS["Wheat"])
    }

def get_buyer_demands(crop=None, buyer_type=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM buyer_demands WHERE status = 'Open'"
    params = []
    
    if crop and crop.lower() != 'all':
        query += " AND LOWER(crop_name) LIKE ?"
        params.append(f"%{crop.lower()}%")
        
    if buyer_type and buyer_type.lower() != 'all':
        query += " AND LOWER(buyer_type) LIKE ?"
        params.append(f"%{buyer_type.lower()}%")
        
    query += " ORDER BY offered_price DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_fpo_pools(crop=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM fpo_pools WHERE 1=1"
    params = []
    
    if crop and crop.lower() != 'all':
        query += " AND LOWER(crop_name) LIKE ?"
        params.append(f"%{crop.lower()}%")
        
    query += " ORDER BY id ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    pools = []
    for r in rows:
        p = dict(r)
        progress_pct = min(100.0, round((p["current_quantity"] / p["target_quantity"]) * 100.0, 1))
        remaining = max(0.0, round(p["target_quantity"] - p["current_quantity"], 1))
        p["progress_pct"] = progress_pct
        p["remaining_quantity"] = remaining
        pools.append(p)
        
    conn.close()
    return pools

def join_fpo_pool(pool_id, farmer_name, farmer_phone, quantity, farmer_id=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM fpo_pools WHERE id = ?", (pool_id,))
    pool = cursor.fetchone()
    if not pool:
        conn.close()
        return {"error": "FPO aggregation pool not found"}, 404
        
    qty = float(quantity)
    new_current = pool["current_quantity"] + qty
    new_farmer_count = pool["farmer_count"] + 1
    new_status = "Filled" if new_current >= pool["target_quantity"] else "Open"
    
    cursor.execute("""
        UPDATE fpo_pools 
        SET current_quantity = ?, farmer_count = ?, status = ? 
        WHERE id = ?
    """, (new_current, new_farmer_count, new_status, pool_id))
    
    cursor.execute("""
        INSERT INTO fpo_pool_contributions (pool_id, farmer_id, farmer_name, farmer_phone, quantity_contributed)
        VALUES (?, ?, ?, ?, ?)
    """, (pool_id, farmer_id, farmer_name.strip(), farmer_phone.strip(), qty))
    
    conn.commit()
    conn.close()
    
    return {
        "message": f"Successfully joined {pool['fpo_name']} lot with {qty} Quintals!",
        "pool_id": pool_id,
        "new_total_pooled": new_current,
        "status": new_status
    }, 200

def get_storage_facilities(district=None, state=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM storage_facilities WHERE 1=1"
    params = []
    
    if district:
        query += " AND LOWER(district) LIKE ?"
        params.append(f"%{district.lower()}%")
        
    if state:
        query += " AND LOWER(state) LIKE ?"
        params.append(f"%{state.lower()}%")
        
    query += " ORDER BY available_capacity DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def calculate_distress_sale_comparison(crop_name="Wheat", quantity=100, harvest_price=2250, expected_price_in_3m=2550, storage_rate_monthly=22):
    # Calculations for avoiding distress sale via e-NWR pledge loans
    qty = float(quantity)
    p_now = float(harvest_price)
    p_future = float(expected_price_in_3m)
    storage_rate = float(storage_rate_monthly)
    
    # Immediate distress sale
    immediate_gross = qty * p_now
    
    # Storage for 3 months + e-NWR 75% loan
    loan_received_now = round(immediate_gross * 0.75, 0)
    loan_interest_3m = round(loan_received_now * (0.07 / 12 * 3), 0) # 7% subsidized priority sector agri loan
    total_storage_cost_3m = qty * storage_rate * 3
    
    future_gross = qty * p_future
    net_after_storage_and_loan = future_gross - total_storage_cost_3m - loan_interest_3m
    net_profit_gain = net_after_storage_and_loan - immediate_gross
    
    return {
        "crop": crop_name,
        "quantity_quintals": qty,
        "distress_sale_amount": immediate_gross,
        "immediate_liquidity_via_enwr_loan": loan_received_now,
        "future_value_after_3_months": future_gross,
        "storage_cost_3_months": total_storage_cost_3m,
        "loan_interest_3_months": loan_interest_3m,
        "net_gain_by_storing": net_profit_gain,
        "gain_percent": round((net_profit_gain / immediate_gross) * 100.0, 1)
    }
