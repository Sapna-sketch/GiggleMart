from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.models import db, User, Category, Product, ProductImage, Order, OrderItem
from datetime import datetime
from sqlalchemy import func

admin = Blueprint('admin', __name__, url_prefix='/admin')

# Before Request Hook to protect all admin routes
@admin.before_request
def require_admin():
    # Allow test endpoints if needed, but otherwise lock it down
    if not session.get('user_id') or session.get('role') != 'admin':
        flash('Access denied. Admin credentials required.', 'error')
        return redirect(url_for('auth.login'))

@admin.route('/dashboard')
@admin.route('/')
def dashboard():
    # 1. Total Sales (excluding Cancelled)
    total_sales = db.session.query(func.sum(Order.grand_total)).filter(Order.status != 'Cancelled').scalar() or 0.0
    total_sales = round(total_sales, 2)
    
    # 2. Monthly Revenue (Current Month)
    current_month = datetime.utcnow().month
    monthly_rev = db.session.query(func.sum(Order.grand_total)).filter(
        Order.status != 'Cancelled',
        func.extract('month', Order.order_date) == current_month
    ).scalar() or 0.0
    monthly_rev = round(monthly_rev, 2)

    # 3. Total Orders Count
    orders_count = Order.query.count()
    
    # 4. Total Users Count
    users_count = User.query.filter_by(role='customer').count()

    # 5. Low Inventory products (stock < 10)
    low_inventory = Product.query.filter(Product.stock < 10).all()
    
    # 6. Recent Orders (Latest 5)
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(5).all()

    # 7. Chart analytics (Simulated sales revenue for last 6 months)
    # We will build dynamic chart data based on orders in DB, with fallbacks
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    revenue_by_month = [2500, 3100, 2800, 4200, 3900, 5400] # dummy data initially
    
    # Update current month index with actual DB orders if available
    current_month_index = (datetime.utcnow().month - 1) % 6
    if total_sales > 0:
        revenue_by_month[current_month_index] = total_sales

    # Normalize chart values to percentages for CSS height rendering
    max_rev = max(revenue_by_month) if max(revenue_by_month) > 0 else 1
    chart_data = []
    for m, r in zip(months, revenue_by_month):
        chart_data.append({
            'label': m,
            'value': r,
            'height_percent': int((r / max_rev) * 100)
        })

    return render_template('admin/dashboard.html',
                           total_sales=total_sales,
                           monthly_rev=monthly_rev,
                           orders_count=orders_count,
                           users_count=users_count,
                           low_inventory=low_inventory,
                           recent_orders=recent_orders,
                           chart_data=chart_data)

# --- PRODUCTS CRUD ---
@admin.route('/products')
def manage_products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/products.html', products=products)

@admin.route('/products/add', methods=['GET', 'POST'])
def add_product():
    categories = Category.query.all()
    if request.method == 'POST':
        name = request.form.get('name')
        brand = request.form.get('brand')
        price = float(request.form.get('price', 0))
        discount_percent = float(request.form.get('discount_percent', 0))
        description = request.form.get('description')
        specifications = request.form.get('specifications')
        stock = int(request.form.get('stock', 0))
        category_id = int(request.form.get('category_id'))
        
        is_featured = request.form.get('is_featured') == 'on'
        is_trending = request.form.get('is_trending') == 'on'
        is_deal = request.form.get('is_deal') == 'on'
        
        image_url1 = request.form.get('image_url1', '').strip()
        image_url2 = request.form.get('image_url2', '').strip()

        # Build slug
        slug = name.lower().replace(' ', '-').replace('/', '-')
        
        new_prod = Product(
            name=name,
            slug=slug,
            brand=brand,
            price=price,
            discount_percent=discount_percent,
            description=description,
            specifications=specifications,
            stock=stock,
            category_id=category_id,
            is_featured=is_featured,
            is_trending=is_trending,
            is_deal=is_deal
        )
        
        try:
            db.session.add(new_prod)
            db.session.commit()
            
            # Save product images
            if image_url1:
                db.session.add(ProductImage(product_id=new_prod.id, image_url=image_url1))
            if image_url2:
                db.session.add(ProductImage(product_id=new_prod.id, image_url=image_url2))
            
            # Fallback if no images provided
            if not image_url1 and not image_url2:
                db.session.add(ProductImage(product_id=new_prod.id, image_url='/static/images/placeholder.jpg'))
                
            db.session.commit()
            flash('Product added successfully!', 'success')
            return redirect(url_for('admin.manage_products'))
        except Exception as e:
            db.session.rollback()
            flash('Failed to add product. Make sure name is unique.', 'error')

    return render_template('admin/add_product.html', categories=categories)

