"""
Rental Routes - Bike rental / hire system
==========================================
Features:
  1. Razorpay payment for rentals (deposit collection)
  2. Hourly rental option (hourly/daily toggle)
  3. GPS tracking UI (per-rental live map view)
  4. Rental reviews & ratings (separate from purchase reviews)
"""

import math, random, string, hmac, hashlib
from datetime import datetime, timedelta
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, jsonify, current_app)
from extensions import mongo
from bson import ObjectId

rental_bp = Blueprint('rental', __name__)

# ── helpers ──────────────────────────────────────────────────────────────────

def gen_rental_id():
    return 'RNT' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def calc_days(pickup_str, return_str):
    try:
        d1 = datetime.strptime(pickup_str, '%Y-%m-%d')
        d2 = datetime.strptime(return_str, '%Y-%m-%d')
        return max((d2 - d1).days, 1)
    except Exception:
        return 1

def calc_hours(pickup_dt_str, return_dt_str):
    """Parse datetime strings and return hours (min 1)."""
    try:
        fmt = '%Y-%m-%dT%H:%M'
        d1  = datetime.strptime(pickup_dt_str, fmt)
        d2  = datetime.strptime(return_dt_str,  fmt)
        hrs = math.ceil((d2 - d1).total_seconds() / 3600)
        return max(hrs, 1)
    except Exception:
        return 1

def fake_gps_coords(rental_id):
    """
    In a real system you'd query a GPS API (Traccar, Google Fleet, etc.).
    For demo we generate deterministic coords from rental_id.
    Returns a dict with lat, lng, speed, battery, heading.
    """
    seed  = sum(ord(c) for c in rental_id)
    random.seed(seed)
    # Scatter around Mumbai
    base_lat, base_lng = 19.0760, 72.8777
    lat  = base_lat  + random.uniform(-0.05, 0.05)
    lng  = base_lng  + random.uniform(-0.05, 0.05)
    spd  = random.randint(0, 60)
    bat  = random.randint(20, 100)
    head = random.randint(0, 359)
    random.seed()          # reset
    return {"lat": round(lat, 5), "lng": round(lng, 5),
            "speed": spd, "battery": bat, "heading": head,
            "last_updated": datetime.now().strftime('%H:%M:%S')}

# ── listing ───────────────────────────────────────────────────────────────────

@rental_bp.route('/')
def listing():
    page      = int(request.args.get('page', 1))
    per_page  = 9
    bike_type = request.args.get('type', '')
    max_rate  = request.args.get('max_rate', '')
    search    = request.args.get('search', '')
    mode      = request.args.get('mode', 'daily')   # daily | hourly

    query = {"available_for_rent": True, "available": True}
    if bike_type:
        query['type'] = bike_type
    if max_rate:
        rate_field = 'rate_per_hour' if mode == 'hourly' else 'rate_per_day'
        query[rate_field] = {'$lte': int(max_rate)}
    if search:
        query['$or'] = [
            {'name':  {'$regex': search, '$options': 'i'}},
            {'brand': {'$regex': search, '$options': 'i'}},
        ]

    total       = mongo.db.rental_bikes.count_documents(query)
    total_pages = max(math.ceil(total / per_page), 1)
    skip        = (page - 1) * per_page

    bikes = list(mongo.db.rental_bikes.find(query).skip(skip).limit(per_page))
    for b in bikes:
        b['_id'] = str(b['_id'])

    types = mongo.db.rental_bikes.distinct('type', {'available_for_rent': True})

    return render_template('rental/listing.html',
                           bikes=bikes, types=types,
                           total=total, page=page, total_pages=total_pages,
                           bike_type=bike_type, max_rate=max_rate,
                           search=search, mode=mode)


# ── detail ────────────────────────────────────────────────────────────────────

