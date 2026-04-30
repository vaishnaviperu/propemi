from flask import Blueprint, jsonify, request
from db import query, execute
from datetime import datetime, timedelta
from decimal import Decimal

customer_bp = Blueprint('customer', __name__)

def ensure_interest_table():
    execute('''CREATE TABLE IF NOT EXISTS Interested_Property(
        interest_id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id INT NOT NULL,
        property_id INT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE KEY uniq_customer_property (customer_id, property_id),
        FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON DELETE CASCADE,
        FOREIGN KEY (property_id) REFERENCES Property(property_id) ON DELETE CASCADE
    )''')

def pick_agent_id():
    row = query('''
        SELECT a.agent_id, COUNT(b.booking_id) AS assigned_count
        FROM Agent a
        LEFT JOIN Booking b ON a.agent_id=b.agent_id AND b.status='ACTIVE'
        GROUP BY a.agent_id
        ORDER BY assigned_count ASC, a.agent_id ASC
        LIMIT 1
    ''', one=True)
    return row['agent_id'] if row else None

def parse_date(value):
    if value:
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except Exception:
            pass
    return datetime.today().date()

@customer_bp.get('/customer/<int:cid>/dashboard')
def dash(cid):
    ensure_interest_table()
    return jsonify({
        'bookings': query('SELECT COUNT(*) c FROM Booking WHERE customer_id=%s',(cid,),one=True)['c'],
        'loans': query('SELECT COUNT(*) c FROM Loan l JOIN Booking b ON l.booking_id=b.booking_id WHERE b.customer_id=%s',(cid,),one=True)['c'],
        'unpaid_emis': query("SELECT COUNT(*) c FROM EMI_Scheduler e JOIN Loan l ON e.loan_id=l.loan_id JOIN Booking b ON l.booking_id=b.booking_id WHERE b.customer_id=%s AND e.status='UNPAID'",(cid,),one=True)['c'],
        'payments': query('SELECT COALESCE(SUM(amount),0) c FROM Payments p JOIN Booking b ON p.booking_id=b.booking_id WHERE b.customer_id=%s',(cid,),one=True)['c'],
        'interested': query('SELECT COUNT(*) c FROM Interested_Property WHERE customer_id=%s',(cid,),one=True)['c'],
        'active_deals': query("SELECT COUNT(*) c FROM Booking WHERE customer_id=%s AND status='ACTIVE'",(cid,),one=True)['c'],
    })

@customer_bp.get('/customer/<int:cid>/profile')
def profile(cid):
    return jsonify(query('SELECT * FROM Customer WHERE customer_id=%s',(cid,),one=True))

@customer_bp.put('/customer/<int:cid>/profile')
def update_profile(cid):
    d = request.json or {}
    execute('UPDATE Customer SET customer_name=%s,email=%s,phone=%s,address=%s WHERE customer_id=%s', (d.get('customer_name'), d.get('email'), d.get('phone'), d.get('address'), cid))
    return jsonify({'message':'Profile updated'})

@customer_bp.get('/customer/<int:cid>/properties')
def props(cid):
    ensure_interest_table()
    location = (request.args.get('location') or '').strip()
    property_type = (request.args.get('property_type') or '').strip()
    max_price = (request.args.get('max_price') or '').strip()
    sql = '''
        SELECT p.*, pr.project_name, pr.location, pr.developer_name,
               CASE WHEN ip.interest_id IS NULL THEN 0 ELSE 1 END AS is_interested
        FROM Property p
        JOIN Project pr ON p.project_id=pr.project_id
        LEFT JOIN Interested_Property ip ON ip.property_id=p.property_id AND ip.customer_id=%s
        WHERE 1=1
    '''
    params = [cid]
    if location:
        sql += ' AND pr.location LIKE %s'
        params.append(f'%{location}%')
    if property_type:
        sql += ' AND p.property_type=%s'
        params.append(property_type)
    if max_price:
        sql += ' AND p.price <= %s'
        params.append(max_price)
    sql += ' ORDER BY p.property_id DESC'
    return jsonify(query(sql, tuple(params)))

