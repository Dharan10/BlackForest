from flask import Blueprint, render_template, request, render_template_string
from blackforest.models import Product
import sqlite3

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    products = Product.query.all()
    return render_template('main/index.html', products=products)




@main_bp.route('/product/<int:id>')
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template('main/product_detail.html', product=product)

@main_bp.route('/search')
def search():
    query = request.args.get('q', '')
    
    # VULNERABLE: SQL Injection in Search
    conn = sqlite3.connect('instance/blackforest.db')
    cursor = conn.cursor()
    sql = f"SELECT * FROM product WHERE name LIKE '%{query}%'"
    cursor.execute(sql)
    results = cursor.fetchall()
    conn.close()
    
    # Convert tuples to objects (simplified for display)
    products = []
    for r in results:
        # Assuming order: id, name, description, price, stock, category, image, created_at
        p = Product(id=r[0], name=r[1], description=r[2], price=r[3], stock=r[4], category=r[5], image_filename=r[6])
        products.append(p)

    # VULNERABLE: Reflected XSS
    # Rendering the search query directly into the template without escaping
    # We pass 'query' to the template and will ensure the template renders it safely? NO.
    # To demonstrate Reflected XSS clearly, we can use render_template_string or ensure the template uses |safe
    
    return render_template('main/search.html', products=products, query=query)