@rental_bp.route('/bike/<bike_id>')
def detail(bike_id):
    try:
        bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        flash('Bike not found!', 'danger')
        return redirect(url_for('rental.listing'))

    if not bike:
        flash('Bike not found!', 'danger')
        return redirect(url_for('rental.listing'))

    bike['_id'] = str(bike['_id'])

    # Rental reviews (separate collection)
    reviews = list(mongo.db.rental_reviews.find(
        {"bike_id": bike_id}
    ).sort("created_at", -1))
    for r in reviews:
        r['_id'] = str(r['_id'])

    avg_rating = 0
    if reviews:
        avg_rating = sum(r.get('rating', 0) for r in reviews) / len(reviews)

    # Check if current user already reviewed
    user_reviewed = False
    if 'user_id' in session:
        user_reviewed = bool(mongo.db.rental_reviews.find_one(
            {"bike_id": bike_id, "user_id": session['user_id']}
        ))

    similar = list(mongo.db.rental_bikes.find({
        'type': bike.get('type'),
        '_id': {'$ne': ObjectId(bike_id)},
        'available_for_rent': True
    }).limit(4))
    for b in similar:
        b['_id'] = str(b['_id'])

    return render_template('rental/detail.html',
                           bike=bike, reviews=reviews,
                           avg_rating=round(avg_rating, 1),
                           review_count=len(reviews),
                           user_reviewed=user_reviewed,
                           similar=similar)


# ── booking ───────────────────────────────────────────────────────────────────

