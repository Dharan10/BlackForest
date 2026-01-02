from flask import Blueprint, jsonify, request
import jwt
import datetime
from blackforest.models import User
import hashlib

api_bp = Blueprint('api', __name__, url_prefix='/api')

# VULNERABLE: JWT Vulnerabilities
# Weak secret key
JWT_SECRET = "secret" 

@api_bp.route('/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # Simple auth check (reusing weak MD5 from auth bp logic conceptually)
    user = User.query.filter_by(username=username).first()
    if user and user.password_hash == hashlib.md5(password.encode()).hexdigest():
        # VULNERABLE: JWT - No expiration
        payload = {
            'user_id': user.id,
            'role': user.role
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm='HS256')
        return jsonify({'token': token})
        
    return jsonify({'error': 'Invalid credentials'}), 401

@api_bp.route('/data', methods=['GET'])
def get_data():
    token = request.headers.get('Authorization')
    
    # If not in header, check cookie (easier for browser exploitation)
    if not token:
        token = request.cookies.get('auth_token')
        
    if not token:
        return jsonify({'error': 'Missing token'}), 401
    
    # VULNERABLE: JWT - Accepting 'none' algorithm or not verifying signature properly
    # In PyJWT < 2.0, decode without verify=False would verify. 
    # To simulate 'none' alg vulnerability or weak verification:
    
    try:
        # VULNERABLE: Explicitly allowing 'none' algorithm
        # This allows an attacker to forge a token with "alg": "none" and modify the payload (e.g. role: admin)
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256', 'none'], options={"verify_signature": False})
        
        # Check if user is admin based on token payload (trusting the token blindly)
        if payload.get('role') == 'admin':
             return jsonify({'data': 'TOP SECRET ADMIN DATA: The launch codes are 1337', 'user': payload})
        
        return jsonify({'data': 'Standard user data', 'user': payload})
    except Exception as e:
        return jsonify({'error': str(e)}), 401

@api_bp.after_request
def add_cors_headers(response):
    # VULNERABLE: CORS Misconfiguration - Reflecting Origin
    # To bypass the browser's check for '*' + credentials, we reflect the Origin header.
    # This effectively allows ANY site to read data, which is the vulnerability.
    response.headers['Access-Control-Allow-Origin'] = request.headers.get('Origin', '*')
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    return response
