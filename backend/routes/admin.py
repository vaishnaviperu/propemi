from flask import Blueprint, request, jsonify
from db import query, execute

admin_bp = Blueprint('admin', __name__)

def body(): return request.json or {}

@admin_bp.get('/admin/dashboard')
def dash():
    tables = {'customers':'Customer','agents':'Agent','projects':'Project','properties':'Property','bookings':'Booking','loans':'Loan','emis':'EMI_Scheduler','payments':'Payments','cancellations':'Cancellations','documents':'Document','property_images':'Property_Image'}
    return jsonify({k: query(f'SELECT COUNT(*) c FROM {t}', one=True)['c'] for k,t in tables.items()})

# Customers
@admin_bp.get('/customers')
def customers(): return jsonify(query('SELECT * FROM Customer ORDER BY customer_id DESC'))
@admin_bp.post('/customers')
def add_customer():
    d=body(); uid=d.get('user_id')
    if not uid and d.get('username'):
        uid=execute('INSERT INTO User_Logic(username,password,role) VALUES(%s,%s,%s)',(d.get('username'),d.get('password','pass123'),'CUSTOMER'))
    cid=execute('INSERT INTO Customer(user_id,customer_name,email,phone,address) VALUES(%s,%s,%s,%s,%s)',(uid,d.get('customer_name'),d.get('email'),d.get('phone'),d.get('address')))
    return jsonify({'message':'Customer added','id':cid}),201
@admin_bp.put('/customers/<int:id>')
def upd_customer(id):
    d=body(); execute('UPDATE Customer SET customer_name=%s,email=%s,phone=%s,address=%s WHERE customer_id=%s',(d.get('customer_name'),d.get('email'),d.get('phone'),d.get('address'),id)); return jsonify({'message':'Customer updated'})
@admin_bp.delete('/customers/<int:id>')
def del_customer(id): execute('DELETE FROM Customer WHERE customer_id=%s',(id,)); return jsonify({'message':'Customer deleted'})

# Agents
@admin_bp.get('/agents')
def agents(): return jsonify(query('SELECT * FROM Agent ORDER BY agent_id DESC'))
@admin_bp.post('/agents')
def add_agent():
    d=body(); uid=d.get('user_id')
    if not uid and d.get('username'):
        uid=execute('INSERT INTO User_Logic(username,password,role) VALUES(%s,%s,%s)',(d.get('username'),d.get('password','pass123'),'AGENT'))
    aid=execute('INSERT INTO Agent(user_id,agent_name,phone,commission_rate) VALUES(%s,%s,%s,%s)',(uid,d.get('agent_name'),d.get('phone'),d.get('commission_rate',0)))
    return jsonify({'message':'Agent added','id':aid}),201
@admin_bp.put('/agents/<int:id>')
def upd_agent(id):
    d=body(); execute('UPDATE Agent SET agent_name=%s,phone=%s,commission_rate=%s WHERE agent_id=%s',(d.get('agent_name'),d.get('phone'),d.get('commission_rate'),id)); return jsonify({'message':'Agent updated'})
@admin_bp.delete('/agents/<int:id>')
def del_agent(id): execute('DELETE FROM Agent WHERE agent_id=%s',(id,)); return jsonify({'message':'Agent deleted'})

# Projects
@admin_bp.get('/projects')
def projects(): return jsonify(query('SELECT * FROM Project ORDER BY project_id DESC'))
@admin_bp.post('/projects')
def add_project():
    d=body(); pid=execute('INSERT INTO Project(project_name,location,developer_name) VALUES(%s,%s,%s)',(d.get('project_name'),d.get('location'),d.get('developer_name'))); return jsonify({'message':'Project added','id':pid}),201
@admin_bp.put('/projects/<int:id>')
def upd_project(id):
    d=body(); execute('UPDATE Project SET project_name=%s,location=%s,developer_name=%s WHERE project_id=%s',(d.get('project_name'),d.get('location'),d.get('developer_name'),id)); return jsonify({'message':'Project updated'})
@admin_bp.delete('/projects/<int:id>')
def del_project(id): execute('DELETE FROM Project WHERE project_id=%s',(id,)); return jsonify({'message':'Project deleted'})

# Properties
@admin_bp.get('/properties')
def properties(): return jsonify(query('SELECT p.*, pr.project_name FROM Property p JOIN Project pr ON p.project_id=pr.project_id ORDER BY p.property_id DESC'))
@admin_bp.post('/properties')
def add_property():
    d=body(); pid=execute('INSERT INTO Property(project_id,property_type,price,status) VALUES(%s,%s,%s,%s)',(d.get('project_id'),d.get('property_type'),d.get('price'),d.get('status','AVAILABLE'))); return jsonify({'message':'Property added','id':pid}),201
