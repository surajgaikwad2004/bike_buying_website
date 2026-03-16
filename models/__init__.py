# Models package
# MongoDB document schemas and helper functions

"""
Collections:
- users: { name, username, email, password, phone, is_admin, wishlist, created_at }
- bikes: { name, brand, type, price, engine_cc, mileage, fuel_type, color, image, description, top_speed, weight, featured, in_stock, specs }
- reviews: { bike_id, user_id, username, rating, title, comment, created_at }
- bookings: { booking_id, user_id, bike_id, bike_name, bike_price, booking_type, name, phone, email, address, preferred_date, color, notes, status, created_at }
- inquiries: { name, email, phone, subject, message, inquiry_type, bike_name, user_id, status, created_at }
"""
