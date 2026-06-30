import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.models import db, User, Category, Product, ProductImage, Review, Order, Address, WishlistItem
from sqlalchemy import or_

main = Blueprint('main', __name__)

@main.route('/')
def home():
    categories = Category.query.all()
    featured_products = Product.query.filter_by(is_featured=True).limit(4).all()
    best_sellers = Product.query.order_by(Product.rating.desc()).limit(4).all()
    new_arrivals = Product.query.order_by(Product.created_at.desc()).limit(4).all()
    deals = Product.query.filter_by(is_deal=True).limit(4).all()
    
    # Customer reviews list
    reviews = Review.query.order_by(Review.created_at.desc()).limit(3).all()

    return render_template('home.html', 
                           categories=categories, 
                           featured_products=featured_products, 
                           best_sellers=best_sellers, 
                           new_arrivals=new_arrivals, 
                           deals=deals,
                           reviews=reviews)

@main.route('/shop')
def shop():
    query = Product.query
    
    # Search
    search_q = request.args.get('q', '').strip()
    if search_q:
        query = query.filter(
            or_(
                Product.name.like(f"%{search_q}%"),
                Product.brand.like(f"%{search_q}%"),
                Product.description.like(f"%{search_q}%")
            )
        )
        
    # Category Filter
    cat_slug = request.args.get('category', '').strip()
    selected_category = None
    if cat_slug:
        selected_category = Category.query.filter_by(slug=cat_slug).first()
        if selected_category:
            query = query.filter_by(category_id=selected_category.id)
            
    # Deal Filter
    is_deal_filter = request.args.get('filter', '') == 'deal'
    if is_deal_filter:
        query = query.filter_by(is_deal=True)
            
    # Brand Filter
    brand_q = request.args.get('brand', '').strip()
    if brand_q:
        query = query.filter_by(brand=brand_q)
        
    # Price Filter
    min_p = request.args.get('min_price')
    max_p = request.args.get('max_price')
    if min_p:
        try: query = query.filter(Product.price >= float(min_p))
        except ValueError: pass
    if max_p:
        try: query = query.filter(Product.price <= float(max_p))
        except ValueError: pass
        
    # Rating Filter
    min_rating = request.args.get('rating')
    if min_rating:
        try: query = query.filter(Product.rating >= float(min_rating))
        except ValueError: pass
        
    # Availability Filter
    in_stock = request.args.get('stock')
    if in_stock == 'in':
        query = query.filter(Product.stock > 0)
    elif in_stock == 'out':
        query = query.filter(Product.stock == 0)

    # Sorting
    sort_by = request.args.get('sort', 'newest')
    if sort_by == 'price-asc':
        query = query.order_by(Product.price.asc())
    elif sort_by == 'price-desc':
        query = query.order_by(Product.price.desc())
    elif sort_by == 'rating':
        query = query.order_by(Product.rating.desc())
    elif sort_by == 'popularity':
        query = query.order_by(Product.rating_count.desc())
    else: # newest
        query = query.order_by(Product.created_at.desc())
        
    products = query.all()
    categories = Category.query.all()
    brands = db.session.query(Product.brand).distinct().all()
    brands = [b[0] for b in brands]

    return render_template('shop.html', 
                           products=products, 
                           categories=categories, 
                           brands=brands,
                           selected_category=selected_category,
                           current_sort=sort_by)