@customer_bp.post('/customer/<int:cid>/interested-property')
def mark_interested(cid):
    ensure_interest_table()
    d = request.json or {}
    property_id = d.get('property_id')
    if not property_id:
        return jsonify({'error':'property_id required'}), 400
    execute('INSERT IGNORE INTO Interested_Property(customer_id, property_id) VALUES(%s,%s)',(cid, property_id))
    return jsonify({'message':'Property added to interested list'})

@customer_bp.delete('/customer/<int:cid>/interested-property/<int:pid>')
def remove_interested(cid, pid):
    ensure_interest_table()
    execute('DELETE FROM Interested_Property WHERE customer_id=%s AND property_id=%s',(cid,pid))
    return jsonify({'message':'Property removed from interested list'})

@customer_bp.post('/customer/<int:cid>/book-property')
def book_property(cid):
    """Customer-facing booking flow. Creates Booking, assigns an Agent, records payment, and creates Loan/EMIs when EMI mode is selected."""
    ensure_interest_table()
    d = request.json or {}
    property_id = d.get('property_id')
    mode = (d.get('payment_mode') or 'FULL').upper()
    booking_date = parse_date(d.get('booking_date'))
    if not property_id:
        return jsonify({'error':'property_id is required'}), 400
    prop = query('SELECT p.*, pr.project_name, pr.location FROM Property p JOIN Project pr ON p.project_id=pr.project_id WHERE p.property_id=%s', (property_id,), one=True)
    if not prop:
        return jsonify({'error':'Property not found'}), 404
    if prop.get('status') != 'AVAILABLE':
        return jsonify({'error':'Property is not available'}), 409
    price = Decimal(str(prop.get('price') or 0))
    agent_id = d.get('agent_id') or pick_agent_id()
    if not agent_id:
        return jsonify({'error':'No agent available. Please add an agent first.'}), 400

    if mode == 'EMI':
        tenure = int(d.get('tenure_months') or 12)
        down_payment = Decimal(str(d.get('down_payment') or max(price * Decimal('0.10'), Decimal('1'))))
        if down_payment < 0 or down_payment >= price:
            return jsonify({'error':'Down payment must be less than property price'}), 400
        booking_amount = down_payment
        loan_amount = price - down_payment
    else:
        tenure = 0
        down_payment = price
        booking_amount = price
        loan_amount = Decimal('0')

    bid = execute(
        'INSERT INTO Booking(customer_id,property_id,agent_id,booking_date,booking_amount,status) VALUES(%s,%s,%s,%s,%s,%s)',
        (cid, property_id, agent_id, booking_date, str(booking_amount), 'ACTIVE')
    )
    execute("UPDATE Property SET status='BOOKED' WHERE property_id=%s", (property_id,))
    execute(
        'INSERT INTO Payments(booking_id,amount,payment_date,payment_type) VALUES(%s,%s,%s,%s)',
        (bid, str(down_payment), booking_date, 'BOOKING')
    )

    loan_id = None
    if mode == 'EMI':
        interest = Decimal(str(d.get('interest_rate') or 8.5))
        loan_id = execute(
            'INSERT INTO Loan(booking_id,loan_amount,interest_rate,tenure_months) VALUES(%s,%s,%s,%s)',
            (bid, str(loan_amount), str(interest), tenure)
        )
        total_payable = loan_amount + (loan_amount * interest / Decimal('100'))
        emi_amount = (total_payable / Decimal(tenure)).quantize(Decimal('0.01'))
        for i in range(1, tenure + 1):
            due = booking_date + timedelta(days=30*i)
            execute(
                'INSERT INTO EMI_Scheduler(loan_id,due_date,emi_amount,status) VALUES(%s,%s,%s,%s)',
                (loan_id, due, str(emi_amount), 'UNPAID')
            )

    execute('DELETE FROM Interested_Property WHERE customer_id=%s AND property_id=%s', (cid, property_id))
    return jsonify({
        'message': 'Flat booked successfully',
        'booking_id': bid,
        'agent_id': agent_id,
        'payment_mode': mode,
        'loan_id': loan_id,
        'booking_amount': str(booking_amount)
    }), 201

