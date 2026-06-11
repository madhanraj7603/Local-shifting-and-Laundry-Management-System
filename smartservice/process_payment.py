#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, random, string

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()


# --- FIX FOR ERROR 4078: Safe Extraction ---
def get_single(field):
    val = form.getvalue(field)
    return val[0] if isinstance(val, list) else val


booking_id = get_single("booking_id")
customer_id = get_single("id")


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""
booking_details = None

try:
    con = get_db()
    cur = con.cursor()

    # --- PROCESS PAYMENT ACTION ---
    if form.getvalue("confirm_payment") and booking_id:
        selected_method = form.getvalue("method")

        # 1. Fetch the amount FIRST to fix the 'name amount is not defined' error
        cur.execute("SELECT amount FROM bookings WHERE id=%s", (booking_id,))
        booking_res = cur.fetchone()
        amount = booking_res['amount'] if booking_res else 0

        # Map UI selection to Database ENUM: 'Online', 'COD', or 'Wallet'
        db_method = 'COD' if selected_method == 'COD' else 'Online'

        # Generate dummy transaction ID
        txn_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        pay_status = 'Paid' if db_method == 'Online' else 'Pending'

        # Update Booking with payment details
        cur.execute("""
            UPDATE bookings 
            SET payment_method=%s, payment_status=%s, transaction_id=%s 
            WHERE id=%s
        """, (db_method, pay_status, txn_id, booking_id))

        # Log for Admin Notification
        cur.execute("INSERT INTO notifications (type, message) VALUES (%s, %s)",
                    ('Payment', f"Payment of {pay_status} via {selected_method} for #BK-{booking_id}"))

        # Notification using the now-defined 'amount' variable
        cur.execute("INSERT INTO notifications (type, message, user_type) VALUES (%s, %s, %s)",
                    ('Payment', f"New Payment of ₹{amount} received for #BK-{booking_id}", 'Admin'))

        con.commit()

        # Redirect with Success Alert
        print(
            f"<script>alert('Payment Successful! ID: {txn_id}'); window.location.href='customer_dashboard.py?id={customer_id}';</script>")

    # Fetch Booking Amount for initial UI display
    if booking_id:
        cur.execute("SELECT amount FROM bookings WHERE id=%s", (booking_id,))
        booking_details = cur.fetchone()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger shadow-sm'><strong>Error:</strong> {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Complete Payment | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f8f9fa; font-family: 'Segoe UI', sans-serif; }}
        .payment-card {{ max-width: 500px; margin: 50px auto; border: none; border-radius: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }}
        .method-btn {{ cursor: pointer; border: 2px solid #eee; border-radius: 12px; transition: 0.3s; display: block; }}
        input[type="radio"] {{ display: none; }}
        input[type="radio"]:checked + .method-btn {{ border-color: #0d6efd; background-color: #f0f7ff; color: #0d6efd; }}
    </style>
</head>
<body>
<div class="container">
    <div class="card payment-card p-4">
        <h3 class="fw-bold text-center mb-4">Secure Checkout</h3>
        {message}
        <div class="bg-light p-3 rounded-3 mb-4 d-flex justify-content-between">
            <span class="text-muted">Order ID:</span>
            <span class="fw-bold">#BK-{booking_id}</span>
        </div>
        <div class="text-center mb-4">
            <h1 class="fw-bold">₹{booking_details['amount'] if booking_details else '0'}</h1>
            <p class="text-muted">Total Amount Due</p>
        </div>
        <form method="POST">
            <input type="hidden" name="booking_id" value="{booking_id}">
            <input type="hidden" name="id" value="{customer_id}">
            <p class="small text-muted mb-3 fw-bold">SELECT PAYMENT METHOD</p>
            <div class="mb-2">
                <input type="radio" name="method" value="UPI" id="upi" checked>
                <label class="p-3 method-btn" for="upi"><i class="bi bi-phone me-2"></i> UPI (GPay, PhonePe)</label>
            </div>
            <div class="mb-2">
                <input type="radio" name="method" value="Card" id="card">
                <label class="p-3 method-btn" for="card"><i class="bi bi-credit-card me-2"></i> Credit / Debit Card</label>
            </div>
            <div class="mb-4">
                <input type="radio" name="method" value="COD" id="cod">
                <label class="p-3 method-btn" for="cod"><i class="bi bi-cash me-2"></i> Cash on Delivery</label>
            </div>
            <button type="submit" name="confirm_payment" value="1" class="btn btn-primary w-100 btn-lg rounded-pill shadow">Confirm & Pay</button>
        </form>
    </div>
</div>
</body>
</html>
""")