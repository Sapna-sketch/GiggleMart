import os
from flask import Flask, render_template, session, Response, send_from_directory
from models.models import db, CartItem, WishlistItem
from database.db import init_db
from routes.auth import auth
from routes.main import main
from routes.cart_wishlist import cart_wishlist
from routes.checkout import checkout
from routes.admin import admin

def create_app():
    app = Flask(__name__)
    
    # 1. Configuration settings
    app.config['SECRET_KEY'] = 'gigglemart_secure_secret_key_2026'
    
    # Ensure database folder exists
    db_dir = os.path.join(app.root_path, 'database')
    os.makedirs(db_dir, exist_ok=True)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(db_dir, 'gigglemart.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # 2. Database Initialization
    db.init_app(app)
    init_db(app)

    # 3. Register Blueprints
    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(cart_wishlist)
    app.register_blueprint(checkout)
    app.register_blueprint(admin)

    # 4. Context Processor to feed Navbar counts dynamically
    @app.context_processor
    def inject_navbar_data():
        cart_count = 0
        wishlist_count = 0
        if 'user_id' in session:
            try:
                cart_count = CartItem.query.filter_by(user_id=session['user_id']).count()
                wishlist_count = WishlistItem.query.filter_by(user_id=session['user_id']).count()
                # Update session values
                session['cart_count'] = cart_count
                session['wishlist_count'] = wishlist_count
            except Exception:
                pass
        return {
            'cart_count': cart_count,
            'wishlist_count': wishlist_count
        }

    # 5. Dynamic Mock Image Generator Route
    # Serves a beautifully styled SVG when a category or product image is missing.
    @app.route('/static/images/<path:filename>')
    def serve_images(filename):
        static_img_dir = os.path.join(app.static_folder, 'images')
        file_path = os.path.join(static_img_dir, filename)
        
        if os.path.exists(file_path):
            return send_from_directory(static_img_dir, filename)
            
        # Parse readable name from file
        base_name = os.path.basename(filename).split('.')[0]
        title = base_name.replace('_', ' ').replace('-', ' ').replace('cat ', '').title()
        
        # Determine gradient colors based on filename keywords for variety
        color1, color2 = "#3b82f6", "#1d4ed8" # Blue gradient default
        if 'fashion' in filename or 'jacket' in filename:
            color1, color2 = "#ec4899", "#be185d" # Pink/magenta for fashion
        elif 'home' in filename or 'espresso' in filename or 'chair' in filename:
            color1, color2 = "#f59e0b", "#d97706" # Orange/brown for home
        elif 'beauty' in filename or 'serum' in filename:
            color1, color2 = "#10b981", "#047857" # Green for beauty
        elif 'sports' in filename or 'yoga' in filename:
            color1, color2 = "#8b5cf6", "#6d28d9" # Purple for sports
        elif 'promo' in filename:
            color1, color2 = "#ef4444", "#b91c1c" # Red for promo/sales

        svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="100%" height="100%">
            <defs>
                <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:{color1};stop-opacity:1" />
                    <stop offset="100%" style="stop-color:{color2};stop-opacity:1" />
                </linearGradient>
            </defs>
            <rect width="100%" height="100%" fill="url(#grad)" rx="10"/>
            
            <!-- Soft backing layout -->
            <circle cx="200" cy="180" r="80" fill="#ffffff" opacity="0.1" />
            <path d="M 120,240 Q 200,160 280,240" stroke="#ffffff" stroke-width="4" fill="none" opacity="0.2" />

            <!-- Text labels -->
            <text x="50%" y="190" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-weight="800" font-size="24" fill="#ffffff" text-anchor="middle">{title}</text>
            <text x="50%" y="225" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-weight="600" font-size="12" fill="#f8fafc" opacity="0.8" text-anchor="middle" letter-spacing="1">GIGGLEMART PREMIUM</text>
        </svg>"""
        
        return Response(svg_content, mimetype='image/svg+xml')

    # 6. Global 404 Error handler
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    return app

app = create_app()

if __name__ == '__main__':
    # Make sure static folders exist
    os.makedirs(os.path.join(app.root_path, 'static', 'css'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static', 'js'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static', 'images'), exist_ok=True)
    
    app.run(debug=True)
