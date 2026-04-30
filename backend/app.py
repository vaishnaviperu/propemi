from flask import Flask, jsonify
from db import query
from flask_cors import CORS
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.customer import customer_bp
from routes.agent import agent_bp

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"], supports_credentials=True)

@app.get('/api/health')
def health():
    return jsonify({'ok': True})

@app.get('/api/notifications/<role>/<int:rid>')
def notifications(role, rid):
    role = (role or '').upper()
    items = []
    try:
        if role == 'ADMIN':
            overdue = query("SELECT COUNT(*) c, COALESCE(SUM(emi_amount),0) amt FROM EMI_Scheduler WHERE status='UNPAID' AND due_date < CURDATE()", one=True)
            due = query("SELECT COUNT(*) c FROM EMI_Scheduler WHERE status='UNPAID' AND due_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)", one=True)
            cancelled = query("SELECT COUNT(*) c FROM Booking WHERE status='CANCELLED'", one=True)
            payments = query("SELECT COALESCE(SUM(amount),0) amt FROM Payments WHERE MONTH(payment_date)=MONTH(CURDATE()) AND YEAR(payment_date)=YEAR(CURDATE())", one=True)
            items = [
                {'title':'Overdue EMI alert','text':f"{overdue['c']} unpaid EMIs overdue · ₹{int(overdue['amt'] or 0):,} pending"},
                {'title':'Due this week','text':f"{due['c']} EMI payments are due within 7 days"},
                {'title':'Cancelled bookings','text':f"{cancelled['c']} bookings currently marked as cancelled"},
                {'title':'Monthly collections','text':f"₹{int(payments['amt'] or 0):,} collected this month"},
            ]
        elif role == 'CUSTOMER':
            unpaid = query("""SELECT COUNT(*) c, COALESCE(SUM(e.emi_amount),0) amt
                              FROM EMI_Scheduler e JOIN Loan l ON e.loan_id=l.loan_id JOIN Booking b ON l.booking_id=b.booking_id
                              WHERE b.customer_id=%s AND e.status='UNPAID' """, (rid,), one=True)
            next_emi = query("""SELECT e.due_date, e.emi_amount FROM EMI_Scheduler e JOIN Loan l ON e.loan_id=l.loan_id JOIN Booking b ON l.booking_id=b.booking_id
                                WHERE b.customer_id=%s AND e.status='UNPAID' ORDER BY e.due_date ASC LIMIT 1""", (rid,), one=True)
            bookings = query('SELECT COUNT(*) c FROM Booking WHERE customer_id=%s AND status="ACTIVE"', (rid,), one=True)
            paid = query("""SELECT COALESCE(SUM(p.amount),0) amt FROM Payments p JOIN Booking b ON p.booking_id=b.booking_id WHERE b.customer_id=%s""", (rid,), one=True)
            items = [
                {'title':'Your active bookings','text':f"{bookings['c']} active property bookings linked to your account"},
                {'title':'EMI pending','text':f"{unpaid['c']} unpaid EMIs · ₹{int(unpaid['amt'] or 0):,} pending"},
                {'title':'Next EMI due','text':('No upcoming EMI found' if not next_emi else f"₹{int(next_emi['emi_amount'] or 0):,} due on {next_emi['due_date']}" )},
                {'title':'Total paid','text':f"₹{int(paid['amt'] or 0):,} paid across bookings"},
            ]
        elif role == 'AGENT':
            stats = query("""SELECT COUNT(*) bookings, COUNT(DISTINCT customer_id) customers, COALESCE(SUM(booking_amount),0) amount
                             FROM Booking WHERE agent_id=%s""", (rid,), one=True)
            recent = query("""SELECT c.customer_name, p.property_type, b.booking_amount FROM Booking b JOIN Customer c ON b.customer_id=c.customer_id JOIN Property p ON b.property_id=p.property_id
                              WHERE b.agent_id=%s ORDER BY b.booking_date DESC LIMIT 1""", (rid,), one=True)
            payments = query("""SELECT COALESCE(SUM(pay.amount),0) amt FROM Payments pay JOIN Booking b ON pay.booking_id=b.booking_id WHERE b.agent_id=%s""", (rid,), one=True)
            items = [
                {'title':'Assigned bookings','text':f"{stats['bookings']} customer deals assigned to you"},
                {'title':'Customer contacts','text':f"{stats['customers']} distinct customers mapped through bookings"},
                {'title':'Sales handled','text':f"₹{int(stats['amount'] or 0):,} total booking value"},
                {'title':'Latest deal','text':('No recent booking assigned' if not recent else f"{recent['customer_name']} booked {recent['property_type']} · ₹{int(recent['booking_amount'] or 0):,}" )},
                {'title':'Payments collected','text':f"₹{int(payments['amt'] or 0):,} recorded for your bookings"},
            ]
    except Exception as e:
        items = [{'title':'Notification error','text':str(e)}]
    return jsonify(items)

app.register_blueprint(auth_bp, url_prefix='/api')
app.register_blueprint(admin_bp, url_prefix='/api')
app.register_blueprint(customer_bp, url_prefix='/api')
app.register_blueprint(agent_bp, url_prefix='/api')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