@admin_bp.put('/properties/<int:id>')
def upd_property(id):
    d=body(); execute('UPDATE Property SET project_id=%s,property_type=%s,price=%s,status=%s WHERE property_id=%s',(d.get('project_id'),d.get('property_type'),d.get('price'),d.get('status'),id)); return jsonify({'message':'Property updated'})
@admin_bp.delete('/properties/<int:id>')
def del_property(id): execute('DELETE FROM Property WHERE property_id=%s',(id,)); return jsonify({'message':'Property deleted'})

# Bookings / loans / emi / payments
@admin_bp.get('/bookings')
def bookings(): return jsonify(query('''SELECT b.*, c.customer_name, p.property_type, a.agent_name FROM Booking b JOIN Customer c ON b.customer_id=c.customer_id JOIN Property p ON b.property_id=p.property_id LEFT JOIN Agent a ON b.agent_id=a.agent_id ORDER BY b.booking_id DESC'''))
@admin_bp.post('/bookings')
def add_booking():
    d=body(); bid=execute('INSERT INTO Booking(customer_id,property_id,agent_id,booking_date,booking_amount,status) VALUES(%s,%s,%s,%s,%s,%s)',(d.get('customer_id'),d.get('property_id'),d.get('agent_id'),d.get('booking_date'),d.get('booking_amount'),d.get('status','ACTIVE'))); execute("UPDATE Property SET status='BOOKED' WHERE property_id=%s",(d.get('property_id'),)); return jsonify({'message':'Booking added','id':bid}),201
@admin_bp.put('/bookings/<int:id>/status')
def upd_booking_status(id):
    d=body(); execute('UPDATE Booking SET status=%s WHERE booking_id=%s',(d.get('status'),id)); return jsonify({'message':'Booking status updated'})
@admin_bp.delete('/bookings/<int:id>')
def del_booking(id): execute('UPDATE Booking SET status="CANCELLED" WHERE booking_id=%s',(id,)); return jsonify({'message':'Booking cancelled'})
@admin_bp.get('/loans')
def loans(): return jsonify(query('SELECT l.*, b.customer_id, c.customer_name FROM Loan l JOIN Booking b ON l.booking_id=b.booking_id JOIN Customer c ON b.customer_id=c.customer_id ORDER BY l.loan_id DESC'))
@admin_bp.get('/emis')
def emis(): return jsonify(query('SELECT e.*, l.booking_id, c.customer_name FROM EMI_Scheduler e JOIN Loan l ON e.loan_id=l.loan_id JOIN Booking b ON l.booking_id=b.booking_id JOIN Customer c ON b.customer_id=c.customer_id ORDER BY e.due_date DESC'))
@admin_bp.post('/emis')
def add_emi():
    d=body(); eid=execute('INSERT INTO EMI_Scheduler(loan_id,due_date,emi_amount,status) VALUES(%s,%s,%s,%s)',(d.get('loan_id'),d.get('due_date'),d.get('emi_amount'),d.get('status','UNPAID'))); return jsonify({'message':'EMI added','id':eid}),201
@admin_bp.put('/emis/<int:id>/mark-paid')
def paid_emi(id): execute("UPDATE EMI_Scheduler SET status='PAID' WHERE emi_id=%s",(id,)); return jsonify({'message':'EMI marked paid'})
@admin_bp.get('/payments')
def payments(): return jsonify(query('SELECT pay.*, c.customer_name FROM Payments pay JOIN Booking b ON pay.booking_id=b.booking_id JOIN Customer c ON b.customer_id=c.customer_id ORDER BY pay.payment_id DESC'))
@admin_bp.post('/payments')
def add_payment():
    d=body(); pid=execute('INSERT INTO Payments(booking_id,amount,payment_date,payment_type) VALUES(%s,%s,%s,%s)',(d.get('booking_id'),d.get('amount'),d.get('payment_date'),d.get('payment_type'))); return jsonify({'message':'Payment added','id':pid}),201

# Extra admin record pages
@admin_bp.get('/cancellations')
def cancellations():
    return jsonify(query('''
        SELECT ca.*, b.customer_id, c.customer_name, p.property_type, pr.project_name
        FROM Cancellations ca
        JOIN Booking b ON ca.booking_id=b.booking_id
        JOIN Customer c ON b.customer_id=c.customer_id
        JOIN Property p ON b.property_id=p.property_id
        JOIN Project pr ON p.project_id=pr.project_id
        ORDER BY ca.cancellation_id DESC
    '''))

