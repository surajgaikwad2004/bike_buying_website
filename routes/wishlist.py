"""
Wishlist Routes - Save/remove bikes from wishlist
"""

from flask import Blueprint, redirect, url_for, session, flash, jsonify, request
from extensions import mongo
from bson import ObjectId

wishlist_bp = Blueprint('wishlist', __name__)

@wishlist_bp.route('/toggle/<bike_id>', methods=['POST'])
def toggle(bike_id):
    """Toggle bike in wishlist"""
    if 'user_id' not in session:
        return jsonify({"error": "Login required", "redirect": url_for('auth.login')}), 401
    
    user = mongo.db.users.find_one({"_id": ObjectId(session['user_id'])})
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    wishlist = user.get('wishlist', [])
    
    if bike_id in wishlist:
        # Remove from wishlist
        mongo.db.users.update_one(
            {"_id": ObjectId(session['user_id'])},
            {"$pull": {"wishlist": bike_id}}
        )
        return jsonify({"status": "removed", "message": "Removed from wishlist"})
    else:
        # Add to wishlist
        mongo.db.users.update_one(
            {"_id": ObjectId(session['user_id'])},
            {"$addToSet": {"wishlist": bike_id}}
        )
        return jsonify({"status": "added", "message": "Added to wishlist"})

@wishlist_bp.route('/')
def view_wishlist():
    """View wishlist page"""
    from flask import render_template
    if 'user_id' not in session:
        flash('Please login to view wishlist!', 'warning')
        return redirect(url_for('auth.login'))
    
    user = mongo.db.users.find_one({"_id": ObjectId(session['user_id'])})
    wishlist_ids = user.get('wishlist', [])
    
    bikes = []
    for bid in wishlist_ids:
        try:
            bike = mongo.db.bikes.find_one({"_id": ObjectId(bid)})
            if bike:
                bike['_id'] = str(bike['_id'])
                bikes.append(bike)
        except Exception:
            pass
    
    return render_template('wishlist.html', bikes=bikes)
