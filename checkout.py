from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.models import db, User, CartItem, Order, OrderItem, Product, Address
from routes.cart_wishlist import calculate_totals

checkout = Blueprint('checkout', __name__)

@checkout.route('/checkout', methods=['GET', 'POST'])
def checkout_page():
    if not session.get('user_id'):
        flash('Please login to place an order.', 'warning')
        return redirect(url_for('auth.login'))

    user_id = session['user_id']
    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    
    if not cart_items:
        flash('Your cart is empty. Please add products before checking out.', 'warning')
        return redirect(url_for('cart_wishlist.cart_page'))

    subtotal, discount, tax, delivery, grand_total, coupon = calculate_totals()
    addresses = Address.query.filter_by(user_id=user_id).all()

    if request.method == 'POST':
        # 1. Shipping Address Selection/Creation
        address_id = request.form.get('selected_address_id')
        
        name, mobile, address_line, city, state, pincode = None, None, None, None, None, None
        
        if address_id:
            addr = Address.query.get(address_id)
            if addr and addr.user_id == user_id:
                name = addr.name
                mobile = addr.mobile
                address_line = addr.address_line
                city = addr.city
                state = addr.state
                pincode = addr.pincode
        else:
            name = request.form.get('name')
            mobile = request.form.get('mobile')
            address_line = request.form.get('address_line')
            city = request.form.get('city')
            state = request.form.get('state')
            pincode = request.form.get('pincode')
            
            # Save this new address optionally
            if request.form.get('save_address') == 'on':
                new_addr = Address(
                    user_id=user_id,
                    name=name,
                    mobile=mobile,
                    address_line=address_line,
                    city=city,
                    state=state,
                    pincode=pincode,
                    is_default=(Address.query.filter_by(user_id=user_id).count() == 0)
                )
                db.session.add(new_addr)
                db.session.commit()

        if not all([name, mobile, address_line, city, state, pincode]):
            flash('Please complete your shipping address details.', 'warning')
            return redirect(url_for('checkout.checkout_page'))

        # 2. Payment Method selection
        payment_method = request.form.get('payment_method')
        if not payment_method:
            flash('Please select a payment method.', 'warning')
            return redirect(url_for('checkout.checkout_page'))

        # 3. Double-check product stock levels
        for item in cart_items:
            if item.product.stock < item.quantity:
                flash(f'Insufficient stock for "{item.product.name}". Only {item.product.stock} left.', 'error')
                return redirect(url_for('cart_wishlist.cart_page'))

        # 4. Create Order
        coupon_code = coupon.code if coupon else None
        estimated_del = datetime.utcnow() + timedelta(days=3) # 3 days from now
        
        new_order = Order(
            user_id=user_id,
            status='Pending',
            total_amount=subtotal,
            discount_amount=discount,
            coupon_code=coupon_code,
            tax_amount=tax,
            delivery_charge=delivery,
            grand_total=grand_total,
            payment_method=payment_method,
            payment_status='Completed' if payment_method != 'COD' else 'Pending',
            address_name=name,
            address_mobile=mobile,
            address_line=address_line,
            address_city=city,
            address_state=state,
            address_pincode=pincode,
            estimated_delivery=estimated_del
        )
        db.session.add(new_order)
        db.session.commit() # Commits to get new_order.id

        # 5. Add Order Items and reduce stock levels
        for item in cart_items:
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=item.product_id,
                price=item.product.final_price,
                quantity=item.quantity,
                discount_percent=item.product.discount_percent
            )
            # Reduce inventory
            item.product.stock -= item.quantity
            db.session.add(order_item)
            
        # 6. Clear cart and session coupon
        CartItem.query.filter_by(user_id=user_id).delete()
        session.pop('coupon_code', None)
        session['cart_count'] = 0
        db.session.commit()

        flash('Your order has been placed successfully!', 'success')
        return redirect(url_for('checkout.order_confirmation', order_id=new_order.id))

    return render_template('checkout.html', 
                           cart_items=cart_items, 
                           addresses=addresses,
                           subtotal=subtotal,
                           discount=discount,
                           tax=tax,
                           delivery=delivery,
                           grand_total=grand_total,
                           coupon=coupon)

@checkout.route('/order-confirmation/<int:order_id>')
def order_confirmation(order_id):
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
        
    order = Order.query.get_or_404(order_id)
    if order.user_id != session['user_id']:
        flash('Unauthorized to view this confirmation.', 'error')
        return redirect(url_for('main.home'))

    return render_template('order_confirmation.html', order=order)