@rental_bp.route('/book/<bike_id>', methods=['GET', 'POST'])
def book(bike_id):
    if 'user_id' not in session:
        flash('Please login to rent a bike!', 'warning')
        return redirect(url_for('auth.login',
                                next=url_for('rental.book', bike_id=bike_id)))
    try:
        bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        flash('Invalid bike!', 'danger')
        return redirect(url_for('rental.listing'))

    if not bike or not bike.get('available_for_rent') or not bike.get('available'):
        flash('This bike is not available for rent!', 'danger')
        return redirect(url_for('rental.listing'))

    bike['_id'] = str(bike['_id'])

    if request.method == 'POST':
        rental_mode     = request.form.get('rental_mode', 'daily')   # daily | hourly
        name            = request.form.get('name', '').strip()
        phone           = request.form.get('phone', '').strip()
        email           = request.form.get('email', '').strip()
        license_number  = request.form.get('license_number', '').strip()
        pickup_location = request.form.get('pickup_location', '').strip()
        drop_location   = request.form.get('drop_location', '').strip()
        notes           = request.form.get('notes', '')

        if rental_mode == 'hourly':
            pickup_dt   = request.form.get('pickup_datetime', '')
            return_dt   = request.form.get('return_datetime', '')
            hours       = calc_hours(pickup_dt, return_dt)
            rate        = bike.get('rate_per_hour', 100)
            total_amount= hours * rate
            pickup_date = pickup_dt[:10] if pickup_dt else ''
            return_date = return_dt[:10] if return_dt else ''
            days        = 0
        else:
            pickup_date = request.form.get('pickup_date', '')
            return_date = request.form.get('return_date', '')
            hours       = 0
            days        = calc_days(pickup_date, return_date)
            rate        = bike.get('rate_per_day', 500)
            total_amount= days * rate

        deposit = bike.get('deposit_amount', 2000)

        if not all([name, phone, email, pickup_location]):
            flash('Please fill all required fields!', 'danger')
            return render_template('rental/book.html', bike=bike,
                                   tomorrow=(datetime.now()+timedelta(days=1)).strftime('%Y-%m-%d'),
                                   day_after=(datetime.now()+timedelta(days=2)).strftime('%Y-%m-%d'),
                                   today=datetime.now().strftime('%Y-%m-%d'))

        rental = {
            "rental_id":       gen_rental_id(),
            "user_id":         session['user_id'],
            "username":        session.get('name', ''),
            "bike_id":         bike_id,
            "bike_name":       bike.get('name', ''),
            "bike_brand":      bike.get('brand', ''),
            "bike_image":      bike.get('image', ''),
            "rental_mode":     rental_mode,
            "rate_per_day":    bike.get('rate_per_day', 500),
            "rate_per_hour":   bike.get('rate_per_hour', 100),
            "pickup_date":     pickup_date,
            "return_date":     return_date,
            "days":            days,
            "hours":           hours,
            "total_amount":    total_amount,
            "deposit":         deposit,
            "pickup_location": pickup_location,
            "drop_location":   drop_location or pickup_location,
            "name":            name,
            "phone":           phone,
            "email":           email,
            "license_number":  license_number,
            "notes":           notes,
            "status":          "pending",
            "payment_status":  "unpaid",
            "gps_enabled":     True,
            "created_at":      datetime.now()
        }

        result = mongo.db.rentals.insert_one(rental)
        rental['_id'] = str(result.inserted_id)

        # Redirect to rental payment checkout
        return redirect(url_for('rental.payment_checkout',
                                rental_id=rental['rental_id']))

    tomorrow  = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    day_after = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
    today     = datetime.now().strftime('%Y-%m-%d')

    now_dt    = datetime.now().strftime('%Y-%m-%dT%H:%M')
    later_dt  = (datetime.now() + timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M')

    return render_template('rental/book.html', bike=bike,
                           tomorrow=tomorrow, day_after=day_after,
                           today=today, now_dt=now_dt, later_dt=later_dt)


# ── payment checkout ──────────────────────────────────────────────────────────

@rental_bp.route('/payment/<rental_id>')
def payment_checkout(rental_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    rental = mongo.db.rentals.find_one(
        {"rental_id": rental_id, "user_id": session['user_id']}
    )
    if not rental:
        flash('Rental not found!', 'danger')
        return redirect(url_for('rental.my_rentals'))

    rental['_id'] = str(rental['_id'])
    key_id        = current_app.config.get('RAZORPAY_KEY_ID', 'rzp_test_DEMO')
    payment_live  = current_app.config.get('PAYMENT_ENABLED', False)

    return render_template('rental/payment.html',
                           rental=rental, key_id=key_id,
                           payment_live=payment_live)


@rental_bp.route('/payment/create-order', methods=['POST'])
def create_rental_order():
    if 'user_id' not in session:
        return jsonify({"error": "Login required"}), 401

    data      = request.get_json(silent=True) or {}
    rental_id = data.get('rental_id', '')
    amount    = int(data.get('amount', 0))

    rental = mongo.db.rentals.find_one({"rental_id": rental_id})
    if not rental:
        return jsonify({"error": "Rental not found"}), 404

    demo   = not current_app.config.get('PAYMENT_ENABLED', False)
    client = None
    if not demo:
        try:
            import razorpay
            client = razorpay.Client(
                auth=(current_app.config['RAZORPAY_KEY_ID'],
                      current_app.config['RAZORPAY_KEY_SECRET'])
            )
        except ImportError:
            demo = True

    if client and not demo:
        try:
            rz_order = client.order.create({
                "amount":   amount * 100,
                "currency": "INR",
                "receipt":  rental_id,
                "notes":    {"rental_id": rental_id}
            })
            return jsonify({"order_id": rz_order['id'], "amount": rz_order['amount'],
                            "currency": "INR", "demo": False})
        except Exception:
            demo = True

    demo_order_id = 'order_RNLDEMO_' + ''.join(
        random.choices(string.ascii_uppercase + string.digits, k=10))
    return jsonify({"order_id": demo_order_id, "amount": amount * 100,
                    "currency": "INR", "demo": True})


@rental_bp.route('/payment/verify', methods=['POST'])
def verify_rental_payment():
    if 'user_id' not in session:
        return jsonify({"error": "Login required"}), 401

    data      = request.get_json(silent=True) or {}
    rental_id = data.get('rental_id', '')
    is_demo   = data.get('demo', False) or str(data.get('razorpay_order_id','')).startswith('order_RNLDEMO')

    # Signature verification
    verified = is_demo
    if not is_demo:
        secret = current_app.config.get('RAZORPAY_KEY_SECRET', '').encode()
        body   = f"{data.get('razorpay_order_id')}|{data.get('razorpay_payment_id')}".encode()
        digest = hmac.new(secret, body, hashlib.sha256).hexdigest()
        verified = hmac.compare_digest(digest, data.get('razorpay_signature', ''))

    if not verified:
        return jsonify({"status": "failed", "message": "Signature mismatch"}), 400

    mongo.db.rentals.update_one(
        {"rental_id": rental_id},
        {"$set": {
            "payment_status":       "paid",
            "status":               "confirmed",
            "razorpay_order_id":    data.get('razorpay_order_id', ''),
            "razorpay_payment_id":  data.get('razorpay_payment_id',
                                             'pay_DEMO_' + rental_id),
            "payment_mode":         "demo" if is_demo else "live",
            "paid_at":              datetime.now()
        }}
    )

    return jsonify({
        "status":   "success",
        "redirect": url_for('rental.confirmation', rental_id=rental_id)
    })


# ── confirmation ──────────────────────────────────────────────────────────────

@rental_bp.route('/confirmation/<rental_id>')
def confirmation(rental_id):
    rental = mongo.db.rentals.find_one({"rental_id": rental_id})
    if not rental:
        flash('Rental not found!', 'danger')
        return redirect(url_for('rental.listing'))

    rental['_id'] = str(rental['_id'])
    try:
        bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(rental['bike_id'])})
        if bike:
            bike['_id'] = str(bike['_id'])
    except Exception:
        bike = None

    return render_template('rental/confirmation.html', rental=rental, bike=bike)


