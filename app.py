"""
Bike Buying Website - Main Application Entry Point
Flask + MongoDB + Blueprint Architecture
"""

from flask import Flask
from extensions import mongo
from config import config
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def seed_database():
    """Seed the database with sample bike data if empty"""
    from extensions import mongo

    if mongo.db.bikes.count_documents({}) == 0:
        sample_bikes = [
            {
                "name": "Royal Enfield Classic 350", "brand": "Royal Enfield", "type": "cruiser",
                "price": 195000, "engine_cc": 349, "mileage": 35, "fuel_type": "Petrol",
                "color": ["Black", "Gunmetal Grey", "Signals Desert Storm"],
                "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=500",
                "description": "The iconic Royal Enfield Classic 350 combines retro styling with modern reliability. Perfect for long highway rides.",
                "top_speed": 130, "weight": 195, "featured": True, "in_stock": True,
                "specs": {"transmission": "5-Speed", "brakes": "Disc/Drum", "seat_height": 805}
            },
            {
                "name": "KTM Duke 390", "brand": "KTM", "type": "sports",
                "price": 310000, "engine_cc": 373, "mileage": 30, "fuel_type": "Petrol",
                "color": ["Orange", "Black", "White"],
                "image": "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?w=500",
                "description": "The KTM Duke 390 is a naked streetfighter that offers thrilling performance for the performance enthusiast.",
                "top_speed": 167, "weight": 163, "featured": True, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 830}
            },
            {
                "name": "Honda CB Shine", "brand": "Honda", "type": "commuter",
                "price": 78000, "engine_cc": 124, "mileage": 65, "fuel_type": "Petrol",
                "color": ["Red", "Blue", "Black"],
                "image": "https://images.unsplash.com/photo-1449426468159-d96dbf08f19f?w=500",
                "description": "Honda CB Shine is the perfect commuter bike with excellent fuel efficiency and smooth performance.",
                "top_speed": 93, "weight": 118, "featured": True, "in_stock": True,
                "specs": {"transmission": "5-Speed", "brakes": "Drum/Drum", "seat_height": 790}
            },
            {
                "name": "Bajaj Pulsar NS200", "brand": "Bajaj", "type": "sports",
                "price": 145000, "engine_cc": 199, "mileage": 35, "fuel_type": "Petrol",
                "color": ["Pewter Grey", "Mirage Black"],
                "image": "https://images.unsplash.com/photo-1547549082-6bc09f2049ae?w=500",
                "description": "The Pulsar NS200 is a naked sports bike with liquid-cooled engine and aggressive styling.",
                "top_speed": 136, "weight": 156, "featured": False, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 800}
            },
            {
                "name": "Hero Splendor Plus", "brand": "Hero", "type": "commuter",
                "price": 72000, "engine_cc": 97, "mileage": 70, "fuel_type": "Petrol",
                "color": ["Black", "Red", "Blue"],
                "image": "https://images.unsplash.com/photo-1558618047-3c7e6ae5a9e5?w=500",
                "description": "India's best-selling bike! The Hero Splendor Plus offers unmatched reliability and fuel economy.",
                "top_speed": 83, "weight": 111, "featured": False, "in_stock": True,
                "specs": {"transmission": "4-Speed", "brakes": "Drum/Drum", "seat_height": 785}
            },
            {
                "name": "Yamaha R15 V4", "brand": "Yamaha", "type": "sports",
                "price": 179000, "engine_cc": 155, "mileage": 40, "fuel_type": "Petrol",
                "color": ["Racing Blue", "Metallic Red", "Dark Knight"],
                "image": "https://images.unsplash.com/photo-1609630875171-b1321377ee65?w=500",
                "description": "The YZF-R15 V4 is a full-faired supersport with MotoGP-inspired design and VVA technology.",
                "top_speed": 142, "weight": 142, "featured": True, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 823}
            },
            {
                "name": "Suzuki Hayabusa", "brand": "Suzuki", "type": "sports",
                "price": 1685000, "engine_cc": 1340, "mileage": 15, "fuel_type": "Petrol",
                "color": ["Glass Sparkle Black", "Candy Burning Red"],
                "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=500",
                "description": "The legendary Hayabusa - the ultimate supersport motorcycle with iconic styling and blistering performance.",
                "top_speed": 299, "weight": 264, "featured": True, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 800}
            },
            {
                "name": "Royal Enfield Himalayan", "brand": "Royal Enfield", "type": "adventure",
                "price": 215000, "engine_cc": 411, "mileage": 30, "fuel_type": "Petrol",
                "color": ["Gravel Grey", "Rock Red", "Slate"],
                "image": "https://images.unsplash.com/photo-1591637333184-19aa84b3e01f?w=500",
                "description": "Built for adventure, the Himalayan is your trusted companion for off-road exploration and mountain trails.",
                "top_speed": 130, "weight": 199, "featured": False, "in_stock": True,
                "specs": {"transmission": "5-Speed", "brakes": "Disc/Disc", "seat_height": 800}
            },
            {
                "name": "TVS Apache RTR 200", "brand": "TVS", "type": "sports",
                "price": 138000, "engine_cc": 197, "mileage": 35, "fuel_type": "Petrol",
                "color": ["Pearl White", "Matte Black"],
                "image": "https://images.unsplash.com/photo-1547549082-6bc09f2049ae?w=500",
                "description": "The Apache RTR 200 4V is a track-bred naked sports bike with Race Tuned Fuel Injection.",
                "top_speed": 127, "weight": 153, "featured": False, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 800}
            },
            {
                "name": "Kawasaki Ninja 400", "brand": "Kawasaki", "type": "sports",
                "price": 530000, "engine_cc": 399, "mileage": 25, "fuel_type": "Petrol",
                "color": ["Lime Green", "Pearl Blizzard White"],
                "image": "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?w=500",
                "description": "The Ninja 400 offers Supersport performance in a lightweight package.",
                "top_speed": 180, "weight": 167, "featured": False, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 785}
            },
            {
                "name": "Honda Activa 6G", "brand": "Honda", "type": "scooter",
                "price": 75000, "engine_cc": 109, "mileage": 60, "fuel_type": "Petrol",
                "color": ["Pearl Amazing White", "Rebel Red", "Midnight Blue"],
                "image": "https://images.unsplash.com/photo-1449426468159-d96dbf08f19f?w=500",
                "description": "India's most loved scooter! The Activa 6G combines style, comfort, and fuel efficiency.",
                "top_speed": 83, "weight": 107, "featured": False, "in_stock": True,
                "specs": {"transmission": "CVT", "brakes": "Drum/Drum", "seat_height": 765}
            },
            {
                "name": "Ducati Panigale V4", "brand": "Ducati", "type": "sports",
                "price": 2650000, "engine_cc": 1103, "mileage": 12, "fuel_type": "Petrol",
                "color": ["Ducati Red", "Winter Test Livery"],
                "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=500",
                "description": "The pinnacle of Italian engineering, the Panigale V4 brings MotoGP technology to the road.",
                "top_speed": 300, "weight": 175, "featured": True, "in_stock": True,
                "specs": {"transmission": "6-Speed", "brakes": "Disc/Disc", "seat_height": 830}
            }
        ]
        mongo.db.bikes.insert_many(sample_bikes)
        print("✅ Sample bikes seeded successfully!")

    # Create admin user if not exists
    from werkzeug.security import generate_password_hash
    if not mongo.db.users.find_one({"username": "admin"}):
        mongo.db.users.insert_one({
            "username": "admin",
            "email": "admin@bikebazaar.com",
            "password": generate_password_hash("admin123"),
            "is_admin": True,
            "name": "Administrator"
        })
        print("✅ Admin user created!")


