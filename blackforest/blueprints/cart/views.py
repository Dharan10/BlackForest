from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required, current_user
from blackforest.models import Product, CartItem, Order, OrderItem
from blackforest.extensions import db
import pickle
import base64

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/cart')
@login_required
def view_cart():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in cart_items)
    return render_template('cart/cart.html', cart_items=cart_items, total=total)

@cart_bp.route('/cart/add/<int:product_id>', methods=['POST'])
# VULNERABLE: CSRF - No protection
# @login_required (Removing login required to make CSRF easier to demo if needed, but keeping for logic)
@login_required 
def add_to_cart(product_id):
    quantity = int(request.form.get('quantity', 1))
    
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        item.quantity += quantity
    else:
        item = CartItem(user_id=current_user.id, product_id=product_id, quantity=quantity)
        db.session.add(item)
    
    db.session.commit()
    flash('Added to cart')
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        # Create Order
        order = Order(user_id=current_user.id, total_price=total, status='Processing')
        db.session.add(order)
        db.session.commit()
        
        for item in cart_items:
            order_item = OrderItem(order_id=order.id, product_id=item.product_id, quantity=item.quantity, unit_price=item.product.price)
            db.session.add(order_item)
            db.session.delete(item)
            
        db.session.commit()
        flash('Order placed successfully!')
        return redirect(url_for('orders.history'))
        
    return render_template('cart/checkout.html', total=total)


