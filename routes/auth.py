"""
Auth Routes - User registration, login, logout
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import mongo
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        username = request.form.get('username', '').strip().lower()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        phone = request.form.get('phone', '').strip()
        
        # Validation
        if not all([name, username, email, password]):
            flash('All fields are required!', 'danger')
            return render_template('auth/register.html')
        
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('auth/register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters!', 'danger')
            return render_template('auth/register.html')
        
        # Check if user exists
        if mongo.db.users.find_one({"$or": [{"username": username}, {"email": email}]}):
            flash('Username or email already exists!', 'danger')
            return render_template('auth/register.html')
        
        # Create user
        user = {
            "name": name,
            "username": username,
            "email": email,
            "password": generate_password_hash(password),
            "phone": phone,
            "is_admin": False,
            "created_at": datetime.now(),
            "wishlist": []
        }
        
        result = mongo.db.users.insert_one(user)
        
        # Auto-login after registration
        session['user_id'] = str(result.inserted_id)
        session['username'] = username
        session['name'] = name
        session['is_admin'] = False
        session.permanent = True
        
        flash(f'Welcome {name}! Your account has been created.', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if 'user_id' in session:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '')
        
        # Find user
        user = mongo.db.users.find_one({"$or": [{"username": username}, {"email": username}]})
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['username'] = user['username']
            session['name'] = user['name']
            session['is_admin'] = user.get('is_admin', False)
            session.permanent = True
            
            flash(f'Welcome back, {user["name"]}!', 'success')
            
            # Redirect admin to admin panel
            if user.get('is_admin'):
                return redirect(url_for('admin.dashboard'))
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    """User logout"""
    name = session.get('name', 'User')
    session.clear()
    flash(f'Goodbye {name}! You have been logged out.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/profile')
def profile():
    """User profile page"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    from bson import ObjectId
    user = mongo.db.users.find_one({"_id": ObjectId(session['user_id'])})
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))
    
    # Get user's bookings
    bookings = list(mongo.db.bookings.find({"user_id": session['user_id']}).sort("created_at", -1))
    for b in bookings:
        b['_id'] = str(b['_id'])
    
    # Get wishlist bikes
    wishlist_ids = user.get('wishlist', [])
    wishlist_bikes = []
    for bid in wishlist_ids:
        try:
            bike = mongo.db.bikes.find_one({"_id": ObjectId(bid)})
            if bike:
                bike['_id'] = str(bike['_id'])
                wishlist_bikes.append(bike)
        except Exception:
            pass
    
    user['_id'] = str(user['_id'])
    
    return render_template('auth/profile.html', user=user, bookings=bookings, wishlist_bikes=wishlist_bikes)