@admin.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    categories = Category.query.all()
    
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.brand = request.form.get('brand')
        product.price = float(request.form.get('price', 0))
        product.discount_percent = float(request.form.get('discount_percent', 0))
        product.description = request.form.get('description')
        product.specifications = request.form.get('specifications')
        product.stock = int(request.form.get('stock', 0))
        product.category_id = int(request.form.get('category_id'))
        
        product.is_featured = request.form.get('is_featured') == 'on'
        product.is_trending = request.form.get('is_trending') == 'on'
        product.is_deal = request.form.get('is_deal') == 'on'
        
        try:
            db.session.commit()
            flash('Product updated successfully!', 'success')
            return redirect(url_for('admin.manage_products'))
        except Exception:
            db.session.rollback()
            flash('Failed to update product details.', 'error')

    return render_template('admin/edit_product.html', product=product, categories=categories)

@admin.route('/products/delete/<int:product_id>')
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully.', 'success')
    return redirect(url_for('admin.manage_products'))

# --- CATEGORIES CRUD ---
@admin.route('/categories')
def manage_categories():
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@admin.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        image_url = request.form.get('image_url', '').strip()
        slug = name.lower().replace(' ', '-').replace('&', 'and')

        new_cat = Category(
            name=name,
            slug=slug,
            description=description,
            image_url=image_url or '/static/images/cat_placeholder.jpg'
        )
        try:
            db.session.add(new_cat)
            db.session.commit()
            flash('Category added successfully!', 'success')
            return redirect(url_for('admin.manage_categories'))
        except Exception:
            db.session.rollback()
            flash('Failed to add category. Make sure name is unique.', 'error')

    return render_template('admin/add_category.html')

@admin.route('/categories/edit/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    if request.method == 'POST':
        category.name = request.form.get('name')
        category.description = request.form.get('description')
        category.image_url = request.form.get('image_url')
        
        try:
            db.session.commit()
            flash('Category updated successfully!', 'success')
            return redirect(url_for('admin.manage_categories'))
        except Exception:
            db.session.rollback()
            flash('Failed to update category.', 'error')
            
    return render_template('admin/edit_category.html', category=category)

@admin.route('/categories/delete/<int:category_id>')
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted successfully.', 'success')
    return redirect(url_for('admin.manage_categories'))

# --- ORDERS MANAGEMENT ---
@admin.route('/orders')
def manage_orders():
    orders = Order.query.order_by(Order.order_date.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@admin.route('/orders/update-status/<int:order_id>', methods=['POST'])
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    status = request.form.get('status')
    payment_status = request.form.get('payment_status')
    
    if status:
        order.status = status
    if payment_status:
        order.payment_status = payment_status
        
    db.session.commit()
    flash(f'Order #GM-{order.id} status updated successfully.', 'success')
    return redirect(url_for('admin.manage_orders'))

# --- USERS LISTING ---
@admin.route('/users')
def manage_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)

@admin.route('/users/delete/<int:user_id>')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin':
        flash('Cannot delete admin user accounts.', 'error')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('User account deleted successfully.', 'success')
    return redirect(url_for('admin.manage_users'))
