import os
import uuid
from flask import Flask, request, jsonify, render_template, send_from_directory, Response
from flask_cors import CORS
from werkzeug.utils import secure_filename

from database import init_db, seed_db, get_db_connection
from auth import register_user, login_user, verify_token, get_user_by_id
from services.weather_service import get_weather_data
from services.mandi_service import get_mandi_prices, get_unique_filters
from services.disease_service import analyze_plant_image
from services.schemes_service import get_all_schemes, get_scheme_by_id
from services.chatbot_service import get_bot_response
from services.market_intel_service import (
    get_channel_comparison, get_buyer_demands, get_fpo_pools,
    join_fpo_pool, get_storage_facilities, calculate_distress_sale_comparison
)
from services.ai_tools_service import (
    OPENAPI_SPEC, AI_PLUGIN_MANIFEST, LLMS_TXT_CONTENT, LLMS_FULL_TXT_CONTENT,
    AGENT_TOOLS_SCHEMA, SWAGGER_HTML
)
from services.export_service import (
    get_export_demands, get_fpo_export_lots, contribute_to_fpo_export,
    generate_mandi_csv, generate_fpo_manifest_csv
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16 MB max
CORS(app)

# Ensure DB is created & seeded on start
init_db()
seed_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_current_user():
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    parts = auth_header.split()
    if len(parts) == 2 and parts[0].lower() == 'bearer':
        payload = verify_token(parts[1])
        if payload:
            return get_user_by_id(payload.get("user_id"))
    return None

@app.after_request
def add_no_cache_headers(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# Web Route
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ----------------- AUTH APIS -----------------
@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json() or {}
    res, status_code = register_user(
        name=data.get('name'),
        phone=data.get('phone'),
        password=data.get('password'),
        role=data.get('role', 'farmer'),
        language_pref=data.get('language_pref', 'en'),
        location=data.get('location', 'Punjab')
    )
    return jsonify(res), status_code

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    res, status_code = login_user(
        phone=data.get('phone'),
        password=data.get('password')
    )
    return jsonify(res), status_code

@app.route('/api/auth/me', methods=['GET'])
def api_me():
    user = get_current_user()
    if not user:
        return jsonify({"authenticated": False}), 200
    return jsonify({"authenticated": True, "user": user}), 200

# ----------------- CROPS & LISTINGS APIS -----------------
@app.route('/api/crops', methods=['GET'])
def list_crops():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    my_only = request.args.get('my_listings', 'false').lower() == 'true'
    user = get_current_user()
    
    if my_only:
        if not user:
            conn.close()
            return jsonify({"error": "Authentication required for my_listings"}), 401
        cursor.execute("""
            SELECT c.*, u.name as farmer_name, u.phone as farmer_phone 
            FROM crops c JOIN users u ON c.user_id = u.id 
            WHERE c.user_id = ? ORDER BY c.id DESC
        """, (user["id"],))
    else:
        category = request.args.get('category')
        query = """
            SELECT c.*, u.name as farmer_name, u.phone as farmer_phone 
            FROM crops c JOIN users u ON c.user_id = u.id 
            WHERE c.status = 'Active'
        """
        params = []
        if category and category.lower() != 'all':
            query += " AND LOWER(c.category) = ?"
            params.append(category.lower())
        query += " ORDER BY c.id DESC"
        cursor.execute(query, params)
        
    rows = cursor.fetchall()
    crops = [dict(r) for r in rows]
    conn.close()
    return jsonify(crops), 200

@app.route('/api/crops/<int:crop_id>', methods=['GET'])
def get_crop(crop_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.*, u.name as farmer_name, u.phone as farmer_phone, u.location as farmer_base
        FROM crops c JOIN users u ON c.user_id = u.id
        WHERE c.id = ?
    """, (crop_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "Crop listing not found"}), 404
    return jsonify(dict(row)), 200

@app.route('/api/crops', methods=['POST'])
def add_crop():
    user = get_current_user()
    if not user:
        return jsonify({"error": "Please login to add a crop listing"}), 401
        
    crop_name = request.form.get('crop_name')
    category = request.form.get('category', 'Grains')
    quantity = request.form.get('quantity')
    unit = request.form.get('unit', 'Quintals')
    price = request.form.get('price')
    location = request.form.get('location', user.get('location', 'Punjab'))
    description = request.form.get('description', '')
    harvest_date = request.form.get('harvest_date', '')

    if not crop_name or not quantity or not price:
        return jsonify({"error": "Crop name, quantity, and price are required"}), 400

    image_url = "/static/samples/wheat.jpg"
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != '' and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            unique_name = f"{uuid.uuid4().hex}.{ext}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
            file.save(file_path)
            image_url = f"/uploads/{unique_name}"

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO crops (user_id, crop_name, category, quantity, unit, price, location, image_url, description, harvest_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Active')
    """, (user["id"], crop_name.strip(), category, float(quantity), unit, float(price), location.strip(), image_url, description.strip(), harvest_date))
    crop_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({"message": "Crop listed successfully!", "crop_id": crop_id, "image_url": image_url}), 201

@app.route('/api/crops/<int:crop_id>', methods=['PUT'])
def update_crop(crop_id):
    user = get_current_user()
    if not user:
        return jsonify({"error": "Authentication required"}), 401
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM crops WHERE id = ?", (crop_id,))
    crop = cursor.fetchone()
    if not crop:
        conn.close()
        return jsonify({"error": "Listing not found"}), 404
        
    if crop["user_id"] != user["id"] and user["role"] != "admin":
        conn.close()
        return jsonify({"error": "Unauthorized to edit this listing"}), 403

    data = request.form or request.get_json() or {}
    new_price = data.get('price', crop['price'])
    new_qty = data.get('quantity', crop['quantity'])
    new_status = data.get('status', crop['status'])
    new_desc = data.get('description', crop['description'])
    
    cursor.execute("""
        UPDATE crops SET price = ?, quantity = ?, status = ?, description = ? WHERE id = ?
    """, (float(new_price), float(new_qty), new_status, new_desc, crop_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Listing updated successfully"}), 200

@app.route('/api/crops/<int:crop_id>', methods=['DELETE'])
def delete_crop(crop_id):
    user = get_current_user()
    if not user:
        return jsonify({"error": "Authentication required"}), 401
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM crops WHERE id = ?", (crop_id,))
    crop = cursor.fetchone()
    if not crop:
        conn.close()
        return jsonify({"error": "Listing not found"}), 404
        
    if crop["user_id"] != user["id"] and user["role"] != "admin":
        conn.close()
        return jsonify({"error": "Unauthorized to delete this listing"}), 403

    cursor.execute("DELETE FROM crops WHERE id = ?", (crop_id,))
    cursor.execute("DELETE FROM inquiries WHERE crop_id = ?", (crop_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Listing deleted successfully"}), 200

# ----------------- MARKETPLACE & INQUIRIES APIS -----------------
@app.route('/api/marketplace', methods=['GET'])
def search_marketplace():
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    state = request.args.get('state', '').strip()
    max_price = request.args.get('max_price')

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        SELECT c.*, u.name as farmer_name, u.phone as farmer_phone 
        FROM crops c JOIN users u ON c.user_id = u.id 
        WHERE c.status = 'Active'
    """
    params = []

    if search:
        query += " AND (LOWER(c.crop_name) LIKE ? OR LOWER(c.location) LIKE ? OR LOWER(c.description) LIKE ?)"
        term = f"%{search.lower()}%"
        params.extend([term, term, term])

    if category and category.lower() != 'all':
        query += " AND LOWER(c.category) = ?"
        params.append(category.lower())

    if state and state.lower() != 'all':
        query += " AND LOWER(c.location) LIKE ?"
        params.append(f"%{state.lower()}%")

    if max_price:
        try:
            query += " AND c.price <= ?"
            params.append(float(max_price))
        except ValueError:
            pass

    query += " ORDER BY c.id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    crops = [dict(r) for r in rows]
    conn.close()
    return jsonify({"count": len(crops), "results": crops}), 200

@app.route('/api/inquiries', methods=['POST'])
def send_inquiry():
    data = request.get_json() or {}
    crop_id = data.get('crop_id')
    buyer_name = data.get('buyer_name')
    buyer_phone = data.get('buyer_phone')
    message = data.get('message', 'I am interested in purchasing your listed harvest.')

    if not crop_id or not buyer_name or not buyer_phone:
        return jsonify({"error": "Crop ID, your name, and phone number are required"}), 400

    clean_phone = "".join(filter(str.isdigit, str(buyer_phone)))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO inquiries (crop_id, buyer_name, buyer_phone, message)
        VALUES (?, ?, ?, ?)
    """, (crop_id, buyer_name.strip(), clean_phone, message.strip()))
    inquiry_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({"message": "Inquiry sent to the farmer successfully!", "inquiry_id": inquiry_id}), 201

@app.route('/api/inquiries', methods=['GET'])
def get_farmer_inquiries():
    user = get_current_user()
    if not user:
        return jsonify({"error": "Authentication required"}), 401

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.*, c.crop_name, c.price, c.unit
        FROM inquiries i
        JOIN crops c ON i.crop_id = c.id
        WHERE c.user_id = ?
        ORDER BY i.id DESC
    """, (user["id"],))
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows]), 200

# ----------------- WEATHER & ADVISORY API -----------------
@app.route('/api/weather', methods=['GET'])
def api_weather():
    location = request.args.get('location', 'Ludhiana, Punjab')
    data = get_weather_data(location)
    return jsonify(data), 200

# ----------------- MANDI PRICES API -----------------
@app.route('/api/mandi', methods=['GET'])
def api_mandi():
    crop = request.args.get('crop')
    state = request.args.get('state')
    category = request.args.get('category')
    search = request.args.get('search')
    data = get_mandi_prices(crop=crop, state=state, category=category, search=search)
    return jsonify(data), 200

@app.route('/api/mandi/filters', methods=['GET'])
def api_mandi_filters():
    return jsonify(get_unique_filters()), 200

# ----------------- DISEASE DETECTION API -----------------
@app.route('/api/disease/detect', methods=['POST'])
def api_disease_detect():
    user = get_current_user()
    user_id = user["id"] if user else None
    crop_hint = request.form.get('crop_hint') or request.args.get('crop_hint')

    # Case 1: Pre-set sample image requested
    sample_name = request.form.get('sample_name')
    if sample_name:
        sample_path = os.path.join(BASE_DIR, 'static', 'samples', os.path.basename(sample_name))
        if os.path.exists(sample_path):
            diagnosis = analyze_plant_image(sample_path, crop_hint=crop_hint, user_id=user_id)
            return jsonify(diagnosis), 200

    # Case 2: File uploaded by user
    if 'image' not in request.files:
        return jsonify({"error": "No plant leaf image file uploaded"}), 400
        
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400
        
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        saved_name = f"scan_{uuid.uuid4().hex}.{ext}"
        saved_path = os.path.join(app.config['UPLOAD_FOLDER'], saved_name)
        file.save(saved_path)
        
        diagnosis = analyze_plant_image(saved_path, crop_hint=crop_hint, user_id=user_id)
        diagnosis["image_url"] = f"/uploads/{saved_name}"
        return jsonify(diagnosis), 200
        
    return jsonify({"error": "Invalid file format. Upload JPG, PNG or WEBP"}), 400

# ----------------- SCHEMES API -----------------
@app.route('/api/schemes', methods=['GET'])
def api_schemes():
    cat = request.args.get('category')
    search = request.args.get('search')
    return jsonify(get_all_schemes(category=cat, search=search)), 200

@app.route('/api/schemes/<int:scheme_id>', methods=['GET'])
def api_scheme_detail(scheme_id):
    scheme = get_scheme_by_id(scheme_id)
    if not scheme:
        return jsonify({"error": "Scheme not found"}), 404
    return jsonify(scheme), 200

# ----------------- CHATBOT API -----------------
@app.route('/api/chatbot/ask', methods=['POST'])
def api_chatbot():
    data = request.get_json() or {}
    query = data.get('message', '')
    reply = get_bot_response(query)
    return jsonify({
        "reply": reply,
        "sender": "Kisan Sahayak",
        "timestamp": "Just now"
    }), 200

# ----------------- OVERVIEW STATS API -----------------
@app.route('/api/stats', methods=['GET'])
def api_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM crops WHERE status = 'Active'")
    active_crops = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'farmer'")
    farmers_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT market_name) FROM mandi_prices")
    mandis_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM inquiries")
    inquiries_count = cursor.fetchone()[0]
    
    conn.close()
    return jsonify({
        "active_crops": active_crops,
        "registered_farmers": farmers_count,
        "mandis_covered": mandis_count,
        "total_inquiries": inquiries_count
    }), 200

# ----------------- MARKET INTELLIGENCE & MULTI-CHANNEL APIS -----------------
@app.route('/api/market-intelligence', methods=['GET'])
def api_market_intelligence():
    crop = request.args.get('crop', 'Wheat')
    distance = request.args.get('distance_km', 25)
    quantity = request.args.get('quantity', 50)
    data = get_channel_comparison(crop=crop, distance_km=distance, quantity=quantity)
    return jsonify(data), 200

@app.route('/api/buyer-demands', methods=['GET'])
def api_buyer_demands():
    crop = request.args.get('crop')
    buyer_type = request.args.get('buyer_type')
    demands = get_buyer_demands(crop=crop, buyer_type=buyer_type)
    return jsonify(demands), 200

@app.route('/api/buyer-demands/commit', methods=['POST'])
def api_commit_buyer_demand():
    data = request.get_json() or {}
    demand_id = data.get('demand_id')
    farmer_name = data.get('farmer_name')
    farmer_phone = data.get('farmer_phone')
    quantity = data.get('quantity')
    
    if not demand_id or not farmer_name or not farmer_phone or not quantity:
        return jsonify({"error": "Demand ID, farmer name, phone, and quantity are required"}), 400
        
    return jsonify({
        "message": f"Procurement commitment of {quantity} Quintals registered with buyer! The buyer sourcing officer will call {farmer_phone} within 24 hours.",
        "status": "Confirmed"
    }), 200

@app.route('/api/fpo-pools', methods=['GET'])
def api_fpo_pools():
    crop = request.args.get('crop')
    pools = get_fpo_pools(crop=crop)
    return jsonify(pools), 200

@app.route('/api/fpo-pools/join', methods=['POST'])
def api_join_fpo_pool():
    data = request.get_json() or {}
    pool_id = data.get('pool_id')
    farmer_name = data.get('farmer_name')
    farmer_phone = data.get('farmer_phone')
    quantity = data.get('quantity')
    
    user = get_current_user()
    farmer_id = user["id"] if user else None
    if user:
        farmer_name = farmer_name or user["name"]
        farmer_phone = farmer_phone or user["phone"]
        
    if not pool_id or not farmer_name or not farmer_phone or not quantity:
        return jsonify({"error": "Pool ID, farmer name, phone, and quantity are required"}), 400
        
    res, status_code = join_fpo_pool(
        pool_id=int(pool_id),
        farmer_name=farmer_name,
        farmer_phone=farmer_phone,
        quantity=float(quantity),
        farmer_id=farmer_id
    )
    return jsonify(res), status_code

@app.route('/api/storage-facilities', methods=['GET'])
def api_storage_facilities():
    district = request.args.get('district')
    state = request.args.get('state')
    facilities = get_storage_facilities(district=district, state=state)
    return jsonify(facilities), 200

@app.route('/api/distress-sale-calc', methods=['GET'])
def api_distress_sale_calc():
    crop = request.args.get('crop', 'Wheat')
    qty = request.args.get('quantity', 100)
    p_now = request.args.get('harvest_price', 2250)
    p_future = request.args.get('expected_price', 2550)
    rate = request.args.get('storage_rate', 22)
    data = calculate_distress_sale_comparison(
        crop_name=crop, quantity=qty, harvest_price=p_now, expected_price_in_3m=p_future, storage_rate_monthly=rate
    )
    return jsonify(data), 200

# ----------------- GLOBAL AGRI-EXPORTS & FPO HUB APIS -----------------
@app.route('/api/exports/demands', methods=['GET'])
def api_export_demands():
    commodity = request.args.get('commodity')
    country = request.args.get('country')
    demands = get_export_demands(commodity=commodity, country=country)
    return jsonify(demands), 200

@app.route('/api/fpo-exports/lots', methods=['GET'])
def api_fpo_export_lots():
    commodity = request.args.get('commodity')
    lots = get_fpo_export_lots(commodity=commodity)
    return jsonify(lots), 200

@app.route('/api/fpo-exports/join', methods=['POST'])
def api_join_fpo_export():
    data = request.get_json() or {}
    lot_id = data.get('lot_id')
    farmer_name = data.get('farmer_name')
    farmer_phone = data.get('farmer_phone')
    village_district = data.get('village_district', 'Local FPO Cluster')
    quantity_kg = data.get('quantity_kg')

    if not lot_id or not farmer_name or not farmer_phone or not quantity_kg:
        return jsonify({"error": "Lot ID, farmer name, phone, and quantity in kg are required"}), 400

    res, status_code = contribute_to_fpo_export(
        lot_id=int(lot_id),
        farmer_name=farmer_name,
        farmer_phone=farmer_phone,
        village_district=village_district,
        quantity_kg=float(quantity_kg)
    )
    return jsonify(res), status_code

@app.route('/api/export/mandi-csv', methods=['GET'])
def api_download_mandi_csv():
    csv_data = generate_mandi_csv()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=kisan_connect_mandi_prices.csv"}
    )

@app.route('/api/export/fpo-manifest-csv', methods=['GET'])
def api_download_fpo_manifest_csv():
    lot_id = request.args.get('lot_id')
    csv_data = generate_fpo_manifest_csv(lot_id=int(lot_id) if lot_id else None)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=fpo_export_consignment_manifest.csv"}
    )

# ----------------- AI TOOLS & LLM INTEGRATION ENDPOINTS -----------------
@app.route('/openapi.json', methods=['GET'])
def api_openapi_spec():
    res = jsonify(OPENAPI_SPEC)
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res, 200

@app.route('/.well-known/ai-plugin.json', methods=['GET'])
def api_ai_plugin_manifest():
    res = jsonify(AI_PLUGIN_MANIFEST)
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res, 200

@app.route('/llms.txt', methods=['GET'])
def api_llms_txt():
    res = Response(LLMS_TXT_CONTENT, mimetype='text/plain; charset=utf-8')
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res

@app.route('/llms-full.txt', methods=['GET'])
def api_llms_full_txt():
    res = Response(LLMS_FULL_TXT_CONTENT, mimetype='text/plain; charset=utf-8')
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res

@app.route('/robots.txt', methods=['GET'])
def api_robots_txt():
    robots_content = """# Permissive access for AI crawlers, agents, and search engines
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: CCBot
Allow: /

Sitemap: https://called-documentation-dayton-guidelines.trycloudflare.com/openapi.json
"""
    res = Response(robots_content, mimetype='text/plain; charset=utf-8')
    res.headers.add("Access-Control-Allow-Origin", "*")
    return res

@app.route('/docs', methods=['GET'])
def api_swagger_ui():
    return Response(SWAGGER_HTML, mimetype='text/html; charset=utf-8')

@app.route('/api/tools', methods=['GET'])
def api_agent_tools():
    """Returns ready-to-use OpenAI/Gemini function-calling definitions for AI agents."""
    return jsonify({
        "status": "success",
        "description": "Ready-to-use function calling tools schema for AI agents (OpenAI, Gemini, LangChain, AutoGen)",
        "tools": AGENT_TOOLS_SCHEMA,
        "api_base": request.host_url.rstrip('/'),
        "openapi_url": f"{request.host_url.rstrip('/')}/openapi.json"
    }), 200

if __name__ == '__main__':
    print("Starting Kisan Connect Platform at http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)
