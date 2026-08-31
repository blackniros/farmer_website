import hmac
import hashlib
import time
import json
import base64
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection

SECRET_KEY = "kisan-connect-secure-portal-key-2026"

def generate_token(user_id, role):
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": int(time.time()) + 86400 * 7 # 7 days validity
    }
    payload_bytes = json.dumps(payload).encode('utf-8')
    b64_payload = base64.urlsafe_b64encode(payload_bytes).decode('utf-8')
    signature = hmac.new(SECRET_KEY.encode('utf-8'), b64_payload.encode('utf-8'), hashlib.sha256).hexdigest()
    return f"{b64_payload}.{signature}"

def verify_token(token_str):
    if not token_str or "." not in token_str:
        return None
    try:
        b64_payload, signature = token_str.split(".", 1)
        expected_sig = hmac.new(SECRET_KEY.encode('utf-8'), b64_payload.encode('utf-8'), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected_sig):
            return None
        payload = json.loads(base64.urlsafe_b64decode(b64_payload.encode('utf-8')).decode('utf-8'))
        if payload.get("exp", 0) < time.time():
            return None
        return payload
    except Exception:
        return None

def register_user(name, phone, password, role="farmer", language_pref="en", location="Punjab"):
    if not name or not phone or not password:
        return {"error": "Name, phone number, and password are required."}, 400
    
    clean_phone = "".join(filter(str.isdigit, phone))
    if len(clean_phone) < 10:
        return {"error": "Please enter a valid 10-digit phone number."}, 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE phone = ?", (clean_phone,))
    if cursor.fetchone():
        conn.close()
        return {"error": "A user with this phone number is already registered."}, 409
    
    password_hash = generate_password_hash(password)
    cursor.execute(
        "INSERT INTO users (name, phone, password_hash, role, language_pref, location) VALUES (?, ?, ?, ?, ?, ?)",
        (name.strip(), clean_phone, password_hash, role, language_pref, location.strip())
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    token = generate_token(user_id, role)
    return {
        "message": "User registered successfully",
        "token": token,
        "user": {
            "id": user_id,
            "name": name.strip(),
            "phone": clean_phone,
            "role": role,
            "language_pref": language_pref,
            "location": location.strip()
        }
    }, 201

def login_user(phone, password):
    if not phone or not password:
        return {"error": "Phone number and password are required."}, 400
    
    clean_phone = "".join(filter(str.isdigit, phone))
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE phone = ?", (clean_phone,))
    user = cursor.fetchone()
    conn.close()
    
    if not user or not check_password_hash(user["password_hash"], password):
        return {"error": "Invalid phone number or password."}, 401
    
    token = generate_token(user["id"], user["role"])
    return {
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "phone": user["phone"],
            "role": user["role"],
            "language_pref": user["language_pref"],
            "location": user["location"]
        }
    }, 200

def get_user_by_id(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, phone, role, language_pref, location, created_at FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None
