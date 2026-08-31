import csv
import io
from database import get_db_connection

def get_export_demands(commodity=None, country=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM export_demands WHERE 1=1"
    params = []
    
    if commodity and commodity.lower() != 'all':
        query += " AND LOWER(commodity) LIKE ?"
        params.append(f"%{commodity.lower()}%")
        
    if country and country.lower() != 'all':
        query += " AND LOWER(country) LIKE ?"
        params.append(f"%{country.lower()}%")
        
    query += " ORDER BY price_usd_per_mt DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_fpo_export_lots(commodity=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM fpo_export_lots WHERE 1=1"
    params = []
    
    if commodity and commodity.lower() != 'all':
        query += " AND LOWER(commodity) LIKE ?"
        params.append(f"%{commodity.lower()}%")
        
    query += " ORDER BY id ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    lots = []
    for r in rows:
        lot = dict(r)
        # Calculate container filled percentage
        pct = round((lot["current_tonnage"] / lot["target_container_mt"]) * 100.0, 1)
        lot["fill_percentage"] = min(100.0, pct)
        # Calculate farmer premium vs domestic APMC mandi
        premium = round(((lot["export_price_per_kg"] - lot["mandi_domestic_price_per_kg"]) / lot["mandi_domestic_price_per_kg"]) * 100.0, 1)
        lot["export_premium_pct"] = premium
        lots.append(lot)
        
    conn.close()
    return lots

def contribute_to_fpo_export(lot_id, farmer_name, farmer_phone, village_district, quantity_kg):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM fpo_export_lots WHERE id = ?", (lot_id,))
    lot = cursor.fetchone()
    if not lot:
        conn.close()
        return {"error": "Export lot not found"}, 404
        
    qty_mt = round(float(quantity_kg) / 1000.0, 3) # Convert kg to Metric Tons
    new_tonnage = round(lot["current_tonnage"] + qty_mt, 2)
    new_farmers = lot["participating_farmers"] + 1
    
    status = lot["status"]
    if new_tonnage >= lot["target_container_mt"]:
        status = "FCL Container Full - Customs Clearance"
        
    batch_trace = f"EXP-{lot['commodity'][:3].upper()}-{lot_id:02d}-{new_farmers:03d}"
    
    cursor.execute("""
        UPDATE fpo_export_lots
        SET current_tonnage = ?, participating_farmers = ?, status = ?
        WHERE id = ?
    """, (new_tonnage, new_farmers, status, lot_id))
    
    cursor.execute("""
        INSERT INTO fpo_export_contributions (lot_id, farmer_name, farmer_phone, village_district, quantity_kg, batch_trace_id, pesticide_tested_status)
        VALUES (?, ?, ?, ?, ?, ?, 'Compliant')
    """, (lot_id, farmer_name.strip(), farmer_phone.strip(), village_district.strip(), float(quantity_kg), batch_trace))
    
    conn.commit()
    conn.close()
    
    return {
        "message": f"Successfully committed {quantity_kg} kg to {lot['fpo_name']} ({lot['export_destination']})!",
        "batch_trace_id": batch_trace,
        "new_tonnage": new_tonnage,
        "container_capacity": lot["target_container_mt"],
        "projected_payout_inr": round(float(quantity_kg) * lot["export_price_per_kg"], 2),
        "status": status
    }, 200

# ----------------- CSV DATA EXPORT STREAMS -----------------
def generate_mandi_csv():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM mandi_prices ORDER BY state, market_name, crop_name")
    rows = cursor.fetchall()
    conn.close()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Commodity", "Category", "State", "District", "APMC Market",
        "Min Price (Rs/Q)", "Max Price (Rs/Q)", "Modal Price (Rs/Q)",
        "Modal Price (Rs/kg)", "Daily Trend (%)", "Price Date"
    ])
    
    for r in rows:
        writer.writerow([
            r["crop_name"], r["category"], r["state"], r["district"], r["market_name"],
            r["min_price"], r["max_price"], r["modal_price"],
            round(r["modal_price"] / 100.0, 2),
            f"+{r['change_pct']}%" if r["change_pct"] >= 0 else f"{r['change_pct']}%",
            r["date_str"]
        ])
        
    return output.getvalue()

def generate_fpo_manifest_csv(lot_id=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if lot_id:
        cursor.execute("""
            SELECT c.*, l.fpo_name, l.commodity, l.variety, l.export_destination, l.departure_port, l.inspection_agency, l.export_price_per_kg
            FROM fpo_export_contributions c
            JOIN fpo_export_lots l ON c.lot_id = l.id
            WHERE c.lot_id = ?
            ORDER BY c.id DESC
        """, (lot_id,))
    else:
        cursor.execute("""
            SELECT c.*, l.fpo_name, l.commodity, l.variety, l.export_destination, l.departure_port, l.inspection_agency, l.export_price_per_kg
            FROM fpo_export_contributions c
            JOIN fpo_export_lots l ON c.lot_id = l.id
            ORDER BY c.id DESC
        """)
        
    rows = cursor.fetchall()
    conn.close()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Batch Trace ID", "FPO Name", "Export Destination", "Departure Port",
        "Commodity", "Variety", "Farmer Name", "Farmer Phone", "Village / District",
        "Contributed Quantity (kg)", "Export Rate (Rs/kg)", "Total Realization (Rs)",
        "APEDA Pesticide Residue Status", "Pledge Date"
    ])
    
    for r in rows:
        total_val = round(r["quantity_kg"] * r["export_price_per_kg"], 2)
        writer.writerow([
            r["batch_trace_id"], r["fpo_name"], r["export_destination"], r["departure_port"],
            r["commodity"], r["variety"], r["farmer_name"], r["farmer_phone"], r["village_district"],
            r["quantity_kg"], r["export_price_per_kg"], total_val,
            r["pesticide_tested_status"], r["date_pledged"]
        ])
        
    return output.getvalue()
