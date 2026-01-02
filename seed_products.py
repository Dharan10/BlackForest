from blackforest import create_app
from blackforest.extensions import db
from blackforest.models import Product

app = create_app()

products = [
    {
        "name": "USB Rubber Ducky",
        "description": "The USB Rubber Ducky is a keystroke injection tool disguised as a generic flash drive. Computers recognize it as a regular keyboard, accepting pre-programmed keystroke payloads at over 1000 words per minute.",
        "price": 49.99,
        "category": "Hardware",
        "image_filename": "ducky.png",
        "stock": 50
    },
    {
        "name": "Flipper Zero",
        "description": "Flipper Zero is a portable multi-tool for pentesters and geeks in a toy-like body. It loves hacking digital stuff, such as radio protocols, access control systems, hardware, and more.",
        "price": 169.00,
        "category": "Hardware",
        "image_filename": "flipper.png",
        "stock": 20
    },
    {
        "name": "WiFi Pineapple",
        "description": "The WiFi Pineapple is a wireless auditing tool that allows network security administrators to conduct penetration tests. It enables users to visualize the wireless landscape and execute advanced attacks.",
        "price": 119.99,
        "category": "Network",
        "image_filename": "pineapple.png",
        "stock": 30
    },
    {
        "name": "Proxmark3",
        "description": "The Proxmark3 is a powerful general purpose RFID tool, the size of a deck of cards, designed to snoop, listen and emulate everything from Low Frequency (125kHz) to High Frequency (13.56MHz) tags.",
        "price": 300.00,
        "category": "RFID",
        "image_filename": "proxmark.png",
        "stock": 15
    },
    {
        "name": "Lockpick Set",
        "description": "A professional-grade lockpick set containing various picks and tension tools. Essential for physical security testing and learning the art of lockpicking.",
        "price": 35.50,
        "category": "Physical",
        "image_filename": "lockpick.png",
        "stock": 100
    },
    {
        "name": "Hacker Hoodie",
        "description": "Stay anonymous and comfortable with this premium quality hoodie. Features a deep hood and hidden pockets for your gadgets. 100% cotton.",
        "price": 59.99,
        "category": "Apparel",
        "image_filename": "hoodie.png",
        "stock": 200
    },
    {
        "name": "Invisibility Cloak",
        "description": "Advanced optical camouflage technology. Renders the wearer nearly invisible to the naked eye. Prototype model, handle with care.",
        "price": 9999.99,
        "category": "Experimental",
        "image_filename": "cloak.png",
        "stock": 1
    },
    {
        "name": "Universal Adapter",
        "description": "Connect anything to anything. This universal adapter supports USB-A, USB-C, HDMI, VGA, Ethernet, and more. A must-have for any field kit.",
        "price": 29.99,
        "category": "Accessories",
        "image_filename": "adapter.png",
        "stock": 75
    }
]

with app.app_context():
    print("Seeding products...")
    for p_data in products:
        # Check if product already exists
        existing = Product.query.filter_by(name=p_data['name']).first()
        if not existing:
            product = Product(**p_data)
            db.session.add(product)
            print(f"Added {p_data['name']}")
        else:
            print(f"Skipped {p_data['name']} (already exists)")
    
    db.session.commit()
    print("Done!")