# ── GPS tracking ──────────────────────────────────────────────────────────────

@rental_bp.route('/track/<rental_id>')
def track(rental_id):
    """GPS tracking page for an active rental."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    rental = mongo.db.rentals.find_one({"rental_id": rental_id})
    if not rental:
        flash('Rental not found!', 'danger')
        return redirect(url_for('rental.my_rentals'))

    # Only owner or admin can track
    if rental['user_id'] != session['user_id'] and not session.get('is_admin'):
        flash('Access denied!', 'danger')
        return redirect(url_for('rental.my_rentals'))

    rental['_id'] = str(rental['_id'])
    gps           = fake_gps_coords(rental_id)

    return render_template('rental/track.html', rental=rental, gps=gps)


@rental_bp.route('/track/live/<rental_id>')
def track_live(rental_id):
    """AJAX: returns live GPS data for polling."""
    gps = fake_gps_coords(rental_id)
    # Add slight drift to simulate movement
    import time
    gps['lat'] += (time.time() % 1 - 0.5) * 0.0005
    gps['lng'] += (time.time() % 1 - 0.5) * 0.0005
    gps['last_updated'] = datetime.now().strftime('%H:%M:%S')
    return jsonify(gps)


# ── reviews ───────────────────────────────────────────────────────────────────

@rental_bp.route('/review/add/<bike_id>', methods=['POST'])
def add_review(bike_id):
    """Add a rental review for a bike."""
    if 'user_id' not in session:
        flash('Please login to leave a review!', 'warning')
        return redirect(url_for('rental.detail', bike_id=bike_id))

    # Check user actually rented this bike
    rented = mongo.db.rentals.find_one({
        "bike_id":  bike_id,
        "user_id":  session['user_id'],
        "status":   {"$in": ["confirmed", "active", "completed"]}
    })
    if not rented:
        flash('You can only review bikes you have rented!', 'warning')
        return redirect(url_for('rental.detail', bike_id=bike_id))

    # One review per user per bike
    existing = mongo.db.rental_reviews.find_one(
        {"bike_id": bike_id, "user_id": session['user_id']}
    )
    if existing:
        flash('You have already reviewed this bike!', 'info')
        return redirect(url_for('rental.detail', bike_id=bike_id))

    rating  = int(request.form.get('rating', 5))
    title   = request.form.get('title', '').strip()
    comment = request.form.get('comment', '').strip()
    tags    = request.form.getlist('tags')   # comfort, speed, value, etc.

    if not comment:
        flash('Please write a review comment!', 'danger')
        return redirect(url_for('rental.detail', bike_id=bike_id))

    mongo.db.rental_reviews.insert_one({
        "bike_id":    bike_id,
        "user_id":    session['user_id'],
        "username":   session.get('name', 'Anonymous'),
        "rental_id":  rented.get('rental_id', ''),
        "rating":     max(1, min(5, rating)),
        "title":      title,
        "comment":    comment,
        "tags":       tags,
        "helpful":    0,
        "created_at": datetime.now()
    })

    # Update bike's aggregate rating
    all_reviews = list(mongo.db.rental_reviews.find({"bike_id": bike_id}))
    avg = sum(r['rating'] for r in all_reviews) / len(all_reviews)
    mongo.db.rental_bikes.update_one(
        {"_id": ObjectId(bike_id)},
        {"$set": {"rating": round(avg, 1), "total_rentals": len(all_reviews)}}
    )

    flash('✅ Review submitted! Thank you.', 'success')
    return redirect(url_for('rental.detail', bike_id=bike_id))


@rental_bp.route('/review/helpful/<review_id>', methods=['POST'])
def mark_helpful(review_id):
    """AJAX: mark a review as helpful."""
    try:
        mongo.db.rental_reviews.update_one(
            {"_id": ObjectId(review_id)},
            {"$inc": {"helpful": 1}}
        )
        return jsonify({"success": True})
    except Exception:
        return jsonify({"success": False}), 400


# ── my rentals ────────────────────────────────────────────────────────────────

@rental_bp.route('/my-rentals')
def my_rentals():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    rentals = list(mongo.db.rentals.find(
        {"user_id": session['user_id']}
    ).sort("created_at", -1))

    for r in rentals:
        r['_id'] = str(r['_id'])

    return render_template('rental/my_rentals.html', rentals=rentals)


@rental_bp.route('/cancel/<rental_id>', methods=['POST'])
def cancel(rental_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    rental = mongo.db.rentals.find_one(
        {"rental_id": rental_id, "user_id": session['user_id']}
    )
    if not rental:
        flash('Rental not found!', 'danger')
        return redirect(url_for('rental.my_rentals'))

    if rental.get('status') not in ('pending', 'confirmed'):
        flash('This rental cannot be cancelled.', 'warning')
        return redirect(url_for('rental.my_rentals'))

    mongo.db.rentals.update_one(
        {"rental_id": rental_id},
        {"$set": {"status": "cancelled"}}
    )
    flash('Rental cancelled successfully.', 'info')
    return redirect(url_for('rental.my_rentals'))


# ── price calculator API ──────────────────────────────────────────────────────

@rental_bp.route('/calculate-price')
def calculate_price():
    bike_id   = request.args.get('bike_id', '')
    mode      = request.args.get('mode', 'daily')
    pickup    = request.args.get('pickup', '')
    ret       = request.args.get('return', '')

    try:
        bike = mongo.db.rental_bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        return jsonify({"error": "Invalid bike"}), 400

    if not bike:
        return jsonify({"error": "Bike not found"}), 404

    if mode == 'hourly':
        units = calc_hours(pickup, ret)
        rate  = bike.get('rate_per_hour', 100)
        label = 'hour(s)'
    else:
        units = calc_days(pickup, ret)
        rate  = bike.get('rate_per_day', 500)
        label = 'day(s)'

    deposit = bike.get('deposit_amount', 2000)
    total   = units * rate

    return jsonify({
        "units": units, "label": label, "rate": rate,
        "total": total, "deposit": deposit, "grand": total + deposit
    })
