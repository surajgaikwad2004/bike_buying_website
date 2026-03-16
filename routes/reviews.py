"""
Reviews Routes - Add and manage bike reviews
"""

from flask import Blueprint, request, redirect, url_for, session, flash
from extensions import mongo
from datetime import datetime

reviews_bp = Blueprint('reviews', __name__)

@reviews_bp.route('/add/<bike_id>', methods=['POST'])
def add_review(bike_id):
    """Add a review for a bike"""
    if 'user_id' not in session:
        flash('Please login to add a review!', 'warning')
        return redirect(url_for('auth.login'))
    
    rating = int(request.form.get('rating', 5))
    title = request.form.get('title', '').strip()
    comment = request.form.get('comment', '').strip()
    
    if not comment:
        flash('Please write a review comment!', 'danger')
        return redirect(url_for('bikes.detail', bike_id=bike_id))
    
    # Check if user already reviewed this bike
    existing = mongo.db.reviews.find_one({
        "bike_id": bike_id,
        "user_id": session['user_id']
    })
    
    if existing:
        flash('You have already reviewed this bike!', 'warning')
        return redirect(url_for('bikes.detail', bike_id=bike_id))
    
    review = {
        "bike_id": bike_id,
        "user_id": session['user_id'],
        "username": session['name'],
        "rating": rating,
        "title": title,
        "comment": comment,
        "created_at": datetime.now()
    }
    
    mongo.db.reviews.insert_one(review)
    flash('Thank you for your review!', 'success')
    return redirect(url_for('bikes.detail', bike_id=bike_id))
