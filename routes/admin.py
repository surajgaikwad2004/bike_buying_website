"""
Admin Routes - Admin panel for managing bikes, users, bookings
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from extensions import mongo
from bson import ObjectId
from datetime import datetime
from functools import wraps

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash('Admin access required!', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/')
@admin_required
def dashboard():
    """Admin dashboard with stats"""
    stats = {
        "total_bikes": mongo.db.bikes.count_documents({}),
        "total_users": mongo.db.users.count_documents({"is_admin": {"$ne": True}}),
        "total_bookings": mongo.db.bookings.count_documents({}),
        "pending_bookings": mongo.db.bookings.count_documents({"status": "pending"}),
        "total_reviews": mongo.db.reviews.count_documents({}),
        "new_inquiries": mongo.db.inquiries.count_documents({"status": "new"}),
        "total_payments": mongo.db.payments.count_documents({"status": "paid"}),
        "revenue": sum(p.get('amount', 0) for p in mongo.db.payments.find({"status": "paid"}, {"amount": 1})),
    }
    
    # Recent bookings
    recent_bookings = list(mongo.db.bookings.find().sort("created_at", -1).limit(5))
    for b in recent_bookings:
        b['_id'] = str(b['_id'])
    
    # Recent inquiries
    recent_inquiries = list(mongo.db.inquiries.find().sort("created_at", -1).limit(5))
    for i in recent_inquiries:
        i['_id'] = str(i['_id'])
    
    return render_template('admin/dashboard.html', stats=stats, 
                           recent_bookings=recent_bookings,
                           recent_inquiries=recent_inquiries)

# ---- BIKE MANAGEMENT ----

@admin_bp.route('/bikes')
@admin_required
def bikes():
    """List all bikes"""
    all_bikes = list(mongo.db.bikes.find().sort("name", 1))
    for bike in all_bikes:
        bike['_id'] = str(bike['_id'])
    return render_template('admin/bikes.html', bikes=all_bikes)

@admin_bp.route('/bikes/add', methods=['GET', 'POST'])
@admin_required
def add_bike():
    """Add a new bike"""
    if request.method == 'POST':
        try:
            colors_raw = request.form.get('color', '')
            colors = [c.strip() for c in colors_raw.split(',') if c.strip()]
            
            bike = {
                "name": request.form.get('name', '').strip(),
                "brand": request.form.get('brand', '').strip(),
                "type": request.form.get('type', '').strip(),
                "price": int(request.form.get('price', 0)),
                "engine_cc": int(request.form.get('engine_cc', 0)),
                "mileage": int(request.form.get('mileage', 0)),
                "fuel_type": request.form.get('fuel_type', 'Petrol'),
                "color": colors,
                "image": request.form.get('image', '').strip(),
                "description": request.form.get('description', '').strip(),
                "top_speed": int(request.form.get('top_speed', 0)),
                "weight": int(request.form.get('weight', 0)),
                "featured": 'featured' in request.form,
                "in_stock": 'in_stock' in request.form,
                "specs": {
                    "transmission": request.form.get('transmission', ''),
                    "brakes": request.form.get('brakes', ''),
                    "seat_height": int(request.form.get('seat_height', 0))
                },
                "created_at": datetime.now()
            }
            
            mongo.db.bikes.insert_one(bike)
            flash('✅ Bike added successfully!', 'success')
            return redirect(url_for('admin.bikes'))
        except Exception as e:
            flash(f'Error adding bike: {str(e)}', 'danger')
    
    return render_template('admin/bike_form.html', bike=None, action='Add')

@admin_bp.route('/bikes/edit/<bike_id>', methods=['GET', 'POST'])
@admin_required
def edit_bike(bike_id):
    """Edit a bike"""
    try:
        bike = mongo.db.bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        flash('Bike not found!', 'danger')
        return redirect(url_for('admin.bikes'))
    
    if not bike:
        flash('Bike not found!', 'danger')
        return redirect(url_for('admin.bikes'))
    
    bike['_id'] = str(bike['_id'])
    
    if request.method == 'POST':
        try:
            colors_raw = request.form.get('color', '')
            colors = [c.strip() for c in colors_raw.split(',') if c.strip()]
            
            update_data = {
                "name": request.form.get('name', '').strip(),
                "brand": request.form.get('brand', '').strip(),
                "type": request.form.get('type', '').strip(),
                "price": int(request.form.get('price', 0)),
                "engine_cc": int(request.form.get('engine_cc', 0)),
                "mileage": int(request.form.get('mileage', 0)),
                "fuel_type": request.form.get('fuel_type', 'Petrol'),
                "color": colors,
                "image": request.form.get('image', '').strip(),
                "description": request.form.get('description', '').strip(),
                "top_speed": int(request.form.get('top_speed', 0)),
                "weight": int(request.form.get('weight', 0)),
                "featured": 'featured' in request.form,
                "in_stock": 'in_stock' in request.form,
                "specs": {
                    "transmission": request.form.get('transmission', ''),
                    "brakes": request.form.get('brakes', ''),
                    "seat_height": int(request.form.get('seat_height', 0))
                }
            }
            
            mongo.db.bikes.update_one({"_id": ObjectId(bike_id)}, {"$set": update_data})
            flash('✅ Bike updated successfully!', 'success')
            return redirect(url_for('admin.bikes'))
        except Exception as e:
            flash(f'Error updating bike: {str(e)}', 'danger')
    
    return render_template('admin/bike_form.html', bike=bike, action='Edit')

@admin_bp.route('/bikes/delete/<bike_id>', methods=['POST'])
@admin_required
def delete_bike(bike_id):
    """Delete a bike"""
    try:
        mongo.db.bikes.delete_one({"_id": ObjectId(bike_id)})
        flash('✅ Bike deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting bike: {str(e)}', 'danger')
    return redirect(url_for('admin.bikes'))

# ---- USER MANAGEMENT ----

@admin_bp.route('/users')
@admin_required
def users():
    """List all users"""
    all_users = list(mongo.db.users.find({"is_admin": {"$ne": True}}).sort("created_at", -1))
    for user in all_users:
        user['_id'] = str(user['_id'])
    return render_template('admin/users.html', users=all_users)

# ---- BOOKING MANAGEMENT ----

@admin_bp.route('/bookings')
@admin_required
def bookings():
    """List all bookings"""
    all_bookings = list(mongo.db.bookings.find().sort("created_at", -1))
    for b in all_bookings:
        b['_id'] = str(b['_id'])
    return render_template('admin/bookings.html', bookings=all_bookings)

@admin_bp.route('/bookings/update-status/<booking_id>', methods=['POST'])
@admin_required
def update_booking_status(booking_id):
    """Update booking status"""
    status = request.form.get('status')
    mongo.db.bookings.update_one(
        {"_id": ObjectId(booking_id)},
        {"$set": {"status": status}}
    )
    flash('Booking status updated!', 'success')
    return redirect(url_for('admin.bookings'))

# ---- INQUIRY MANAGEMENT ----

@admin_bp.route('/inquiries')
@admin_required
def inquiries():
    """List all inquiries"""
    all_inquiries = list(mongo.db.inquiries.find().sort("created_at", -1))
    for i in all_inquiries:
        i['_id'] = str(i['_id'])
    return render_template('admin/inquiries.html', inquiries=all_inquiries)

@admin_bp.route('/inquiries/mark-read/<inquiry_id>', methods=['POST'])
@admin_required
def mark_inquiry_read(inquiry_id):
    mongo.db.inquiries.update_one(
        {"_id": ObjectId(inquiry_id)},
        {"$set": {"status": "read"}}
    )
    return redirect(url_for('admin.inquiries'))

# ---- PAYMENT MANAGEMENT ----

@admin_bp.route('/payments')
@admin_required
def payments():
    """List all payments"""
    all_payments = list(mongo.db.payments.find().sort("created_at", -1))
    total_revenue = sum(p.get('amount', 0) for p in all_payments if p.get('status') == 'paid')
    for p in all_payments:
        p['_id'] = str(p['_id'])
    return render_template('admin/payments.html',
                           payments=all_payments,
                           total_revenue=total_revenue)

@admin_bp.route('/payments/refund/<payment_id>', methods=['POST'])
@admin_required
def refund_payment(payment_id):
    """Mark a payment as refunded"""
    mongo.db.payments.update_one(
        {"payment_id": payment_id},
        {"$set": {"status": "refunded"}}
    )
    flash(f'Payment {payment_id} marked as refunded.', 'success')
    return redirect(url_for('admin.payments'))

# ---- RENTAL MANAGEMENT ----

@admin_bp.route('/rentals')
@admin_required
def rentals():
    """List all rentals"""
    all_rentals = list(mongo.db.rentals.find().sort("created_at", -1))
    for r in all_rentals:
        r['_id'] = str(r['_id'])
    total_revenue = sum(r.get('total_amount', 0) for r in all_rentals if r.get('status') not in ('cancelled',))
    return render_template('admin/rentals.html', rentals=all_rentals, total_revenue=total_revenue)

@admin_bp.route('/rentals/update/<rental_id>', methods=['POST'])
@admin_required
def update_rental(rental_id):
    """Update rental status"""
    status = request.form.get('status')
    mongo.db.rentals.update_one({"rental_id": rental_id}, {"$set": {"status": status}})
    flash('Rental status updated!', 'success')
    return redirect(url_for('admin.rentals'))

@admin_bp.route('/rental-bikes')
@admin_required
def rental_bikes():
    """List bikes available for rent"""
    bikes = list(mongo.db.rental_bikes.find().sort("name", 1))
    for b in bikes:
        b['_id'] = str(b['_id'])
    return render_template('admin/rental_bikes.html', bikes=bikes)

@admin_bp.route('/rental-bikes/toggle/<bike_id>', methods=['POST'])
@admin_required
def toggle_rental_bike(bike_id):
    """Toggle bike availability for rental"""
    bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(bike_id)})
    if bike:
        new_status = not bike.get('available', True)
        mongo.db.rental_bikes.update_one(
            {"_id": ObjectId(bike_id)},
            {"$set": {"available": new_status}}
        )
        flash('Bike availability updated!', 'success')
    return redirect(url_for('admin.rental_bikes'))


@admin_bp.route('/rental-bikes/add', methods=['GET', 'POST'])
@admin_required
def add_rental_bike():
    if request.method == 'POST':
        locations = [l.strip() for l in request.form.get('pickup_locations','').split(',') if l.strip()]
        features  = [f.strip() for f in request.form.get('features','').split(',') if f.strip()]
        rules     = [r.strip() for r in request.form.get('rental_rules','').splitlines() if r.strip()]

        name  = request.form.get('name','').strip()
        brand = request.form.get('brand','').strip()
        if not name or not brand:
            flash('Name and Brand are required!', 'danger')
            return render_template('admin/rental_bike_form.html', bike=None, action='Add')

        mongo.db.rental_bikes.insert_one({
            "name":              name,
            "brand":             brand,
            "type":              request.form.get('type','commuter'),
            "engine_cc":         int(request.form.get('engine_cc', 100) or 100),
            "mileage":           int(request.form.get('mileage', 40) or 40),
            "fuel_type":         request.form.get('fuel_type','Petrol'),
            "top_speed":         int(request.form.get('top_speed', 80) or 80),
            "weight":            int(request.form.get('weight', 120) or 120),
            "image":             request.form.get('image','').strip(),
            "description":       request.form.get('description','').strip(),
            "rate_per_day":      int(request.form.get('rate_per_day', 500) or 500),
            "rate_per_hour":     int(request.form.get('rate_per_hour', 80) or 80),
            "deposit_amount":    int(request.form.get('deposit_amount', 2000) or 2000),
            "min_days":          int(request.form.get('min_days', 1) or 1),
            "max_days":          int(request.form.get('max_days', 30) or 30),
            "pickup_locations":  locations,
            "features":          features,
            "rental_rules":      rules,
            "available_for_rent": True,
            "available":         True,
            "rating":            0.0,
            "total_rentals":     0,
            "created_at":        datetime.now()
        })
        flash(f'✅ "{name}" added to rental fleet!', 'success')
        return redirect(url_for('admin.rental_bikes'))

    return render_template('admin/rental_bike_form.html', bike=None, action='Add')


@admin_bp.route('/rental-bikes/edit/<bike_id>', methods=['GET', 'POST'])
@admin_required
def edit_rental_bike(bike_id):
    try:
        bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        flash('Bike not found!', 'danger')
        return redirect(url_for('admin.rental_bikes'))

    if not bike:
        flash('Bike not found!', 'danger')
        return redirect(url_for('admin.rental_bikes'))

    bike['_id'] = str(bike['_id'])

    if request.method == 'POST':
        locations = [l.strip() for l in request.form.get('pickup_locations','').split(',') if l.strip()]
        features  = [f.strip() for f in request.form.get('features','').split(',') if f.strip()]
        rules     = [r.strip() for r in request.form.get('rental_rules','').splitlines() if r.strip()]

        mongo.db.rental_bikes.update_one(
            {"_id": ObjectId(bike_id)},
            {"$set": {
                "name":             request.form.get('name','').strip(),
                "brand":            request.form.get('brand','').strip(),
                "type":             request.form.get('type','commuter'),
                "engine_cc":        int(request.form.get('engine_cc', 100) or 100),
                "mileage":          int(request.form.get('mileage', 40) or 40),
                "fuel_type":        request.form.get('fuel_type','Petrol'),
                "top_speed":        int(request.form.get('top_speed', 80) or 80),
                "weight":           int(request.form.get('weight', 120) or 120),
                "image":            request.form.get('image','').strip(),
                "description":      request.form.get('description','').strip(),
                "rate_per_day":     int(request.form.get('rate_per_day', 500) or 500),
                "rate_per_hour":    int(request.form.get('rate_per_hour', 80) or 80),
                "deposit_amount":   int(request.form.get('deposit_amount', 2000) or 2000),
                "min_days":         int(request.form.get('min_days', 1) or 1),
                "max_days":         int(request.form.get('max_days', 30) or 30),
                "pickup_locations": locations,
                "features":         features,
                "rental_rules":     rules,
                "updated_at":       datetime.now()
            }}
        )
        flash('✅ Rental bike updated!', 'success')
        return redirect(url_for('admin.rental_bikes'))

    return render_template('admin/rental_bike_form.html', bike=bike, action='Edit')


@admin_bp.route('/rental-bikes/delete/<bike_id>', methods=['POST'])
@admin_required
def delete_rental_bike(bike_id):
    try:
        bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(bike_id)})
        if bike:
            mongo.db.rental_bikes.delete_one({"_id": ObjectId(bike_id)})
            flash(f'🗑️ "{bike["name"]}" deleted from rental fleet.', 'success')
        else:
            flash('Bike not found!', 'danger')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    return redirect(url_for('admin.rental_bikes'))
