# PropEMI Customer Real Estate Flow

This version focuses on the CUSTOMER side looking like a real real-estate website:

- Customer dashboard shows only the logged-in customer details.
- Available Flats page has city/type/budget filters.
- Customer can mark flats as Interested.
- Customer can book a flat using Full Payment or EMI.
- Booking updates MySQL tables: Booking, Payments, Loan, EMI_Scheduler, Property.
- My Profile, My Bookings, My Loans, My EMI, My Payments are filtered by customer_id.
- Customer can pay unpaid EMI from the frontend.

## Run

Backend:
```bash
cd propemi_interactive/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Frontend:
```bash
cd propemi_interactive/frontend
npm install
npm run dev
```

## Optional but recommended demo data

Run once:
```bash
mysql -u root -p < propemi_interactive/customer_demo_seed.sql
```

Then login:
- Admin: `admin / admin123`
- Customer: `cust01 / pass01`
- Agent: `agent02 / agent02`
