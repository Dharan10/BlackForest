from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, make_response
from flask_login import login_required, current_user
from blackforest.models import Product, User, Order
from blackforest.extensions import db
from functools import wraps
import os
import requests
import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Simple admin check decorator
def admin_required(f):
    def wrap(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash("Admin access required")
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    wrap.__name__ = f.__name__
    return wrap

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    return render_template('admin/dashboard.html')

@admin_bp.route('/diagnostics', methods=['GET', 'POST'])
@login_required
@admin_required
def diagnostics():
    output = ""
    if request.method == 'POST':
        host = request.form.get('host')
        # VULNERABLE: Command Injection
        # Using os.popen with unsanitized input
        cmd = f"ping -c 1 {host}"
        try:
            stream = os.popen(cmd)
            output = stream.read()
        except Exception as e:
            output = str(e)
            
    return render_template('admin/diagnostics.html', output=output)

@admin_bp.route('/preview_url', methods=['GET', 'POST'])
@login_required
@admin_required
def preview_url():
    content = ""
    if request.method == 'POST':
        url = request.form.get('url')
        # VULNERABLE: SSRF
        # Fetching arbitrary URL without validation
        try:
            resp = requests.get(url, timeout=5)
            content = resp.text[:1000] # Show first 1000 chars
        except Exception as e:
            content = str(e)
            
    return render_template('admin/preview.html', content=content)

@admin_bp.route('/products/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_product():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        
        # VULNERABLE: Stored XSS
        # Description is stored and will be rendered safely? Maybe not if we use |safe in template
        
        product = Product(name=name, description=description, price=price)
        db.session.add(product)
        db.session.commit()
        flash('Product created')
        return redirect(url_for('admin.dashboard'))
        
    return render_template('admin/product_form.html')

@admin_bp.route('/users')
@login_required
@admin_required
def manage_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.username = request.form['username']
        user.email = request.form['email']
        user.role = request.form['role']
        db.session.commit()
        
        flash(f'User {user.username} updated successfully')
        
        # If the edited user is now an admin, generate a JWT and set it as a cookie
        # This simulates a scenario where admins get special access tokens
        if user.role == 'admin':
            import jwt
            # Import JWT_SECRET from config or define it here if circular import issues arise
            # For this vulnerability demo, we'll use the same secret as API
            JWT_SECRET = "secret" 
            
            payload = {
                'user_id': user.id,
                'role': 'admin',
                'iat': datetime.datetime.utcnow()
            }
            token = jwt.encode(payload, JWT_SECRET, algorithm='HS256')
            
            resp = make_response(redirect(url_for('admin.manage_users')))
            # VULNERABLE: HttpOnly=False allows XSS to steal this token
            resp.set_cookie('admin_token', token, httponly=False)
            return resp
            
        return redirect(url_for('admin.manage_users'))
        
    return render_template('admin/edit_user.html', user=user)
