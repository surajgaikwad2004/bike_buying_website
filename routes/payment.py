"""
Payment Routes – Razorpay integration with demo-mode fallback
─────────────────────────────────────────────────────────────
Flow:
  1. POST /payment/create-order   → creates Razorpay order (or demo order)
  2. Razorpay checkout JS opens   → user pays
  3. POST /payment/verify         → verifies signature, saves payment to MongoDB
  4. GET  /payment/success        → success page
  5. GET  /payment/failed         → failure page

MongoDB collection: payments
  { payment_id, razorpay_order_id, razorpay_payment_id, booking_id,
    bike_id, bike_name, user_id, amount, currency, status,
    method, created_at }
"""

import hmac, hashlib, random, string
from datetime import datetime
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, jsonify, current_app)
from extensions import mongo
from bson import ObjectId

payment_bp = Blueprint('payment', __name__)

# ── helpers ────────────────────────────────────────────────────────────────

def _razorpay_client():
    """Return a real Razorpay client if the SDK is installed, else None."""
    try:
        import razorpay
        client = razorpay.Client(
            auth=(current_app.config['RAZORPAY_KEY_ID'],
                  current_app.config['RAZORPAY_KEY_SECRET'])
        )
        return client
    except ImportError:
        return None

def _gen_id(prefix='PAY', n=10):
    return prefix + ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))

def _paise(rupees):
    """Razorpay uses smallest currency unit (paise = 1/100 ₹)."""
    return int(rupees * 100)

# ── routes ─────────────────────────────────────────────────────────────────

@payment_bp.route('/checkout/<bike_id>', methods=['GET'])
def checkout(bike_id):
    """Payment checkout page – shown before Razorpay popup opens."""
    if 'user_id' not in session:
        flash('Please login to proceed to payment!', 'warning')
        return redirect(url_for('auth.login'))

    try:
        bike = mongo.db.bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        flash('Invalid bike!', 'danger')
        return redirect(url_for('bikes.listing'))

    if not bike:
        flash('Bike not found!', 'danger')
        return redirect(url_for('bikes.listing'))

    bike['_id'] = str(bike['_id'])
    deposit      = current_app.config['BOOKING_DEPOSIT']
    key_id       = current_app.config['RAZORPAY_KEY_ID']
    payment_live = current_app.config['PAYMENT_ENABLED']

    return render_template('payment/checkout.html',
                           bike=bike,
                           deposit=deposit,
                           key_id=key_id,
                           payment_live=payment_live)


@payment_bp.route('/create-order', methods=['POST'])
def create_order():
    """
    AJAX: create a Razorpay order and return its details to the frontend.
    Falls back to a demo order when SDK is absent or keys are placeholder.
    """
    if 'user_id' not in session:
        return jsonify({"error": "Login required"}), 401

    data    = request.get_json(silent=True) or request.form
    bike_id = data.get('bike_id', '')
    amount  = int(data.get('amount', current_app.config['BOOKING_DEPOSIT']))

    receipt = _gen_id('RCP', 8)
    client  = _razorpay_client()
    demo    = not current_app.config['PAYMENT_ENABLED']

    if client and not demo:
        # ── Real Razorpay order ──────────────────────────────────────────
        try:
            rz_order = client.order.create({
                "amount":   _paise(amount),
                "currency": "INR",
                "receipt":  receipt,
                "notes":    {"bike_id": bike_id, "user_id": session['user_id']}
            })
            return jsonify({
                "order_id":  rz_order['id'],
                "amount":    rz_order['amount'],
                "currency":  rz_order['currency'],
                "receipt":   receipt,
                "demo":      False
            })
        except Exception as e:
            # Fall through to demo on any API error
            current_app.logger.warning(f"Razorpay API error: {e}")

    # ── Demo / Simulation order ──────────────────────────────────────────
    demo_order_id = 'order_DEMO_' + _gen_id('', 14)
    return jsonify({
        "order_id": demo_order_id,
        "amount":   _paise(amount),
        "currency": "INR",
        "receipt":  receipt,
        "demo":     True
    })


