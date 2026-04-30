from flask import Blueprint, jsonify
from db import query
agent_bp = Blueprint('agent', __name__)

@agent_bp.get('/agent/<int:aid>/dashboard')
def dash(aid):
    return jsonify({
        'bookings': query('SELECT COUNT(*) c FROM Booking WHERE agent_id=%s',(aid,),one=True)['c'],
        'customers': query('SELECT COUNT(DISTINCT customer_id) c FROM Booking WHERE agent_id=%s',(aid,),one=True)['c'],
        'total_amount': query('SELECT COALESCE(SUM(booking_amount),0) c FROM Booking WHERE agent_id=%s',(aid,),one=True)['c'],
        'commission': query('SELECT COALESCE(SUM(b.booking_amount*a.commission_rate/100),0) c FROM Booking b JOIN Agent a ON b.agent_id=a.agent_id WHERE b.agent_id=%s',(aid,),one=True)['c']
    })
@agent_bp.get('/agent/<int:aid>/customers')
def customers(aid): return jsonify(query('SELECT DISTINCT c.* FROM Customer c JOIN Booking b ON c.customer_id=b.customer_id WHERE b.agent_id=%s',(aid,)))
@agent_bp.get('/agent/<int:aid>/bookings')
def bookings(aid): return jsonify(query('SELECT b.*, c.customer_name, c.phone, p.property_type FROM Booking b JOIN Customer c ON b.customer_id=c.customer_id JOIN Property p ON b.property_id=p.property_id WHERE b.agent_id=%s ORDER BY b.booking_id DESC',(aid,)))
@agent_bp.get('/agent/<int:aid>/properties')
def props(aid): return jsonify(query('SELECT p.*, pr.project_name FROM Property p JOIN Project pr ON p.project_id=pr.project_id ORDER BY p.property_id DESC'))
@agent_bp.get('/agent/<int:aid>/payments')
def payments(aid): return jsonify(query('SELECT pay.*, c.customer_name FROM Payments pay JOIN Booking b ON pay.booking_id=b.booking_id JOIN Customer c ON b.customer_id=c.customer_id WHERE b.agent_id=%s ORDER BY pay.payment_id DESC',(aid,)))

@agent_bp.get('/agent/<int:aid>/deal-map')
def deal_map(aid):
    return jsonify(query('''
        SELECT b.booking_id, b.status AS booking_status, b.booking_amount, b.booking_date,
               c.customer_id, c.customer_name, c.phone AS customer_phone, c.email AS customer_email,
               p.property_id, p.property_type, p.price, p.status AS property_status,
               pr.project_name, pr.location,
               COALESCE(SUM(pay.amount),0) AS amount_paid,
               COUNT(DISTINCT e.emi_id) AS total_emis,
               SUM(CASE WHEN e.status='PAID' THEN 1 ELSE 0 END) AS paid_emis
        FROM Booking b
        JOIN Customer c ON b.customer_id=c.customer_id
        JOIN Property p ON b.property_id=p.property_id
        JOIN Project pr ON p.project_id=pr.project_id
        LEFT JOIN Payments pay ON pay.booking_id=b.booking_id
        LEFT JOIN Loan l ON l.booking_id=b.booking_id
        LEFT JOIN EMI_Scheduler e ON e.loan_id=l.loan_id
        WHERE b.agent_id=%s
        GROUP BY b.booking_id, b.status, b.booking_amount, b.booking_date,
                 c.customer_id, c.customer_name, c.phone, c.email,
                 p.property_id, p.property_type, p.price, p.status,
                 pr.project_name, pr.location
        ORDER BY b.booking_date DESC
    ''',(aid,)))
