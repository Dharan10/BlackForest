from flask import Blueprint, render_template, request, send_file, current_app
from flask_login import login_required, current_user
from blackforest.models import Order
from lxml import etree
import os

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/orders')
@login_required
def history():
    orders = Order.query.filter_by(user_id=current_user.id).all()
    return render_template('orders/history.html', orders=orders)

@orders_bp.route('/orders/<int:order_id>')
@login_required
def detail(order_id):
    # VULNERABLE: IDOR (Insecure Direct Object Reference)
    # Fetching order by ID without checking if it belongs to current_user
    order = Order.query.get_or_404(order_id)
    return render_template('orders/detail.html', order=order)

@orders_bp.route('/invoice')
@login_required
def download_invoice():
    filename = request.args.get('file')
    # VULNERABLE: Path Traversal
    # Allows reading arbitrary files if filename contains ../
    # e.g. /invoice?file=../../../../etc/passwd
    
    # Base directory for invoices (fake)
    base_dir = os.path.join(os.getcwd(), 'blackforest/static/invoices')
    
    # Construct full path blindly
    file_path = os.path.join(base_dir, filename)
    
    try:
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return f"Error: {str(e)}", 404

@orders_bp.route('/import_xml', methods=['GET', 'POST'])
@login_required
def import_xml():
    if request.method == 'POST':
        if 'file' in request.files:
            file = request.files['file']
            try:
                # VULNERABLE: XXE (XML External Entity)
                # Parsing XML with resolve_entities=True (or default in some libs, explicitly enabled here for lxml)
                parser = etree.XMLParser(resolve_entities=True)
                tree = etree.parse(file, parser)
                root = tree.getroot()
                
                # Just displaying the content to show the injection worked
                content = etree.tostring(root, pretty_print=True).decode()
                return f"<pre>{content}</pre>"
            except Exception as e:
                return f"XML Error: {str(e)}"
    return render_template('orders/import.html')
