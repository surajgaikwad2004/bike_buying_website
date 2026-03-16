"""
Main Routes - Home page and general pages
"""

from flask import Blueprint, render_template, request
from extensions import mongo
from bson import ObjectId

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page with featured bikes and search"""
    # Get featured bikes
    featured_bikes = list(mongo.db.bikes.find({"featured": True}).limit(6))
    
    # Convert ObjectId to string for template
    for bike in featured_bikes:
        bike['_id'] = str(bike['_id'])
    
    # Get all brands for filter
    brands = mongo.db.bikes.distinct("brand")
    
    # Get stats
    total_bikes = mongo.db.bikes.count_documents({})
    total_brands = len(brands)
    
    return render_template('index.html',
                           featured_bikes=featured_bikes,
                           brands=brands,
                           total_bikes=total_bikes,
                           total_brands=total_brands)

@main_bp.route('/compare')
def compare():
    """Bike comparison page"""
    bike_ids = request.args.getlist('bikes')
    bikes = []
    
    for bike_id in bike_ids[:3]:  # Max 3 bikes
        try:
            bike = mongo.db.bikes.find_one({"_id": ObjectId(bike_id)})
            if bike:
                bike['_id'] = str(bike['_id'])
                bikes.append(bike)
        except Exception:
            pass
    
    # All bikes for selection dropdown
    all_bikes = list(mongo.db.bikes.find({}, {"name": 1, "brand": 1}))
    for b in all_bikes:
        b['_id'] = str(b['_id'])
    
    return render_template('compare.html', bikes=bikes, all_bikes=all_bikes)

@main_bp.route('/about')
def about():
    return render_template('about.html')

@main_bp.route('/search')
def search():
    """Quick search redirect"""
    query = request.args.get('q', '')
    from flask import redirect, url_for
    return redirect(url_for('bikes.listing', search=query))
