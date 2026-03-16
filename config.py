import os
from datetime import timedelta

class Config:
    # Secret key - ALWAYS set via environment variable in production
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-change-in-production')

    # MongoDB connection - set MONGO_URI env var in production (MongoDB Atlas)
    MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/bike_buying_db')

    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # Upload folder for bike images
    UPLOAD_FOLDER = 'static/images/bikes'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    # Pagination
    BIKES_PER_PAGE = 9

    # Admin credentials
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

    # Razorpay Payment Gateway
    RAZORPAY_KEY_ID     = os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_DEMO_KEY_ID')
    RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', 'rzp_test_DEMO_SECRET')
    PAYMENT_ENABLED     = os.environ.get('PAYMENT_ENABLED', 'false').lower() == 'true'
    BOOKING_DEPOSIT     = 5000  # ₹5,000 token amount


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # Force secure cookies in production
    SESSION_COOKIE_SECURE   = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


config = {
    'development': DevelopmentConfig,
    'production':  ProductionConfig,
    'default':     DevelopmentConfig,
}
