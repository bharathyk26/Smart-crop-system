"""Farmer Management Routes"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from database.db import execute_query

farmer_bp = Blueprint('farmer', __name__)

@farmer_bp.route('/farmers')
def farmer_list():
    try:
        farmers = execute_query(
            "SELECT * FROM farmers ORDER BY created_at DESC", 
            fetch_all=True
        ) or []
        return render_template('farmer_profile.html', farmers=farmers, view='list')
    except Exception as e:
        return render_template('farmer_profile.html', farmers=[], view='list', error=str(e))

@farmer_bp.route('/farmer/register', methods=['GET', 'POST'])
def register_farmer():
    if request.method == 'GET':
        return render_template('farmer_profile.html', view='register')
    
    try:
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email', '')
        village = request.form.get('village', '')
        district = request.form.get('district', '')
        state = request.form.get('state', 'Karnataka')
        total_land = float(request.form.get('total_land_acres', 0))
        
        if not name or not phone:
            return render_template('farmer_profile.html', 
                                   view='register', 
                                   error='Name and phone are required')
        
        farmer_id = execute_query(
            """INSERT INTO farmers (name, phone, email, village, district, state, total_land_acres)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (name, phone, email, village, district, state, total_land),
            commit=True
        )
        
        flash(f'Farmer {name} registered successfully! ID: {farmer_id}', 'success')
        return redirect(url_for('farmer.farmer_detail', farmer_id=farmer_id))
    
    except Exception as e:
        if 'Duplicate entry' in str(e):
            error = 'Phone number already registered!'
        else:
            error = str(e)
        return render_template('farmer_profile.html', view='register', error=error)

@farmer_bp.route('/farmer/<int:farmer_id>')
def farmer_detail(farmer_id):
    try:
        farmer = execute_query(
            "SELECT * FROM farmers WHERE id = %s", (farmer_id,), fetch_one=True
        )
        if not farmer:
            return render_template('farmer_profile.html', 
                                   view='list', error='Farmer not found')
        
        land_details = execute_query(
            "SELECT * FROM land_details WHERE farmer_id = %s", 
            (farmer_id,), fetch_all=True
        ) or []
        
        crop_history = execute_query(
            """SELECT * FROM crop_history WHERE farmer_id = %s 
               ORDER BY sowing_date DESC LIMIT 10""",
            (farmer_id,), fetch_all=True
        ) or []
        
        # Calculate stats
        total_profit = sum(float(c.get('net_profit', 0) or 0) for c in crop_history)
        total_yield = sum(float(c.get('yield_kg', 0) or 0) for c in crop_history)
        
        return render_template('farmer_profile.html',
                               farmer=farmer,
                               land_details=land_details,
                               crop_history=crop_history,
                               total_profit=total_profit,
                               total_yield=total_yield,
                               view='detail')
    except Exception as e:
        return render_template('farmer_profile.html', 
                               view='list', error=str(e))

@farmer_bp.route('/farmer/<int:farmer_id>/add-crop', methods=['POST'])
def add_crop_history(farmer_id):
    try:
        data = request.form
        crop_name = data.get('crop_name')
        season = data.get('season', 'Kharif')
        area = float(data.get('area_acres', 1))
        yield_kg = float(data.get('yield_kg', 0))
        price = float(data.get('selling_price_per_kg', 0))
        cost = float(data.get('total_cost', 0))
        revenue = yield_kg * price
        profit = revenue - cost
        
        execute_query(
            """INSERT INTO crop_history 
               (farmer_id, crop_name, season, area_acres, yield_kg, selling_price_per_kg,
                total_revenue, total_cost, net_profit, sowing_date, harvest_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (farmer_id, crop_name, season, area, yield_kg, price,
             revenue, cost, profit, 
             data.get('sowing_date') or None,
             data.get('harvest_date') or None),
            commit=True
        )
        flash('Crop history added successfully!', 'success')
        return redirect(url_for('farmer.farmer_detail', farmer_id=farmer_id))
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('farmer.farmer_detail', farmer_id=farmer_id))

@farmer_bp.route('/farmer/<int:farmer_id>/add-land', methods=['POST'])
def add_land(farmer_id):
    try:
        data = request.form
        execute_query(
            """INSERT INTO land_details 
               (farmer_id, land_name, area_acres, soil_type, irrigation_type, 
                ph_level, nitrogen, phosphorus, potassium)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (farmer_id, data.get('land_name', 'Field 1'),
             float(data.get('area_acres', 1)),
             data.get('soil_type', 'Loamy'),
             data.get('irrigation_type', 'Rainfed'),
             float(data.get('ph_level', 6.5)),
             float(data.get('nitrogen', 80)),
             float(data.get('phosphorus', 40)),
             float(data.get('potassium', 40))),
            commit=True
        )
        flash('Land details added!', 'success')
        return redirect(url_for('farmer.farmer_detail', farmer_id=farmer_id))
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('farmer.farmer_detail', farmer_id=farmer_id))

@farmer_bp.route('/api/farmers', methods=['GET'])
def api_farmers():
    try:
        farmers = execute_query("SELECT id, name, phone, district FROM farmers", fetch_all=True)
        return jsonify({'success': True, 'farmers': farmers or []})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
