from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from models.models import db, User, Product, CartItem, WishlistItem, Coupon

cart_wishlist = Blueprint('cart_wishlist', __name__)

def calculate_totals():
    user_id = session.get('user_id')
    if not user_id:
        return 0, 0, 0, 0, 0, None

    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    subtotal = sum([item.product.final_price * item.quantity for item in cart_items])
    
    # Coupon Discount
    discount = 0.0
    coupon_code = session.get('coupon_code')
    coupon = None
    if coupon_code:
        coupon = Coupon.query.filter_by(code=coupon_code, active=True).first()
        if coupon and subtotal >= coupon.min_cart_value:
            if coupon.discount_type == 'percent':
                discount = round((subtotal * coupon.discount_amount / 100), 2)
            else:
                discount = min(coupon.discount_amount, subtotal)
        else:
            # Coupon no longer valid (e.g. cart subtotal dropped below min value)
            session.pop('coupon_code', None)
            coupon = None

    # Delivery Charge
    delivery = 0.0
    if subtotal > 0 and subtotal < 200.0:
        delivery = 15.0 # Free shipping for orders over $200
        
    # Tax calculation (8%)
    taxable_amount = max(0.0, subtotal - discount)
    tax = round(taxable_amount * 0.08, 2)
    
    # Grand Total
    grand_total = round(taxable_amount + tax + delivery, 2)
    
    return subtotal, discount, tax, delivery, grand_total, coupon

@cart_wishlist.route('/cart')
def cart_page():
    if not session.get('user_id'):
        flash('Please login to view your cart.', 'warning')
        return redirect(url_for('auth.login'))

    user_id = session['user_id']
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    
    subtotal, discount, tax, delivery, grand_total, coupon = calculate_totals()
    
    # Store counts in session to keep navbar synced
    session['cart_count'] = len(cart_items)
    
    return render_template('cart.html', 
                           cart_items=cart_items, 
                           subtotal=subtotal, 
                           discount=discount, 
                           tax=tax, 
                           delivery=delivery, 
                           grand_total=grand_total, 
                           coupon=coupon)

@cart_wishlist.route('/cart/add', methods=['POST'])
def add_to_cart_api():
    if not session.get('user_id'):
        return jsonify({'status': 'unauthorized', 'message': 'Please login.'})

    user_id = session['user_id']
    data = request.get_json() or {}
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 1))

    product = Product.query.get(product_id)
    if not product:
        return jsonify({'status': 'error', 'message': 'Product not found.'})

    if product.stock < quantity:
        return jsonify({'status': 'error', 'message': f'Only {product.stock} units available in stock.'})

    # Check if item exists in cart
    item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
    if item:
        if product.stock < item.quantity + quantity:
            return jsonify({'status': 'error', 'message': f'Cannot add more units. Only {product.stock} available in stock.'})
        item.quantity += quantity
    else:
        item = CartItem(user_id=user_id, product_id=product_id, quantity=quantity)
        db.session.add(item)
        
    db.session.commit()
    
    # Update count in session
    count = CartItem.query.filter_by(user_id=user_id).count()
    session['cart_count'] = count
    
    return jsonify({'status': 'success', 'message': f'"{product.name}" added to cart.', 'count': count})

@cart_wishlist.route('/cart/update/<int:item_id>', methods=['POST'])
def update_cart_qty(item_id):
    if not session.get('user_id'):
        return jsonify({'status': 'unauthorized', 'message': 'Unauthorized'})
        
    user_id = session['user_id']
    item = CartItem.query.get_or_404(item_id)
    if item.user_id != user_id:
        return jsonify({'status': 'error', 'message': 'Unauthorized'})

    data = request.get_json() or {}
    action = data.get('action') # 'increase' or 'decrease'
    
    if action == 'increase':
        if item.product.stock < item.quantity + 1:
            return jsonify({'status': 'error', 'message': 'Cannot increase quantity. Out of stock.'})
        item.quantity += 1
    elif action == 'decrease':
        item.quantity -= 1
        
    if item.quantity <= 0:
        db.session.delete(item)
    
    db.session.commit()
    
    # Recalculate counts and totals
    subtotal, discount, tax, delivery, grand_total, coupon = calculate_totals()
    cart_count = CartItem.query.filter_by(user_id=user_id).count()
    session['cart_count'] = cart_count
    
    return jsonify({
        'status': 'success',
        'qty': item.quantity if item.quantity > 0 else 0,
        'item_total': round(item.product.final_price * item.quantity, 2) if item.quantity > 0 else 0,
        'subtotal': subtotal,
        'discount': discount,
        'tax': tax,
        'delivery': delivery,
        'grand_total': grand_total,
        'count': cart_count
    })

