# GiggleMart E-Commerce Platform

GiggleMart is a modern, fully responsive, and visually stunning e-commerce application built with **Python Flask** on the backend and **Vanilla HTML5/CSS3/JavaScript (ES6)** on the frontend. The database layer uses **SQLite** initially, styled cleanly using **SQLAlchemy** to allow seamless future migrations to MySQL or PostgreSQL.

## 🚀 Key Features

### 💻 Premium UI/UX Design
* **Design Theme**: Clean blue accent palette (`#2563eb`), dark mode layouts, rounded product grids, and elevation shadows.
* **Micro-animations**: Smooth hover transitions, scaling product cards, slider timers, and animated validation alerts.
* **Responsive Layout**: Mobile-first flexbox and grid styling that supports phones, tablets, and wide desktop screens.
* **Dynamic Image Fallbacks**: In-app dynamic SVG generator that creates themed, colorful vector cards for categories and items when physical assets are not loaded on disk.
* **Loading Skeletons**: CSS skeleton structures to preview grids on initial loading.

### 🔑 User Authentication
* **Hash Security**: Secure storage of passwords using Werkzeug hashing.
* **Registration Validation**: Password strength checks (minimum 6 characters, combinations of letters and digits).
* **Reset Recovery**: Simulated email password restoration workflow.

### 🛍 Shopping Experience
* **Advanced Filters**: Real-time filters for Category, Brand, Minimum Customer Rating, Stock Availability, and Price slider ranges.
* **Interactive Cart & Wishlist**: AJAX-driven cart modifications (quantity increases/decreases, removals) without full page reloads.
* **Coupon Discounts**: Auto-validation for coupon tags (e.g. `GIGGLE10` or `WELCOME50`) matching minimum basket conditions.
* **Secure Checkout**: Shipping detail creation and selection (Address book integrations), order verification, and payment options simulation (COD, Card, UPI).

### 📊 Admin Panel Dashboard
* **Sales Analytics**: Live financial indicators including Total Revenue, Monthly Sales, and dynamic CSS bar charts.
* **Product & Category CRUD**: Full management forms to create, read, update, or delete products and categories.
* **Inventory Control**: Low stock warning highlights (displays items with stock level < 10 units).
* **Order Oversight**: Tracker table to update shipping and payment statuses of customer orders.

---

## 📂 Project Structure

```text
GiggleMart/
│
├── database/
│   └── db.py            # DB initialization & seeding script
│
├── models/
│   └── models.py        # SQLAlchemy models (User, Product, Order, etc.)
│
├── routes/
│   ├── admin.py         # Blueprint for Admin Panel CRUD & Analytics
│   ├── auth.py          # Blueprint for login, registration & reset
│   ├── cart_wishlist.py # Blueprint for Cart management & Wishlists
│   ├── checkout.py      # Blueprint for delivery address & order placements
│   └── main.py          # Blueprint for Home, Shop Filters, & Details
│
├── static/
│   ├── css/
│   │   └── style.css    # Premium CSS design styles & Dark mode variables
│   ├── js/
│   │   └── main.js      # Sticky scroll, zoom, tabs, AJAX endpoints
│   └── images/          # Image folders (uses dynamic SVG fallbacks)
│
├── templates/           # Jinja2 layout page views
│   ├── admin/           # Admin analytics, CRUD, and manage orders
│   ├── base.html        # Shell shell including sticky navbar & footer
│   ├── 404.html         # Custom creative error screen
│   └── [others].html    # Login, register, shop, cart, details, dashboard
│
├── app.py               # Main Flask server entry point
├── requirements.txt     # Python system packages list
└── README.md            # Platform installation & walkthrough guide
```

---

## 🛠 Setup & Run Instructions

### 1. Install Dependencies
Run the following command to download core packages (Flask & SQLAlchemy):
```bash
py -m pip install -r requirements.txt
```

### 2. Run the Platform
Start the local Flask development server:
```bash
py app.py
```
This automatically initializes the SQLite schema (`database/gigglemart.db`) and seeds mock data (products, categories, customer account, admin account, coupons).

### 3. Log In to Accounts
Open your browser and navigate to `http://127.0.0.1:5000/login`. You can log in using the following seeded credentials:
* **Customer Account**: `customer@gigglemart.com` / `customer123`
* **Admin Panel Account**: `admin@gigglemart.com` / `admin123`

---

## 🧪 Verification & Testing
To execute the automated unit test suite checking database relationships, data seeds, filtering query parameters, and endpoints:
```bash
py test_app.py
```