def seed_rental_bikes():
    """Seed rental_bikes collection if empty."""
    from extensions import mongo
    if mongo.db.rental_bikes.count_documents({}) > 0:
        return

    rental_data = [
        {
            "name": "Honda CB Shine", "brand": "Honda", "type": "commuter",
            "engine_cc": 124, "mileage": 65, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1449426468159-d96dbf08f19f?w=500",
            "description": "Perfect city commuter. Fuel-efficient and easy to ride for beginners.",
            "rate_per_day": 400, "rate_per_hour": 60,
            "deposit_amount": 1500, "min_days": 1, "max_days": 30,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Mumbai Central", "Andheri", "Bandra", "Dadar"],
            "color": ["Red", "Blue", "Black"],
            "top_speed": 93, "weight": 118,
            "rental_rules": [
                "Valid driving licence required",
                "Age 18+ only",
                "Helmet provided free",
                "Full tank at pickup, return with full tank"
            ],
            "features": ["Disc Brake", "Electric Start", "Alloy Wheels"],
            "rating": 4.3, "total_rentals": 128
        },
        {
            "name": "Royal Enfield Classic 350", "brand": "Royal Enfield", "type": "cruiser",
            "engine_cc": 349, "mileage": 35, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=500",
            "description": "Iconic retro cruiser. Ideal for weekend getaways and highway rides.",
            "rate_per_day": 1200, "rate_per_hour": 180,
            "deposit_amount": 5000, "min_days": 1, "max_days": 15,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Mumbai Central", "Pune Station", "Lonavala"],
            "color": ["Black", "Gunmetal Grey"],
            "top_speed": 130, "weight": 195,
            "rental_rules": [
                "Valid driving licence required",
                "Age 21+ only",
                "Security deposit via card hold",
                "No off-road usage"
            ],
            "features": ["Halogen Headlamp", "Twin Downtube Spine Frame", "USB Charging"],
            "rating": 4.7, "total_rentals": 89
        },
        {
            "name": "KTM Duke 390", "brand": "KTM", "type": "sports",
            "engine_cc": 373, "mileage": 30, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?w=500",
            "description": "High-performance naked sports bike for thrill-seekers.",
            "rate_per_day": 1800, "rate_per_hour": 280,
            "deposit_amount": 8000, "min_days": 1, "max_days": 7,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Andheri", "Bandra"],
            "color": ["Orange", "Black"],
            "top_speed": 167, "weight": 163,
            "rental_rules": [
                "Age 23+ required",
                "Minimum 3 years riding experience",
                "Valid licence mandatory",
                "Insurance included"
            ],
            "features": ["TFT Display", "Cornering ABS", "Quickshifter+", "LED Lighting"],
            "rating": 4.8, "total_rentals": 52
        },
        {
            "name": "Honda Activa 6G", "brand": "Honda", "type": "scooter",
            "engine_cc": 109, "mileage": 60, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1449426468159-d96dbf08f19f?w=500",
            "description": "India's favourite scooter. Automatic and beginner-friendly.",
            "rate_per_day": 300, "rate_per_hour": 50,
            "deposit_amount": 1000, "min_days": 1, "max_days": 30,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Mumbai Central", "Andheri", "Bandra", "Dadar", "Thane"],
            "color": ["White", "Red", "Blue"],
            "top_speed": 83, "weight": 107,
            "rental_rules": [
                "Valid licence required (even for scooters)",
                "Age 18+",
                "Helmet mandatory",
                "Under-seat storage available"
            ],
            "features": ["Silent Start", "External Fuel Lid", "Honda Eco Technology"],
            "rating": 4.5, "total_rentals": 215
        },
        {
            "name": "Bajaj Pulsar NS200", "brand": "Bajaj", "type": "sports",
            "engine_cc": 199, "mileage": 35, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1547549082-6bc09f2049ae?w=500",
            "description": "Sporty naked bike with liquid-cooled engine. Great for city + highway.",
            "rate_per_day": 900, "rate_per_hour": 140,
            "deposit_amount": 4000, "min_days": 1, "max_days": 10,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Pune Station", "Hinjewadi", "Wakad"],
            "color": ["Pewter Grey", "Mirage Black"],
            "top_speed": 136, "weight": 156,
            "rental_rules": [
                "Age 20+ required",
                "Valid licence mandatory",
                "No pillion allowed without prior approval"
            ],
            "features": ["Liquid Cooling", "LED DRL", "Digital Console", "Clip-on Handlebars"],
            "rating": 4.4, "total_rentals": 74
        },
        {
            "name": "Royal Enfield Himalayan", "brand": "Royal Enfield", "type": "adventure",
            "engine_cc": 411, "mileage": 30, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1591637333184-19aa84b3e01f?w=500",
            "description": "Built for adventure. Tackle mountain trails, highways and everything between.",
            "rate_per_day": 1500, "rate_per_hour": 220,
            "deposit_amount": 6000, "min_days": 2, "max_days": 20,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Manali Base", "Shimla", "Spiti Valley Entry"],
            "color": ["Gravel Grey", "Rock Red"],
            "top_speed": 130, "weight": 199,
            "rental_rules": [
                "Age 21+ required",
                "Off-road experience preferred",
                "GPS tracker installed on bike",
                "Emergency contact mandatory",
                "Riding gear recommended"
            ],
            "features": ["Switchable ABS", "Tripper Navigation", "Long Travel Suspension", "Bash Plate"],
            "rating": 4.9, "total_rentals": 41
        },
        {
            "name": "Yamaha R15 V4", "brand": "Yamaha", "type": "sports",
            "engine_cc": 155, "mileage": 40, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1609630875171-b1321377ee65?w=500",
            "description": "Full-faired supersport. MotoGP-inspired design for track-day enthusiasts.",
            "rate_per_day": 1100, "rate_per_hour": 170,
            "deposit_amount": 5000, "min_days": 1, "max_days": 7,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Bengaluru Koramangala", "Indiranagar", "Whitefield"],
            "color": ["Racing Blue", "Dark Knight"],
            "top_speed": 142, "weight": 142,
            "rental_rules": [
                "Age 21+",
                "Sport riding experience required",
                "Riding gear mandatory (jacket + gloves)",
                "Deposit held on card"
            ],
            "features": ["VVA Technology", "Traction Control", "Assist & Slipper Clutch", "Full LED"],
            "rating": 4.6, "total_rentals": 63
        },
        {
            "name": "Hero Splendor Plus", "brand": "Hero", "type": "commuter",
            "engine_cc": 97, "mileage": 70, "fuel_type": "Petrol",
            "image": "https://images.unsplash.com/photo-1558618047-3c7e6ae5a9e5?w=500",
            "description": "India's most fuel-efficient commuter. Great for daily city use.",
            "rate_per_day": 250, "rate_per_hour": 40,
            "deposit_amount": 800, "min_days": 1, "max_days": 30,
            "available_for_rent": True, "available": True,
            "pickup_locations": ["Delhi Connaught Place", "Karol Bagh", "Lajpat Nagar", "Noida Sector 18"],
            "color": ["Black", "Red"],
            "top_speed": 83, "weight": 111,
            "rental_rules": [
                "Valid licence required",
                "Age 18+",
                "Helmet provided"
            ],
            "features": ["i3S Technology", "Side Stand Indicator", "Integrated Braking System"],
            "rating": 4.2, "total_rentals": 302
        },
    ]

    mongo.db.rental_bikes.insert_many(rental_data)
    print("✅ Rental bikes seeded!")


# Create the app instance


def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)

    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
        if config_name not in config:
            config_name = 'default'

    app.config.from_object(config[config_name])
    mongo.init_app(app)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.bikes import bikes_bp
    from routes.admin import admin_bp
    from routes.wishlist import wishlist_bp
    from routes.bookings import bookings_bp
    from routes.inquiries import inquiries_bp
    from routes.reviews import reviews_bp
    from routes.payment import payment_bp
    from routes.rental import rental_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(bikes_bp, url_prefix='/bikes')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(wishlist_bp, url_prefix='/wishlist')
    app.register_blueprint(bookings_bp, url_prefix='/bookings')
    app.register_blueprint(inquiries_bp, url_prefix='/inquiries')
    app.register_blueprint(reviews_bp, url_prefix='/reviews')
    app.register_blueprint(payment_bp, url_prefix='/payment')
    app.register_blueprint(rental_bp, url_prefix='/rental')

    with app.app_context():
        seed_database()
        seed_rental_bikes()

    return app


# Create the app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
