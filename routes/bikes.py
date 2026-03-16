"""
Bikes Routes - Listing, details, filtering, pagination
"""

from flask import Blueprint, render_template, request, jsonify
from extensions import mongo
from bson import ObjectId
import math

bikes_bp = Blueprint('bikes', __name__)

@bikes_bp.route('/')
def listing():
    """All bikes with filters and pagination"""
    page = int(request.args.get('page', 1))
    per_page = 9
    
    # Build filter query
    query = {}
    
    brand = request.args.get('brand', '')
    bike_type = request.args.get('type', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')
    search = request.args.get('search', '')
    sort_by = request.args.get('sort', 'name')
    
    if brand:
        query['brand'] = brand
    
    if bike_type:
        query['type'] = bike_type
    
    if min_price or max_price:
        price_query = {}
        if min_price:
            price_query['$gte'] = int(min_price)
        if max_price:
            price_query['$lte'] = int(max_price)
        query['price'] = price_query
    
    if search:
        query['$or'] = [
            {'name': {'$regex': search, '$options': 'i'}},
            {'brand': {'$regex': search, '$options': 'i'}},
            {'description': {'$regex': search, '$options': 'i'}}
        ]
    
    # Sorting
    sort_options = {
        'name': [('name', 1)],
        'price_asc': [('price', 1)],
        'price_desc': [('price', -1)],
        'mileage': [('mileage', -1)],
        'engine': [('engine_cc', -1)]
    }
    sort_order = sort_options.get(sort_by, [('name', 1)])
    
    # Count total
    total = mongo.db.bikes.count_documents(query)
    total_pages = math.ceil(total / per_page)
    skip = (page - 1) * per_page
    
    # Fetch bikes
    bikes = list(mongo.db.bikes.find(query).sort(sort_order).skip(skip).limit(per_page))
    for bike in bikes:
        bike['_id'] = str(bike['_id'])
    
    # Get filter options
    brands = mongo.db.bikes.distinct("brand")
    types = mongo.db.bikes.distinct("type")
    
    return render_template('bikes/listing.html',
                           bikes=bikes,
                           brands=brands,
                           types=types,
                           total=total,
                           page=page,
                           total_pages=total_pages,
                           brand=brand,
                           bike_type=bike_type,
                           min_price=min_price,
                           max_price=max_price,
                           search=search,
                           sort_by=sort_by)

@bikes_bp.route('/<bike_id>')
def detail(bike_id):
    """Bike detail page"""
    try:
        bike = mongo.db.bikes.find_one({"_id": ObjectId(bike_id)})
    except Exception:
        return render_template('404.html'), 404
    
    if not bike:
        return render_template('404.html'), 404
    
    bike['_id'] = str(bike['_id'])
    
    # Get reviews for this bike
    reviews = list(mongo.db.reviews.find({"bike_id": bike_id}).sort("created_at", -1))
    for review in reviews:
        review['_id'] = str(review['_id'])
    
    # Calculate avg rating
    avg_rating = 0
    if reviews:
        avg_rating = sum(r.get('rating', 0) for r in reviews) / len(reviews)
    
    # Similar bikes (same type, exclude current)
    similar_bikes = list(mongo.db.bikes.find({
        "type": bike['type'],
        "_id": {"$ne": ObjectId(bike_id)}
    }).limit(4))
    for b in similar_bikes:
        b['_id'] = str(b['_id'])
    
    return render_template('bikes/detail.html',
                           bike=bike,
                           reviews=reviews,
                           avg_rating=round(avg_rating, 1),
                           similar_bikes=similar_bikes)

@bikes_bp.route('/api/list')
def api_list():
    """API endpoint for bike list (used in compare)"""
    bikes = list(mongo.db.bikes.find({}, {"name": 1, "brand": 1, "price": 1}))
    for bike in bikes:
        bike['_id'] = str(bike['_id'])
    return jsonify(bikes)