@customer_bp.get('/customer/<int:cid>/interested-properties')
def interested(cid):
    ensure_interest_table()
    return jsonify(query('''
        SELECT ip.interest_id, ip.created_at, c.customer_name,
               p.property_id, p.property_type, p.price, p.status,
               pr.project_name, pr.location, pr.developer_name,
               COALESCE(a.agent_name, 'Not assigned yet') AS dealing_agent,
               a.phone AS agent_phone
        FROM Interested_Property ip
        JOIN Customer c ON ip.customer_id=c.customer_id
        JOIN Property p ON ip.property_id=p.property_id
        JOIN Project pr ON p.project_id=pr.project_id
        LEFT JOIN Booking b ON b.property_id=p.property_id AND b.customer_id=ip.customer_id
        LEFT JOIN Agent a ON b.agent_id=a.agent_id
        WHERE ip.customer_id=%s
        ORDER BY ip.created_at DESC
    ''',(cid,)))

@customer_bp.get('/customer/<int:cid>/bookings')
def bookings(cid): return jsonify(query('''
    SELECT b.*, p.property_type, p.price, pr.project_name, pr.location, a.agent_name, a.phone AS agent_phone,
           CASE WHEN l.loan_id IS NULL THEN 'FULL PAYMENT' ELSE 'EMI' END AS payment_plan,
           l.loan_id, l.loan_amount, l.tenure_months
    FROM Booking b JOIN Property p ON b.property_id=p.property_id
    JOIN Project pr ON p.project_id=pr.project_id
    LEFT JOIN Agent a ON b.agent_id=a.agent_id
    LEFT JOIN Loan l ON l.booking_id=b.booking_id
    WHERE b.customer_id=%s ORDER BY b.booking_id DESC
''',(cid,)))
@customer_bp.get('/customer/<int:cid>/loans')
def loans(cid): return jsonify(query('SELECT l.*, b.booking_amount, p.property_type, pr.project_name FROM Loan l JOIN Booking b ON l.booking_id=b.booking_id JOIN Property p ON b.property_id=p.property_id JOIN Project pr ON p.project_id=pr.project_id WHERE b.customer_id=%s ORDER BY l.loan_id DESC',(cid,)))
@customer_bp.get('/customer/<int:cid>/emis')
def emis(cid): return jsonify(query('SELECT e.*, l.booking_id, p.property_type, pr.project_name FROM EMI_Scheduler e JOIN Loan l ON e.loan_id=l.loan_id JOIN Booking b ON l.booking_id=b.booking_id JOIN Property p ON b.property_id=p.property_id JOIN Project pr ON p.project_id=pr.project_id WHERE b.customer_id=%s ORDER BY e.due_date DESC',(cid,)))
@customer_bp.get('/customer/<int:cid>/payments')
def payments(cid): return jsonify(query('SELECT p.*, b.property_id, pr.project_name, prop.property_type FROM Payments p JOIN Booking b ON p.booking_id=b.booking_id JOIN Property prop ON b.property_id=prop.property_id JOIN Project pr ON prop.project_id=pr.project_id WHERE b.customer_id=%s ORDER BY p.payment_id DESC',(cid,)))

@customer_bp.post('/customer/<int:cid>/pay-emi/<int:emi_id>')
def pay_emi(cid, emi_id):
    row = query('''
        SELECT e.emi_id, e.emi_amount, e.status, l.booking_id
        FROM EMI_Scheduler e
        JOIN Loan l ON e.loan_id=l.loan_id
        JOIN Booking b ON l.booking_id=b.booking_id
        WHERE e.emi_id=%s AND b.customer_id=%s
    ''', (emi_id, cid), one=True)
    if not row:
        return jsonify({'error':'EMI not found for this customer'}), 404
    if row.get('status') == 'PAID':
        return jsonify({'message':'EMI already paid'}), 200
    today = datetime.today().date()
    execute('INSERT INTO Payments(booking_id,amount,payment_date,payment_type) VALUES(%s,%s,%s,%s)', (row['booking_id'], row['emi_amount'], today, 'EMI'))
    execute("UPDATE EMI_Scheduler SET status='PAID' WHERE emi_id=%s", (emi_id,))
    return jsonify({'message':'EMI paid successfully'})
