from database import get_db_connection

def get_mandi_prices(crop=None, state=None, category=None, search=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM mandi_prices WHERE 1=1"
    params = []
    
    if crop:
        query += " AND LOWER(crop_name) LIKE ?"
        params.append(f"%{crop.lower()}%")
        
    if state:
        query += " AND LOWER(state) = ?"
        params.append(state.lower())
        
    if category:
        query += " AND LOWER(category) = ?"
        params.append(category.lower())
        
    if search:
        query += " AND (LOWER(crop_name) LIKE ? OR LOWER(market_name) LIKE ? OR LOWER(district) LIKE ?)"
        term = f"%{search.lower()}%"
        params.extend([term, term, term])
        
    query += " ORDER BY modal_price DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    results = [dict(r) for r in rows]
    
    # Calculate stats
    total_markets = len(results)
    top_gainers = [r for r in results if r["change_pct"] > 0]
    top_gainers.sort(key=lambda x: x["change_pct"], reverse=True)
    
    conn.close()
    return {
        "count": total_markets,
        "prices": results,
        "top_gainer": top_gainers[0] if top_gainers else None,
        "date_updated": "2026-04-14 (Real-Time Mandi Ticker)"
    }

def get_unique_filters():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT DISTINCT state FROM mandi_prices ORDER BY state ASC")
    states = [r[0] for r in cursor.fetchall()]
    
    cursor.execute("SELECT DISTINCT category FROM mandi_prices ORDER BY category ASC")
    categories = [r[0] for r in cursor.fetchall()]
    
    cursor.execute("SELECT DISTINCT crop_name FROM mandi_prices ORDER BY crop_name ASC")
    crops = [r[0] for r in cursor.fetchall()]
    
    conn.close()
    return {
        "states": states,
        "categories": categories,
        "crops": crops
    }