@main.route('/product/<slug>', methods=['GET', 'POST'])
def product_detail(slug):
    product = Product.query.filter_by(slug=slug).first_or_404()
    
    # Handle Review Submission
    if request.method == 'POST':
        if not session.get('user_id'):
            flash('Please login to submit a review.', 'warning')
            return redirect(url_for('auth.login'))
            
        rating = request.form.get('rating')
        comment = request.form.get('comment')
        
        if not rating:
            flash('Please select a rating.', 'warning')
        else:
            try:
                new_review = Review(
                    user_id=session['user_id'],
                    product_id=product.id,
                    rating=int(rating),
                    comment=comment
                )
                db.session.add(new_review)
                
                # Recalculate average rating
                all_reviews = Review.query.filter_by(product_id=product.id).all()
                total_ratings = sum([r.rating for r in all_reviews]) + int(rating)
                count = len(all_reviews) + 1
                product.rating = round(total_ratings / count, 1)
                product.rating_count = count
                
                db.session.commit()
                flash('Thank you for your review!', 'success')
            except Exception as e:
                db.session.rollback()
                flash('Failed to submit review.', 'error')
                
            return redirect(url_for('main.product_detail', slug=slug))

    # Parse specifications JSON
    specs = {}
    if product.specifications:
        try:
            specs = json.loads(product.specifications)
        except Exception:
            specs = {"Specs": product.specifications}

    # Related Products (Same category, limit 4)
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id
    ).limit(4).all()

    # Track Recently Viewed Products (in session)
    recently_viewed = session.get('recently_viewed', [])
    if product.id in recently_viewed:
        recently_viewed.remove(product.id)
    recently_viewed.insert(0, product.id)
    session['recently_viewed'] = recently_viewed[:5] # Keep last 5

    # Check if this item is in the user's wishlist
    is_in_wishlist = False
    if session.get('user_id'):
        is_in_wishlist = WishlistItem.query.filter_by(user_id=session['user_id'], product_id=product.id).first() is not None

    return render_template('product_detail.html', 
                           product=product, 
                           specs=specs, 
                           related_products=related_products,
                           is_in_wishlist=is_in_wishlist)

@main.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not session.get('user_id'):
        flash('Please login to access your dashboard.', 'warning')
        return redirect(url_for('auth.login'))
        
    user = User.query.get(session['user_id'])
    
    # Handle Profile Update
    if request.method == 'POST' and 'update_profile' in request.form:
        username = request.form.get('username')
        email = request.form.get('email')
        new_password = request.form.get('new_password')
        
        if not username or not email:
            flash('Name and Email are required.', 'warning')
        else:
            user.username = username
            user.email = email
            if new_password:
                user.set_password(new_password)
            try:
                db.session.commit()
                session['username'] = username
                flash('Profile updated successfully!', 'success')
            except Exception:
                db.session.rollback()
                flash('Email already in use by another account.', 'error')
        return redirect(url_for('main.dashboard'))

    # Handle Address Addition
    if request.method == 'POST' and 'add_address' in request.form:
        name = request.form.get('name')
        mobile = request.form.get('mobile')
        address_line = request.form.get('address_line')
        city = request.form.get('city')
        state = request.form.get('state')
        pincode = request.form.get('pincode')
        
        if not all([name, mobile, address_line, city, state, pincode]):
            flash('All address fields are required.', 'warning')
        else:
            # Set other addresses to non-default if this is default
            is_default = request.form.get('is_default') == 'on'
            if is_default:
                Address.query.filter_by(user_id=user.id).update({Address.is_default: False})
                
            new_address = Address(
                user_id=user.id,
                name=name,
                mobile=mobile,
                address_line=address_line,
                city=city,
                state=state,
                pincode=pincode,
                is_default=is_default or (Address.query.filter_by(user_id=user.id).count() == 0)
            )
            db.session.add(new_address)
            db.session.commit()
            flash('Address saved successfully!', 'success')
        return redirect(url_for('main.dashboard'))

    # Fetch User Addresses & Orders
    addresses = Address.query.filter_by(user_id=user.id).all()
    orders = Order.query.filter_by(user_id=user.id).order_by(Order.order_date.desc()).all()
    
    # Wishlist
    wishlist_items = WishlistItem.query.filter_by(user_id=user.id).all()
    
    # Recently Viewed Products
    recently_viewed_ids = session.get('recently_viewed', [])
    recently_viewed_products = []
    if recently_viewed_ids:
        # Preserve order
        recently_viewed_products = [Product.query.get(pid) for pid in recently_viewed_ids if Product.query.get(pid)]

    return render_template('dashboard.html', 
                           user=user, 
                           addresses=addresses, 
                           orders=orders,
                           wishlist_items=wishlist_items,
                           recently_viewed_products=recently_viewed_products)

@main.route('/delete-address/<int:address_id>')
def delete_address(address_id):
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
        
    address = Address.query.get_or_404(address_id)
    if address.user_id == session['user_id']:
        db.session.delete(address)
        db.session.commit()
        flash('Address deleted successfully.', 'success')
    return redirect(url_for('main.dashboard'))

@main.route('/about')
def about():
    return render_template('about.html')

@main.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # simulated contact ticket handling
        flash('Thank you for contacting us! We will get back to you shortly.', 'success')
        return redirect(url_for('main.contact'))

    return render_template('contact.html')
