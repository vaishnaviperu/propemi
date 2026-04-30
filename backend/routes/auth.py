from flask import Blueprint, request, jsonify
from db import query, execute

auth_bp = Blueprint('auth', __name__)

@auth_bp.post('/login')
def login():
    d = request.json or {}
    username = d.get('username','').strip()
    password = d.get('password','').strip()
    user = query('SELECT user_id, username, role FROM User_Logic WHERE username=%s AND password=%s', (username,password), one=True)
    if not user:
        return jsonify({'error':'Invalid username or password'}), 401

    # IMPORTANT DEMO FIX:
    # Some existing demo users such as cust01 / agent01 may not have a perfect
    # user_id link in Customer/Agent. So we first use the real user_id link,
    # then fall back to the number inside the username: cust01 -> customer_id 1,
    # agent02 -> agent_id 2. This keeps customer/agent pages from showing blank data.
    if user['role'] == 'CUSTOMER':
        c = query('SELECT customer_id FROM Customer WHERE user_id=%s', (user['user_id'],), one=True)
        if not c:
            digits = ''.join(ch for ch in username if ch.isdigit())
            if digits:
                c = query('SELECT customer_id FROM Customer WHERE customer_id=%s', (int(digits),), one=True)
        if not c:
            c = query('SELECT customer_id FROM Customer ORDER BY customer_id LIMIT 1', one=True)
        user['customer_id'] = c['customer_id'] if c else None

    if user['role'] == 'AGENT':
        a = query('SELECT agent_id FROM Agent WHERE user_id=%s', (user['user_id'],), one=True)
        if not a:
            digits = ''.join(ch for ch in username if ch.isdigit())
            if digits:
                a = query('SELECT agent_id FROM Agent WHERE agent_id=%s', (int(digits),), one=True)
        if not a:
            a = query('SELECT agent_id FROM Agent ORDER BY agent_id LIMIT 1', one=True)
        user['agent_id'] = a['agent_id'] if a else None

    return jsonify(user)

@auth_bp.post('/register')
def register():
    d = request.json or {}
    role = d.get('role','CUSTOMER')
    if role not in ['CUSTOMER','AGENT']:
        return jsonify({'error':'Only CUSTOMER or AGENT registration allowed'}), 400
    if query('SELECT user_id FROM User_Logic WHERE username=%s', (d.get('username'),), one=True):
        return jsonify({'error':'Username already exists'}), 409
    uid = execute('INSERT INTO User_Logic(username,password,role) VALUES(%s,%s,%s)', (d.get('username'), d.get('password'), role))
    if role == 'CUSTOMER':
        cid = execute('INSERT INTO Customer(user_id,customer_name,email,phone,address) VALUES(%s,%s,%s,%s,%s)', (uid,d.get('customer_name'),d.get('email'),d.get('phone'),d.get('address','')))
        return jsonify({'message':'Customer registered','user_id':uid,'customer_id':cid}), 201
    aid = execute('INSERT INTO Agent(user_id,agent_name,phone,commission_rate) VALUES(%s,%s,%s,%s)', (uid,d.get('agent_name'),d.get('phone'),d.get('commission_rate',0)))
    return jsonify({'message':'Agent registered','user_id':uid,'agent_id':aid}), 201
