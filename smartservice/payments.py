#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
customer_id = form.getvalue("id") or 1
booking_id = form.getvalue("bid")  # Passed when coming from a specific order

# --- DATABASE CONNECTION ---
con = pymysql.connect(host="localhost", user="root", password="", database="smartservice",
                      cursorclass=pymysql.cursors.DictCursor)
cur = con.cursor()

# 1. Handle New Payment Submission
if form.getvalue("process_pay"):
    bid = form.getvalue("bid")
    amt = form.getvalue("amt")
    method = form.getvalue("method")

    try:
        cur.execute(
            "INSERT INTO payments (booking_id, customer_id, amount, method, status) VALUES (%s, %s, %s, %s, 'Paid')",
            (bid, customer_id, amt, method))
        con.commit()
        print("<script>alert('Payment Recorded Successfully!'); window.location.href='payments.py?id=" + str(
            customer_id) + "';</script>")
    except Exception as e:
        print(f"Error: {e}")

# 2. Fetch Pending Payment (if bid is provided)
order_to_pay = None
if booking_id:
    cur.execute("SELECT id, amount, service_type FROM bookings WHERE id=%s AND customer_id=%s",
                (booking_id, customer_id))
    order_to_pay = cur.fetchone()

# 3. Fetch Payment History
cur.execute("""
    SELECT p.*, b.service_type 
    FROM payments p 
    JOIN bookings b ON p.booking_id = b.id 
    WHERE p.customer_id=%s ORDER BY p.payment_date DESC
""", (customer_id,))
history = cur.fetchall()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Payments & Invoices | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background: #f8f9fa; font-family: 'Segoe UI', sans-serif; }}
        .pay-card {{ border-radius: 15px; border: none; box-shadow: 0 5px 15px rgba(0,0,0,0.05); }}
        .method-btn {{ border: 2px solid #eee; padding: 15px; border-radius: 10px; cursor: pointer; transition: 0.3s; display: block; }}
        input[type="radio"]:checked + .method-btn {{ border-color: #0d6efd; background: #f0f7ff; }}
    </style>
</head>
<body>

<div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="fw-bold text-dark">Payments & Invoices</h2>
        <a href="customer_dashboard.py?id={customer_id}" class="btn btn-outline-secondary">Back to Dashboard</a>
    </div>

    <div class="row g-4">
        {f'''
        <div class="col-lg-4">
            <div class="card pay-card p-4">
                <h5 class="fw-bold mb-3">Pay for Order #SRV-{order_to_pay['id']}</h5>
                <p class="text-muted">Service: {order_to_pay['service_type']}</p>
                <h3 class="text-primary fw-bold mb-4">₹{order_to_pay['amount']}</h3>

                <form method="post">
                    <input type="hidden" name="bid" value="{order_to_pay['id']}">
                    <input type="hidden" name="amt" value="{order_to_pay['amount']}">

                    <div class="mb-3">
                        <label class="form-label small fw-bold">Select Method</label>
                        <div class="mb-2">
                            <input type="radio" name="method" value="Online" id="m1" class="btn-check" required>
                            <label class="method-btn w-100" for="m1">
                                <i class="bi bi-credit-card me-2"></i> Online (UPI/Card)
                            </label>
                        </div>
                        <div>
                            <input type="radio" name="method" value="Cash on Delivery" id="m2" class="btn-check">
                            <label class="method-btn w-100" for="m2">
                                <i class="bi bi-cash me-2"></i> Cash on Delivery
                            </label>
                        </div>
                    </div>
                    <button type="submit" name="process_pay" value="1" class="btn btn-primary w-100 py-3 fw-bold">Complete Payment</button>
                </form>
            </div>
        </div>
        ''' if order_to_pay else '<div class="col-lg-4"><div class="alert alert-info py-4">Select an order from history to process a new payment.</div></div>'}

        <div class="col-lg-8">
            <div class="card pay-card">
                <div class="card-header bg-white py-3">
                    <h5 class="mb-0 fw-bold">Payment History</h5>
                </div>
                <div class="card-body p-0">
                    <div class="table-responsive">
                        <table class="table table-hover mb-0 align-middle">
                            <thead class="table-light">
                                <tr>
                                    <th class="ps-4">Order ID</th>
                                    <th>Method</th>
                                    <th>Amount</th>
                                    <th>Status</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {"".join([f'''
                                <tr>
                                    <td class="ps-4">
                                        <span class="fw-bold">#SRV-{r['booking_id']}</span><br>
                                        <small class="text-muted">{r['payment_date'].strftime('%d %b, %Y')}</small>
                                    </td>
                                    <td>{r['method']}</td>
                                    <td class="fw-bold text-dark">₹{r['amount']}</td>
                                    <td><span class="badge bg-success">Success</span></td>
                                    <td>
                                        <a href="generate_invoice.py?bid={r['booking_id']}" class="btn btn-sm btn-outline-danger">
                                            <i class="bi bi-file-earmark-pdf"></i> Invoice
                                        </a>
                                    </td>
                                </tr>
                                ''' for r in history]) if history else '<tr><td colspan="5" class="text-center py-4">No payments found.</td></tr>'}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

</body>
</html>
""")
con.close()