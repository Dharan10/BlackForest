from blackforest import create_app
from blackforest.extensions import db
from blackforest.models import User, Product, Order, OrderItem
import hashlib
import os

app = create_app()

def seed():
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Check if data exists
        if User.query.first():
            print("Database already seeded.")
            return

        print("Seeding database...")

        # Users
        # Admin
        admin = User(
            username='admin',
            email='admin@blackforest.local',
            password_hash=hashlib.md5('admin123'.encode()).hexdigest(), # Weak hash
            role='admin',
            address='123 Admin St, Root City'
        )
        
        # Normal User
        user1 = User(
            username='alice',
            email='alice@example.com',
            password_hash=hashlib.md5('password'.encode()).hexdigest(),
            role='user',
            address='456 User Lane, Web Town'
        )
        
        db.session.add(admin)
        db.session.add(user1)
        
        # Products
        p1 = Product(name='Invisibility Cloak', description='<p>Perfect for sneaking around. 100% stealth guaranteed.</p>', price=999.99, image_filename='cloak.png', category='Stealth')
        p2 = Product(name='Lock Picking Set', description='Professional grade tools. For educational purposes only.', price=29.50, image_filename='lockpick.png', category='Tools')
        p3 = Product(name='USB Rubber Ducky', description='Quack quack. Inject keystrokes at lightning speed.', price=45.00, image_filename='ducky.png', category='Gadgets')
        p4 = Product(name='Hacker Hoodie', description='Standard issue black hoodie. Comes with hood.', price=55.00, image_filename='hoodie.png', category='Apparel')
        p5 = Product(name='WiFi Pineapple', description='The standard for WiFi auditing. dominate the airwaves.', price=199.99, image_filename='pineapple.png', category='Network')
        p6 = Product(name='Flipper Zero', description='Multi-tool device for geeks. Tamagotchi for hackers.', price=169.00, image_filename='flipper.png', category='Gadgets')
        p7 = Product(name='Proxmark3', description='The swiss army knife of RFID research.', price=300.00, image_filename='proxmark.png', category='Hardware')
        p8 = Product(name='Alfa WiFi Adapter', description='High gain USB Wi-Fi adapter. Monitor mode supported.', price=39.99, image_filename='adapter.png', category='Network')
        
        db.session.add_all([p1, p2, p3, p4, p5, p6, p7, p8])
        db.session.commit()
        
        # Orders
        # Order 1
        o1 = Order(user_id=user1.id, total_price=1029.49, status='Shipped')
        db.session.add(o1)
        db.session.commit()
        
        oi1 = OrderItem(order_id=o1.id, product_id=p1.id, quantity=1, unit_price=999.99)
        oi2 = OrderItem(order_id=o1.id, product_id=p2.id, quantity=1, unit_price=29.50)
        db.session.add_all([oi1, oi2])
        
        # Order 2
        o2 = Order(user_id=user1.id, total_price=169.00, status='Processing')
        db.session.add(o2)
        db.session.commit()
        
        oi3 = OrderItem(order_id=o2.id, product_id=p6.id, quantity=1, unit_price=169.00)
        db.session.add(oi3)

        db.session.commit()
        
        # Create dummy invoice files
        invoice_dir = os.path.join(app.root_path, 'static/invoices')
        os.makedirs(invoice_dir, exist_ok=True)
        
        with open(os.path.join(invoice_dir, f'invoice_{o1.id}.pdf'), 'w') as f:
            f.write("This is a dummy invoice file for Order #1.")
            
        with open(os.path.join(invoice_dir, f'invoice_{o2.id}.pdf'), 'w') as f:
            f.write("This is a dummy invoice file for Order #2.")
            
        # Create uploads dir
        os.makedirs(os.path.join(app.root_path, 'static/uploads'), exist_ok=True)

        print("Seeding complete.")

if __name__ == '__main__':
    seed()