@admin_bp.get('/documents')
def documents():
    return jsonify(query('''
        SELECT d.*, c.customer_name, c.email
        FROM Document d
        JOIN Customer c ON d.customer_id=c.customer_id
        ORDER BY d.document_id DESC
    '''))

@admin_bp.get('/property-images')
def property_images():
    return jsonify(query('''
        SELECT pi.*, p.property_type, pr.project_name
        FROM Property_Image pi
        JOIN Property p ON pi.property_id=p.property_id
        JOIN Project pr ON p.project_id=pr.project_id
        ORDER BY pi.image_id DESC
    '''))

@admin_bp.get('/performance')
def performance():
    return jsonify(query('''
        SELECT a.agent_id, a.agent_name, a.phone, a.commission_rate,
               COUNT(b.booking_id) AS bookings_count,
               COALESCE(SUM(b.booking_amount),0) AS total_booking_amount,
               ROUND(COALESCE(SUM(b.booking_amount * a.commission_rate / 100),0),2) AS estimated_commission
        FROM Agent a
        LEFT JOIN Booking b ON a.agent_id=b.agent_id
        GROUP BY a.agent_id, a.agent_name, a.phone, a.commission_rate
        ORDER BY total_booking_amount DESC
    '''))

@admin_bp.get('/reports/customer-bookings')
def report_customer_bookings():
    return jsonify(query('''
        SELECT c.customer_id, c.customer_name, c.email, c.phone,
               COUNT(b.booking_id) AS total_bookings,
               COALESCE(SUM(b.booking_amount),0) AS total_booking_amount
        FROM Customer c
        LEFT JOIN Booking b ON c.customer_id=b.customer_id
        GROUP BY c.customer_id, c.customer_name, c.email, c.phone
        ORDER BY total_booking_amount DESC
    '''))

@admin_bp.get('/reports/revenue')
def report_revenue():
    return jsonify(query('''
        SELECT payment_type, COUNT(*) AS payment_count, COALESCE(SUM(amount),0) AS total_amount
        FROM Payments
        GROUP BY payment_type
        ORDER BY total_amount DESC
    '''))

@admin_bp.get('/reports/property-availability')
def report_property_availability():
    return jsonify(query('''
        SELECT status, COUNT(*) AS property_count, COALESCE(SUM(price),0) AS total_property_value
        FROM Property
        GROUP BY status
        ORDER BY property_count DESC
    '''))

@admin_bp.get('/reports/emi-overview')
def report_emi_overview():
    return jsonify(query('''
        SELECT status, COUNT(*) AS emi_count, COALESCE(SUM(emi_amount),0) AS total_emi_amount
        FROM EMI_Scheduler
        GROUP BY status
        ORDER BY status
    '''))

@admin_bp.get('/deal-map')
def deal_map():
    try:
        execute('''CREATE TABLE IF NOT EXISTS Interested_Property(
            interest_id INT AUTO_INCREMENT PRIMARY KEY,
            customer_id INT NOT NULL,
            property_id INT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_customer_property (customer_id, property_id),
            FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON DELETE CASCADE,
            FOREIGN KEY (property_id) REFERENCES Property(property_id) ON DELETE CASCADE
        )''')
    except Exception:
        pass
    return jsonify(query('''
        SELECT 'BOOKED' AS relation_type, b.booking_id AS relation_id, b.booking_date AS relation_date,
               c.customer_id, c.customer_name, c.phone AS customer_phone,
               a.agent_id, a.agent_name, a.phone AS agent_phone,
               p.property_id, p.property_type, p.price, p.status AS property_status,
               pr.project_name, pr.location, b.status AS deal_status, b.booking_amount
        FROM Booking b
        JOIN Customer c ON b.customer_id=c.customer_id
        LEFT JOIN Agent a ON b.agent_id=a.agent_id
        JOIN Property p ON b.property_id=p.property_id
        JOIN Project pr ON p.project_id=pr.project_id
        UNION ALL
        SELECT 'INTERESTED' AS relation_type, ip.interest_id AS relation_id, ip.created_at AS relation_date,
               c.customer_id, c.customer_name, c.phone AS customer_phone,
               NULL AS agent_id, 'Not assigned' AS agent_name, NULL AS agent_phone,
               p.property_id, p.property_type, p.price, p.status AS property_status,
               pr.project_name, pr.location, 'LEAD' AS deal_status, 0 AS booking_amount
        FROM Interested_Property ip
        JOIN Customer c ON ip.customer_id=c.customer_id
        JOIN Property p ON ip.property_id=p.property_id
        JOIN Project pr ON p.project_id=pr.project_id
        ORDER BY relation_date DESC
    '''))
