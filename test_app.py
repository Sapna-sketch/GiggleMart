import os
import unittest
from app import create_app
from models.models import db, User, Category, Product, Coupon

class TestGiggleMart(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        
        # Create test client
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        self.app_context.pop()

    def test_database_seeding(self):
        # 1. Verify Users were successfully seeded
        admin = User.query.filter_by(email='admin@gigglemart.com').first()
        self.assertIsNotNone(admin)
        self.assertEqual(admin.role, 'admin')
        self.assertTrue(admin.check_password('admin123'))

        customer = User.query.filter_by(email='customer@gigglemart.com').first()
        self.assertIsNotNone(customer)
        self.assertEqual(customer.role, 'customer')
        self.assertTrue(customer.check_password('customer123'))

        # 2. Verify Categories were successfully seeded
        cats = Category.query.all()
        self.assertGreater(len(cats), 0)
        
        # Check specific seeded category
        electronics = Category.query.filter_by(slug='electronics').first()
        self.assertIsNotNone(electronics)
        self.assertEqual(electronics.name, 'Electronics')

        # 3. Verify Products were successfully seeded
        prods = Product.query.all()
        self.assertGreater(len(prods), 0)
        
        gigglebook = Product.query.filter_by(slug='gigglebook-pro-15').first()
        self.assertIsNotNone(gigglebook)
        self.assertEqual(gigglebook.brand, 'GiggleTech')

        # 4. Verify Coupons were successfully seeded
        coupon = Coupon.query.filter_by(code='GIGGLE10').first()
        self.assertIsNotNone(coupon)
        self.assertTrue(coupon.active)

    def test_home_route(self):
        # Verify the home page returns 200 OK
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'GiggleMart', response.data)
        self.assertIn(b'Featured Products', response.data)

    def test_shop_route_filtering(self):
        # Verify the shop page works
        response = self.client.get('/shop')
        self.assertEqual(response.status_code, 200)
        
        # Test Category filter
        response = self.client.get('/shop?category=electronics')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'GiggleBook', response.data)

    def test_product_detail_route(self):
        # Verify the product details view loads
        response = self.client.get('/product/gigglebook-pro-15')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'GiggleBook Pro 15', response.data)

if __name__ == '__main__':
    unittest.main()