@cart_wishlist.route('/cart/remove/<int:item_id>', methods=['GET', 'POST'])
def remove_from_cart(item_id):
    if not session.get('user_id'):
        flash('Please login to manage cart.', 'warning')
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    item = CartItem.query.get_or_404(item_id)
    if item.user_id == user_id:
        db.session.delete(item)
        db.session.commit()
        flash('Product removed from cart.', 'success')
        
    # Update session count
    session['cart_count'] = CartItem.query.filter_by(user_id=user_id).count()
    
    return redirect(url_for('cart_wishlist.cart_page'))

@cart_wishlist.route('/cart/coupon', methods=['POST'])
def apply_coupon():
    if not session.get('user_id'):
        flash('Please login to apply coupons.', 'warning')
        return redirect(url_for('auth.login'))
        
    coupon_code = request.form.get('coupon_code', '').strip().upper()
    
    if not coupon_code:
        session.pop('coupon_code', None)
        flash('Coupon code removed.', 'success')
        return redirect(url_for('cart_wishlist.cart_page'))
        
    coupon = Coupon.query.filter_by(code=coupon_code, active=True).first()
    
    if not coupon:
        flash('Invalid or expired coupon code.', 'error')
        session.pop('coupon_code', None)
        return redirect(url_for('cart_wishlist.cart_page'))
        
    # Check minimum cart value
    subtotal, _, _, _, _, _ = calculate_totals()
    if subtotal < coupon.min_cart_value:
        flash(f'Coupon requires a minimum cart value of ${coupon.min_cart_value}.', 'warning')
        session.pop('coupon_code', None)
    else:
        session['coupon_code'] = coupon_code
        flash(f'Coupon "{coupon_code}" applied successfully!', 'success')
        
    return redirect(url_for('cart_wishlist.cart_page'))

@cart_wishlist.route('/wishlist')
def wishlist_page():
    if not session.get('user_id'):
        flash('Please login to view your wishlist.', 'warning')
        return redirect(url_for('auth.login'))
        
    user_id = session['user_id']
    wishlist_items = WishlistItem.query.filter_by(user_id=user_id).all()
    
    # Store count
    session['wishlist_count'] = len(wishlist_items)
    
    return render_template('wishlist.html', wishlist_items=wishlist_items)

@cart_wishlist.route('/wishlist/toggle/<int:product_id>', methods=['POST'])
def toggle_wishlist_api(product_id):
    if not session.get('user_id'):
        return jsonify({'status': 'unauthorized', 'message': 'Please login.'})

    user_id = session['user_id']
    product = Product.query.get(product_id)
    if not product:
        return jsonify({'status': 'error', 'message': 'Product not found.'})

    existing = WishlistItem.query.filter_by(user_id=user_id, product_id=product_id).first()
    if existing:
        db.session.delete(existing)
        action = 'removed'
        msg = f'"{product.name}" removed from wishlist.'
    else:
        new_item = WishlistItem(user_id=user_id, product_id=product_id)
        db.session.add(new_item)
        action = 'added'
        msg = f'"{product.name}" saved to wishlist.'
        
    db.session.commit()
    
    count = WishlistItem.query.filter_by(user_id=user_id).count()
    session['wishlist_count'] = count
    
    return jsonify({
        'status': 'success',
        'message': msg,
        'action': action,
        'count': count
    })
