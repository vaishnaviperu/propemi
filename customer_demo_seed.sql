USE RealEstateEMI;

-- Make sure cust01 login works and is linked to a Customer row.
UPDATE User_Logic SET password='pass01', role='CUSTOMER' WHERE username='cust01';
INSERT INTO User_Logic (username, password, role)
SELECT 'cust01', 'pass01', 'CUSTOMER'
WHERE NOT EXISTS (SELECT 1 FROM User_Logic WHERE username='cust01');

SET @cust_user_id := (SELECT user_id FROM User_Logic WHERE username='cust01' LIMIT 1);
INSERT INTO Customer (user_id, customer_name, email, phone, address)
SELECT @cust_user_id, 'Customer Demo', 'cust01.demo@example.com', '9000000001', 'Chennai'
WHERE NOT EXISTS (SELECT 1 FROM Customer WHERE user_id=@cust_user_id);
SET @cust_id := (SELECT customer_id FROM Customer WHERE user_id=@cust_user_id LIMIT 1);

-- Make sure there is a linked demo agent.
UPDATE User_Logic SET password='agent02', role='AGENT' WHERE username='agent02';
INSERT INTO User_Logic (username, password, role)
SELECT 'agent02', 'agent02', 'AGENT'
WHERE NOT EXISTS (SELECT 1 FROM User_Logic WHERE username='agent02');
SET @agent_user_id := (SELECT user_id FROM User_Logic WHERE username='agent02' LIMIT 1);
INSERT INTO Agent (user_id, agent_name, phone, commission_rate)
SELECT @agent_user_id, 'Demo Agent', '9876543210', 2.50
WHERE NOT EXISTS (SELECT 1 FROM Agent WHERE user_id=@agent_user_id);
SET @agent_id := (SELECT agent_id FROM Agent WHERE user_id=@agent_user_id LIMIT 1);

-- Add an AVAILABLE Chennai flat so Chennai search always returns a bookable flat.
SET @chennai_project := (SELECT project_id FROM Project WHERE location LIKE '%Chennai%' LIMIT 1);
INSERT INTO Project (project_name, location, developer_name)
SELECT 'Ocean View', 'Chennai', 'BlueWave Constructions'
WHERE @chennai_project IS NULL;
SET @chennai_project := (SELECT project_id FROM Project WHERE location LIKE '%Chennai%' LIMIT 1);

INSERT INTO Property (project_id, property_type, price, status)
VALUES (@chennai_project, 'Apartment', 750000, 'AVAILABLE');

-- Add one existing booked flat + loan + EMI + payment for cust01 so My Bookings/My Loans/My EMI/My Payments are not empty.
INSERT INTO Property (project_id, property_type, price, status)
VALUES (@chennai_project, 'Villa', 1200000, 'BOOKED');
SET @booked_property := LAST_INSERT_ID();

INSERT INTO Booking (customer_id, property_id, agent_id, booking_date, booking_amount, status)
VALUES (@cust_id, @booked_property, @agent_id, CURDATE(), 150000, 'ACTIVE');
SET @booking_id := LAST_INSERT_ID();

INSERT INTO Payments (booking_id, amount, payment_date, payment_type)
VALUES (@booking_id, 150000, CURDATE(), 'BOOKING');

INSERT INTO Loan (booking_id, loan_amount, interest_rate, tenure_months)
VALUES (@booking_id, 1050000, 8.50, 12);
SET @loan_id := LAST_INSERT_ID();

INSERT INTO EMI_Scheduler (loan_id, due_date, emi_amount, status) VALUES
(@loan_id, DATE_ADD(CURDATE(), INTERVAL 30 DAY), 95000, 'UNPAID'),
(@loan_id, DATE_ADD(CURDATE(), INTERVAL 60 DAY), 95000, 'UNPAID'),
(@loan_id, DATE_ADD(CURDATE(), INTERVAL 90 DAY), 95000, 'UNPAID');

SELECT 'Demo customer data inserted. Login cust01 / pass01' AS message;
