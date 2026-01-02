from flask import Blueprint, render_template, redirect, url_for, request, flash, session, current_app, make_response
from flask_login import login_user, logout_user, login_required, current_user
from blackforest.extensions import db
from blackforest.models import User
import hashlib
import os
import sqlite3

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # VULNERABLE: Broken Authentication - Backdoor
        if username == 'admin' and password == 'backdoor123':
            user = User.query.filter_by(username='admin').first()
            if user:
                login_user(user)
                # VULNERABLE: Session Management - Session Fixation
                # Not regenerating session ID
                
                # Generate JWT for backdoor login as well
                import jwt
                import datetime
                JWT_SECRET = "secret"
                
                payload = {
                    'user_id': user.id,
                    'role': user.role,
                    'iat': datetime.datetime.utcnow()
                }
                token = jwt.encode(payload, JWT_SECRET, algorithm='HS256')
                
                resp = make_response(redirect(url_for('main.index')))
                resp.set_cookie('auth_token', token, httponly=False)
                return resp

        # VULNERABLE: SQL Injection
        # Using string concatenation to build query
        # This allows bypassing login with ' OR '1'='1
        conn = sqlite3.connect('instance/blackforest.db') # Connect directly to DB file for demonstration
        cursor = conn.cursor()
        query = f"SELECT * FROM user WHERE username = '{username}' AND password_hash = '{hashlib.md5(password.encode()).hexdigest()}'"
        try:
            cursor.execute(query)
            user_data = cursor.fetchone()
            conn.close()
            
            if user_data:
                # user_data is a tuple, need to fetch object for flask-login
                user = User.query.get(user_data[0])
                login_user(user)
                
                # Generate JWT for ALL users to allow privilege escalation attacks
                import jwt
                import datetime
                # Use same secret as API
                JWT_SECRET = "secret"
                
                payload = {
                    'user_id': user.id,
                    'role': user.role,
                    'iat': datetime.datetime.utcnow()
                }
                token = jwt.encode(payload, JWT_SECRET, algorithm='HS256')
                
                resp = make_response(redirect(url_for('main.index')))
                # VULNERABLE: HttpOnly=False allows XSS to steal this token
                # This token is what users will try to exploit
                resp.set_cookie('auth_token', token, httponly=False)
                return resp
            else:
                flash('Invalid username or password')
        except Exception as e:
            flash(f'Database error: {str(e)}')
            conn.close()

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # VULNERABLE: Broken Authentication - Weak Hashing (MD5)
        password_hash = hashlib.md5(password.encode()).hexdigest()
        
        new_user = User(username=username, email=email, password_hash=password_hash)
        db.session.add(new_user)
        try:
            db.session.commit()
            flash('Registration successful. Please login.')
            return redirect(url_for('auth.login'))
        except:
            flash('Username or email already exists.')
            
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        # VULNERABLE: Stored XSS
        # Updating bio without sanitization
        current_user.bio = request.form.get('bio')
        current_user.address = request.form.get('address')

        # VULNERABLE: Insecure Deserialization
        # Hidden "preferences" field that accepts base64 encoded pickled data
        preferences = request.form.get('preferences')
        if preferences:
            try:
                import pickle
                import base64
                decoded = base64.b64decode(preferences)
                # DANGEROUS: Unpickling untrusted data
                pickle.loads(decoded)
            except Exception:
                pass
        
        # VULNERABLE: Insecure File Upload
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file.filename != '':
                # No validation on file content or extension (other than basic config check which might be weak)
                # Saving directly to static folder with original filename
                filename = file.filename 
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                current_user.avatar_filename = filename
        
        db.session.commit()
        flash('Profile updated')
        
    return render_template('auth/profile.html')
