"""
Inquiries Routes - Contact and inquiry forms
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from extensions import mongo
from datetime import datetime

inquiries_bp = Blueprint('inquiries', __name__)

@inquiries_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact/Inquiry form"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()
        inquiry_type = request.form.get('inquiry_type', 'general')
        bike_name = request.form.get('bike_name', '')
        
        if not all([name, email, message]):
            flash('Please fill all required fields!', 'danger')
            return render_template('inquiries/contact.html')
        
        inquiry = {
            "name": name,
            "email": email,
            "phone": phone,
            "subject": subject,
            "message": message,
            "inquiry_type": inquiry_type,
            "bike_name": bike_name,
            "user_id": session.get('user_id'),
            "status": "new",
            "created_at": datetime.now()
        }
        
        mongo.db.inquiries.insert_one(inquiry)
        flash('✅ Your inquiry has been submitted! We will contact you soon.', 'success')
        return redirect(url_for('inquiries.contact'))
    
    # Pre-fill from query params
    bike_name = request.args.get('bike', '')
    inquiry_type = request.args.get('type', 'general')
    
    return render_template('inquiries/contact.html', 
                           bike_name=bike_name, 
                           inquiry_type=inquiry_type)
