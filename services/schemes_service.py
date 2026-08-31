from database import get_db_connection

def get_all_schemes(category=None, search=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM schemes WHERE 1=1"
    params = []
    
    if category and category.lower() != "all":
        query += " AND LOWER(category) = ?"
        params.append(category.lower())
        
    if search:
        query += " AND (LOWER(title) LIKE ? OR LOWER(description) LIKE ? OR LOWER(benefits) LIKE ?)"
        term = f"%{search.lower()}%"
        params.extend([term, term, term])
        
    query += " ORDER BY id ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    conn.close()
    return [dict(r) for r in rows]

def get_scheme_by_id(scheme_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM schemes WHERE id = ?", (scheme_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None
