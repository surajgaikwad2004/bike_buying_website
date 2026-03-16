"""
Bookings Routes - Book/buy a bike
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from extensions import mongo
from bson import ObjectId
from datetime import datetime
import random
import string

bookings_bp = Blueprint('bookings', __name__)

def generate_booking_id():
    """Generate a unique booking ID"""
    return 'BB' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

@bookings_bp.route('/book/<bike_id>', methods=['GET', 'POST'])
def book(bike_id):
    """Book a bike"""
    if 'user_id' not in session:
        flash('Please login to book a bike!', 'warning')
        return redirect(url_for('auth.login', next=url_for('bookings.book', bike_id=bike_id)))
    
    try:
        bike = mongo.db.bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        flash('Invalid bike!', 'danger')
        return redirect(url_for('bikes.listing'))
    
    if not bike:
        flash('Bike not found!', 'danger')
        return redirect(url_for('bikes.listing'))
    
    bike['_id'] = str(bike['_id'])
    
    if request.method == 'POST':
        booking_type = request.form.get('booking_type', 'test_ride')
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        address = request.form.get('address', '').strip()
        preferred_date = request.form.get('preferred_date', '')
        color = request.form.get('color', '')
        notes = request.form.get('notes', '')
        
        if not all([name, phone, email]):
            flash('Please fill all required fields!', 'danger')
            return render_template('bookings/book.html', bike=bike)
        
        booking = {
            "booking_id": generate_booking_id(),
            "user_id": session['user_id'],
            "username": session['name'],
            "bike_id": bike_id,
            "bike_name": bike['name'],
            "bike_brand": bike['brand'],
            "bike_price": bike['price'],
            "booking_type": booking_type,
            "name": name,
            "phone": phone,
            "email": email,
            "address": address,
            "preferred_date": preferred_date,
            "color": color,
            "notes": notes,
            "status": "pending",
            "created_at": datetime.now()
        }
        
        result = mongo.db.bookings.insert_one(booking)
        booking['_id'] = str(result.inserted_id)
        
        flash(f'🎉 Booking confirmed! Your booking ID is {booking["booking_id"]}', 'success')
        return render_template('bookings/confirmation.html', booking=booking, bike=bike)
    
    return render_template('bookings/book.html', bike=bike)

@bookings_bp.route('/my-bookings')
def my_bookings():
    """View user's bookings"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    bookings = list(mongo.db.bookings.find({"user_id": session['user_id']}).sort("created_at", -1))
    for b in bookings:
        b['_id'] = str(b['_id'])
    
    return render_template('bookings/my_bookings.html', bookings=bookings)
