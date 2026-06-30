import json
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from models.models import db, User, Category, Product, ProductImage, Coupon, Review, Address

def init_db(app):
    with app.app_context():
        db.create_all()
        seed_data()

def seed_data():
    # 1. Seed Users (Admin and Customer)
    if not User.query.filter_by(email='admin@gigglemart.com').first():
        admin = User(
            username='Admin Giggle',
            email='admin@gigglemart.com',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)

    if not User.query.filter_by(email='customer@gigglemart.com').first():
        customer = User(
            username='John Doe',
            email='customer@gigglemart.com',
            role='customer'
        )
        customer.set_password('customer123')
        db.session.add(customer)
        
        # Save changes to get user id for address seed
        db.session.commit()
        
        # Seed Address for customer
        cust = User.query.filter_by(email='customer@gigglemart.com').first()
        address = Address(
            user_id=cust.id,
            name='John Doe',
            mobile='9876543210',
            address_line='Flat 402, Sunset Heights, 5th Avenue',
            city='Mumbai',
            state='Maharashtra',
            pincode='400001',
            is_default=True
        )
        db.session.add(address)

    # 2. Seed Categories
    categories_data = [
        {'name': 'Electronics', 'slug': 'electronics', 'description': 'Smartphones, Laptops, and Accessories.', 'image_url': '/static/images/cat_electronics.jpg'},
        {'name': 'Fashion', 'slug': 'fashion', 'description': 'Trendy clothing and apparel for everyone.', 'image_url': '/static/images/cat_fashion.jpg'},
        {'name': 'Home & Kitchen', 'slug': 'home-kitchen', 'description': 'Appliances, cooking tools, and decor.', 'image_url': '/static/images/cat_home.jpg'},
        {'name': 'Beauty', 'slug': 'beauty', 'description': 'Skincare, haircare, and personal grooming products.', 'image_url': '/static/images/cat_beauty.jpg'},
        {'name': 'Books', 'slug': 'books', 'description': 'Expand your knowledge with our collection.', 'image_url': '/static/images/cat_books.jpg'},
        {'name': 'Sports', 'slug': 'sports', 'description': 'Fitness gear and sports equipment.', 'image_url': '/static/images/cat_sports.jpg'},
        {'name': 'Grocery', 'slug': 'grocery', 'description': 'Fresh food items and kitchen essentials.', 'image_url': '/static/images/cat_grocery.jpg'},
        {'name': 'Toys', 'slug': 'toys', 'description': 'Fun and educational toys for kids.', 'image_url': '/static/images/cat_toys.jpg'},
        {'name': 'Furniture', 'slug': 'furniture', 'description': 'Elegant and comfortable furniture for home and office.', 'image_url': '/static/images/cat_furniture.jpg'},
        {'name': 'Accessories', 'slug': 'accessories', 'description': 'Watches, bags, and fashion accessories.', 'image_url': '/static/images/cat_accessories.jpg'},
    ]

    for cat in categories_data:
        if not Category.query.filter_by(slug=cat['slug']).first():
            new_cat = Category(
                name=cat['name'],
                slug=cat['slug'],
                description=cat['description'],
                image_url=cat['image_url']
            )
            db.session.add(new_cat)
    db.session.commit()

    # 3. Seed Products
    # Fetch categories to map product category IDs
    cats = {c.slug: c.id for c in Category.query.all()}

    products_data = [
        # Electronics
        {
            'name': 'GiggleBook Pro 15',
            'slug': 'gigglebook-pro-15',
            'brand': 'GiggleTech',
            'price': 1299.99,
            'discount_percent': 10.0,
            'description': 'High-performance laptop featuring a vibrant 15.6-inch screen, latest processor, 16GB RAM, and 512GB SSD. Perfect for professionals, creatives, and gamers alike.',
            'specifications': json.dumps({'Processor': 'Intel i7 12th Gen', 'RAM': '16 GB LPDDR5', 'Storage': '512 GB NVMe SSD', 'OS': 'Windows 11', 'Battery': 'Up to 10 Hours'}),
            'stock': 15,
            'rating': 4.7,
            'rating_count': 120,
            'category_id': cats['electronics'],
            'is_featured': True,
            'is_trending': True,
            'is_deal': False,
            'images': ['/static/images/gigglebook_1.jpg', '/static/images/gigglebook_2.jpg']
        },
        {
            'name': 'GigglePods ANC Wireless',
            'slug': 'gigglepods-anc-wireless',
            'brand': 'GiggleSound',
            'price': 149.99,
            'discount_percent': 15.0,
            'description': 'Experience pure sound with active noise-canceling wireless earbuds. Up to 30 hours of playback time with case, quick charge, and water-resistance.',
            'specifications': json.dumps({'Driver Size': '10mm', 'Bluetooth': 'v5.2', 'Battery Life': '30 Hours total', 'Water Resistance': 'IPX5', 'ANC': 'Up to 35dB'}),
            'stock': 40,
            'rating': 4.5,
            'rating_count': 250,
            'category_id': cats['electronics'],
            'is_featured': False,
            'is_trending': True,
            'is_deal': True,
            'images': ['/static/images/gigglepods_1.jpg', '/static/images/gigglepods_2.jpg']
        },
        # Fashion
        {
            'name': 'Classic Slim Fit Denim Jacket',
            'slug': 'classic-slim-fit-denim-jacket',
            'brand': 'GiggleThreads',
            'price': 59.99,
            'discount_percent': 20.0,
            'description': 'Made with 100% premium cotton denim, this jacket offers a modern slim-fit cut with solid metal buttons, functional pockets, and superior comfort.',
            'specifications': json.dumps({'Material': '100% Cotton Denim', 'Fit': 'Slim Fit', 'Pockets': '4 Functional', 'Wash': 'Machine Washable'}),
            'stock': 30,
            'rating': 4.3,
            'rating_count': 85,
            'category_id': cats['fashion'],
            'is_featured': True,
            'is_trending': False,
            'is_deal': False,
            'images': ['/static/images/denim_jacket_1.jpg', '/static/images/denim_jacket_2.jpg']
        },
        # Home & Kitchen
        {
            'name': 'Barista Espresso Express',
            'slug': 'barista-espresso-express',
            'brand': 'GiggleHome',
            'price': 299.99,
            'discount_percent': 12.0,
            'description': 'A premium 15-bar pump espresso maker with manual steam wand. Craft professional cafe-quality cappuccinos, lattes, and macchiatos at home.',
            'specifications': json.dumps({'Pressure': '15 Bar Pump', 'Water Tank': '1.8L Removable', 'Steam Wand': 'Commercial grade', 'Body Material': 'Stainless Steel'}),
            'stock': 12,
            'rating': 4.6,
            'rating_count': 64,
            'category_id': cats['home-kitchen'],
            'is_featured': True,
            'is_trending': True,
            'is_deal': True,
            'images': ['/static/images/espresso_1.jpg', '/static/images/espresso_2.jpg']
        },
        # Beauty
        {
            'name': 'Organic Glow Serum Set',
            'slug': 'organic-glow-serum-set',
            'brand': 'GiggleSkin',
            'price': 45.00,
            'discount_percent': 10.0,
            'description': 'Hydrate and brighten your skin with this plant-based Vitamin C and Hyaluronic Acid serum set. Suitable for all skin types, dermatologically tested.',
            'specifications': json.dumps({'Volume': '30ml x 2', 'Key Ingredients': 'Vitamin C, Hyaluronic Acid, Aloe Vera', 'Skin Type': 'All', 'Cruelty Free': 'Yes'}),
            'stock': 50,
            'rating': 4.8,
            'rating_count': 142,
            'category_id': cats['beauty'],
            'is_featured': False,
            'is_trending': True,
            'is_deal': False,
            'images': ['/static/images/serum_1.jpg', '/static/images/serum_2.jpg']
        },
        # Books
        {
            'name': 'The Laughing Codebook',
            'slug': 'the-laughing-codebook',
            'brand': 'GigglePublishing',
            'price': 19.99,
            'discount_percent': 5.0,
            'description': 'A humorous and educational guide to software development, patterns, and agentic workflows. A must-read for junior and senior devs alike.',
            'specifications': json.dumps({'Author': 'Antigravity Developer', 'Pages': '342', 'Language': 'English', 'Format': 'Paperback'}),
            'stock': 100,
            'rating': 4.9,
            'rating_count': 320,
            'category_id': cats['books'],
            'is_featured': True,
            'is_trending': False,
            'is_deal': False,
            'images': ['/static/images/book_1.jpg']
        },
        # Sports
        {
            'name': 'Non-Slip Premium TPE Yoga Mat',
            'slug': 'non-slip-premium-tpe-yoga-mat',
            'brand': 'GiggleFit',
            'price': 34.99,
            'discount_percent': 8.0,
            'description': 'Eco-friendly TPE material yoga mat with double-sided non-slip texture. 6mm thickness offers optimal cushioning for joints during yoga, pilates, and floor workouts.',
            'specifications': json.dumps({'Material': 'Eco TPE', 'Dimensions': '183cm x 61cm', 'Thickness': '6mm', 'Weight': '900g'}),
            'stock': 60,
            'rating': 4.4,
            'rating_count': 95,
            'category_id': cats['sports'],
            'is_featured': False,
            'is_trending': False,
            'is_deal': True,
            'images': ['/static/images/yoga_mat_1.jpg']
        },
        # Furniture
        {
            'name': 'Ergonomic Mesh Office Chair',
            'slug': 'ergonomic-mesh-office-chair',
            'brand': 'GiggleLiving',
            'price': 189.99,
            'discount_percent': 15.0,
            'description': 'Enjoy comfortable working hours with an adjustable lumbar support, 3D armrests, high density seat cushion, and smooth nylon casters.',
            'specifications': json.dumps({'Material': 'Breathable Mesh & Nylon Frame', 'Weight Capacity': '130kg', 'Recline': '90 to 125 degrees', 'Gas Lift': 'Class 4'}),
            'stock': 8,
            'rating': 4.6,
            'rating_count': 45,
            'category_id': cats['furniture'],
            'is_featured': True,
            'is_trending': True,
            'is_deal': False,
            'images': ['/static/images/chair_1.jpg', '/static/images/chair_2.jpg']
        },
        # Accessories
        {
            'name': 'Aero Chronograph Smartwatch',
            'slug': 'aero-chronograph-smartwatch',
            'brand': 'GiggleWatch',
            'price': 120.00,
            'discount_percent': 25.0,
            'description': 'Hybrid classic watch look with smart features. Tracks heart rate, sleep quality, daily steps, notifications, and features a 1.4-inch AMOLED display.',
            'specifications': json.dumps({'Display': '1.43-inch AMOLED', 'Sensors': 'HRM, SpO2, Accelerometer', 'Battery Life': 'Up to 7 Days', 'Compatibility': 'iOS & Android'}),
            'stock': 22,
            'rating': 4.2,
            'rating_count': 110,
            'category_id': cats['accessories'],
            'is_featured': False,
            'is_trending': True,
            'is_deal': True,
            'images': ['/static/images/watch_1.jpg']
        }
    ]

    for prod in products_data:
        if not Product.query.filter_by(slug=prod['slug']).first():
            new_prod = Product(
                name=prod['name'],
                slug=prod['slug'],
                brand=prod['brand'],
                price=prod['price'],
                discount_percent=prod['discount_percent'],
                description=prod['description'],
                specifications=prod['specifications'],
                stock=prod['stock'],
                rating=prod['rating'],
                rating_count=prod['rating_count'],
                category_id=prod['category_id'],
                is_featured=prod['is_featured'],
                is_trending=prod['is_trending'],
                is_deal=prod['is_deal']
            )
            db.session.add(new_prod)
            db.session.commit() # Commit to get product.id

            # Add product images
            for img in prod['images']:
                new_img = ProductImage(
                    product_id=new_prod.id,
                    image_url=img
                )
                db.session.add(new_img)
            
            # Seed mock reviews for each seeded product
            mock_user = User.query.filter_by(role='customer').first()
            if mock_user:
                review = Review(
                    user_id=mock_user.id,
                    product_id=new_prod.id,
                    rating=int(round(prod['rating'])),
                    comment=f"Highly recommend this! Excellent quality, sturdy design, and extremely fast delivery from GiggleMart."
                )
                db.session.add(review)
                
    db.session.commit()

    # 4. Seed Coupons
    coupons_data = [
        {'code': 'GIGGLE10', 'discount_amount': 10.0, 'discount_type': 'percent', 'min_cart_value': 50.0, 'active': True},
        {'code': 'WELCOME50', 'discount_amount': 50.0, 'discount_type': 'fixed', 'min_cart_value': 200.0, 'active': True},
    ]

    for cpn in coupons_data:
        if not Coupon.query.filter_by(code=cpn['code']).first():
            new_cpn = Coupon(
                code=cpn['code'],
                discount_amount=cpn['discount_amount'],
                discount_type=cpn['discount_type'],
                min_cart_value=cpn['min_cart_value'],
                active=cpn['active']
            )
            db.session.add(new_cpn)
    db.session.commit()