@payment_bp.route('/verify', methods=['POST'])
def verify():
    """
    Verify Razorpay signature (or accept demo payment), persist to MongoDB,
    then redirect to success page.
    """
    if 'user_id' not in session:
        return jsonify({"error": "Login required"}), 401

    data = request.get_json(silent=True) or {}

    rz_order_id   = data.get('razorpay_order_id',   '')
    rz_payment_id = data.get('razorpay_payment_id', '')
    rz_signature  = data.get('razorpay_signature',  '')
    bike_id       = data.get('bike_id', '')
    amount        = data.get('amount', current_app.config['BOOKING_DEPOSIT'])
    booking_id    = data.get('booking_id', '')
    is_demo       = data.get('demo', False) or rz_order_id.startswith('order_DEMO_')

    # ── Signature verification ───────────────────────────────────────────
    verified = False
    if is_demo:
        verified = True          # Demo mode: always pass
    else:
        secret = current_app.config['RAZORPAY_KEY_SECRET'].encode()
        body   = f"{rz_order_id}|{rz_payment_id}".encode()
        digest = hmac.new(secret, body, hashlib.sha256).hexdigest()
        verified = hmac.compare_digest(digest, rz_signature)

    if not verified:
        return jsonify({"status": "failed", "message": "Signature mismatch"}), 400

    # ── Look up bike for display ─────────────────────────────────────────
    try:
        bike = mongo.db.bikes.find_one({"_id": ObjectId(bike_id)})
        bike_name = bike['name'] if bike else 'Unknown Bike'
    except Exception:
        bike_name = 'Unknown Bike'

    # ── Persist payment to MongoDB ───────────────────────────────────────
    payment_doc = {
        "payment_id":          _gen_id('PAY', 10),
        "razorpay_order_id":   rz_order_id,
        "razorpay_payment_id": rz_payment_id if not is_demo else _gen_id('pay_DEMO_', 14),
        "booking_id":          booking_id,
        "bike_id":             bike_id,
        "bike_name":           bike_name,
        "user_id":             session['user_id'],
        "username":            session.get('name', ''),
        "amount":              amount,
        "currency":            "INR",
        "status":              "paid",
        "mode":                "demo" if is_demo else "live",
        "method":              data.get('method', 'card'),
        "created_at":          datetime.now()
    }
    result = mongo.db.payments.insert_one(payment_doc)

    # Update linked booking status to 'paid'
    if booking_id:
        mongo.db.bookings.update_one(
            {"booking_id": booking_id},
            {"$set": {"status": "paid",
                      "payment_id": payment_doc['payment_id']}}
        )

    return jsonify({
        "status":     "success",
        "payment_id": payment_doc['payment_id'],
        "redirect":   url_for('payment.success',
                              payment_id=payment_doc['payment_id'])
    })


@payment_bp.route('/success/<payment_id>')
def success(payment_id):
    """Payment success page."""
    payment = mongo.db.payments.find_one({"payment_id": payment_id})
    if not payment:
        flash('Payment record not found!', 'warning')
        return redirect(url_for('main.index'))

    payment['_id'] = str(payment['_id'])

    # Fetch bike for extra details
    bike = None
    try:
        bike = mongo.db.bikes.find_one({"_id": ObjectId(payment['bike_id'])})
        if bike:
            bike['_id'] = str(bike['_id'])
    except Exception:
        pass

    return render_template('payment/success.html', payment=payment, bike=bike)


@payment_bp.route('/failed')
def failed():
    """Payment failure page."""
    reason = request.args.get('reason', 'Payment was cancelled or failed.')
    return render_template('payment/failed.html', reason=reason)


@payment_bp.route('/history')
def history():
    """User's payment history."""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    payments = list(mongo.db.payments.find(
        {"user_id": session['user_id']}
    ).sort("created_at", -1))

    for p in payments:
        p['_id'] = str(p['_id'])

    return render_template('payment/history.html', payments=payments)
