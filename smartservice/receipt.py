#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()

# Safe extraction to prevent "Illegal parameter" errors
def get_single(field):
    val = form.getvalue(field)
    return val[0] if isinstance(val, list) else val

booking_id = get_single("bid")

def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )

order = None
customer = None

try:
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM bookings WHERE id=%s", (booking_id,))
    order = cur.fetchone()
    if order:
        cur.execute("SELECT * FROM customer_registration WHERE id=%s", (order['customer_id'],))
        customer = cur.fetchone()
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Error: {e}</div>")

if not order or order['payment_status'] != 'Paid':
    print("<div class='container mt-5 text-center'><h3>Receipt not available. Payment is pending.</h3></div>")
    sys.exit()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Receipt_#BK-{booking_id}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; }}
        .receipt-wrapper {{ max-width: 800px; margin: 30px auto; background: white; padding: 40px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.05); }}
        @media print {{
            .no-print {{ display: none !important; }}
            body {{ background: white; padding: 0; }}
            .receipt-wrapper {{ box-shadow: none; margin: 0; width: 100%; }}
        }}
    </style>
</head>
<body>

<div class="container no-print mt-4 text-center">
    <a href="track_order.py?id={order['customer_id']}" class="btn btn-outline-secondary me-2">
        <i class="bi bi-arrow-left"></i> Back
    </a>
    <button class="btn btn-primary shadow" onclick="window.print()">
        <i class="bi bi-download me-2"></i>Download / Print Receipt
    </button>
</div>

<div class="receipt-wrapper" id="receiptContent">
    <div class="d-flex justify-content-between border-bottom pb-3 mb-4">
        <h2 class="fw-bold text-primary">ServiceEase</h2>
        <div class="text-end">
            <h4 class="fw-bold">INVOICE</h4>
            <p class="text-muted small">#BK-{booking_id}</p>
        </div>
    </div>

    <div class="row mb-4">
        <div class="col-6">
            <p class="text-muted small mb-0">BILLED TO</p>
            <h6 class="fw-bold">{customer['full_name'] if customer else 'Customer'}</h6>
            <p class="small text-muted">{order['pickup_address']}</p>
        </div>
        <div class="col-6 text-end">
            <p class="text-muted small mb-0">PAYMENT INFO</p>
            <p class="small m-0">Date: {order['created_at'].strftime('%d %b, %Y') if order['created_at'] else 'N/A'}</p>
            <p class="small m-0">Method: {order['payment_method']}</p>
            <p class="small">TXN ID: {order['transaction_id']}</p>
        </div>
    </div>

    <table class="table">
        <thead class="table-light">
            <tr><th>Description</th><th class="text-end">Amount</th></tr>
        </thead>
        <tbody>
            <tr>
                <td class="py-3">
                    <h6 class="fw-bold mb-0">{order['service_type']} Service</h6>
                    <small class="text-muted">{order['items_detail']}</small>
                </td>
                <td class="text-end fw-bold py-3">₹{order['amount']}</td>
            </tr>
            <tr class="border-top">
                <td class="text-end fw-bold pt-3 fs-5">TOTAL PAID</td>
                <td class="text-end fw-bold pt-3 fs-5 text-success">₹{order['amount']}</td>
            </tr>
        </tbody>
    </table>

    <div class="text-center mt-5 pt-4 border-top">
        <span class="badge bg-success-subtle text-success px-4 py-2 rounded-pill">
            <i class="bi bi-check-circle-fill me-1"></i> PAYMENT CONFIRMED
        </span>
    </div>
</div>

</body>
</html>
""")