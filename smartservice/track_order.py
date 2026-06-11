#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
customer_id = form.getvalue("id") or 1

# --- DATABASE CONNECTION ---
orders = []
try:
    con = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )
    cur = con.cursor()
    cur.execute("SELECT * FROM bookings WHERE customer_id=%s ORDER BY id DESC", (customer_id,))
    orders = cur.fetchall()
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {e}</div>")

# Standardized Status flow synchronized with provider and database ENUMs
status_steps = ["New", "Pickup Assigned", "Picked Up", "In Service", "Out For Delivery", "Completed"]

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Track Orders | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}
        .order-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 25px; }}
        .status-badge {{ padding: 6px 12px; border-radius: 50px; font-size: 0.8rem; font-weight: 600; }}
        .progress-tiny {{ height: 8px; border-radius: 10px; background-color: #e9ecef; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Customer Portal</p>
    </div>
    <nav class="mt-3">
        <a href="customer_dashboard.py?id={customer_id}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="book_service.py?id={customer_id}"><i class="bi bi-plus-circle me-2"></i> Book Service</a>
        <a href="track_order.py?id={customer_id}" class="active"><i class="bi bi-truck me-2"></i> Track Order</a>
        <a href="booking_history.py?id={customer_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="profile.py?id={customer_id}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h2 class="fw-bold mb-4">Track Your Orders</h2>
    <div class="container-fluid p-0">
""")

for row in orders:
    current_status = row['status'] if row['status'] else "New"
    payment_status = row.get('payment_status', 'Pending')

    # Calculate Progress
    try:
        idx = status_steps.index(current_status)
        progress_pct = int((idx / (len(status_steps) - 1)) * 100)
    except:
        progress_pct = 5

    # --- ACTION BUTTON LOGIC ---
    action_html = ""

    # 1. SHOW RECEIPT OPTION (If Paid)
    if payment_status == "Paid":
        action_html += f'<a href="receipt.py?bid={row["id"]}" class="btn btn-outline-info btn-sm w-100 mb-2 shadow-sm"><i class="bi bi-file-earmark-pdf me-1"></i> Receipt</a>'

    # 2. SHOW PAYMENT OPTION (If Pending and not Cancelled)
    elif payment_status != "Paid" and current_status != "Cancelled":
        action_html += f'<a href="process_payment.py?id={customer_id}&booking_id={row["id"]}" class="btn btn-success btn-sm w-100 mb-2 shadow-sm"><i class="bi bi-credit-card me-1"></i> Pay Now</a>'

    # 3. SHOW RATING OPTION (If Completed)
    if current_status == "Completed":
        action_html += f'<a href="ratings_reviews.py?id={customer_id}&bid={row["id"]}" class="btn btn-warning btn-sm w-100 mb-2 shadow-sm"><i class="bi bi-star-fill me-1"></i> Rate Service</a>'

    # Default Details Button
    action_html += f'<a href="details.py?bid={row["id"]}" class="btn btn-light border btn-sm w-100 mb-2">Details</a>'

    # Color Mapping for Badge
    s_class = "bg-primary-subtle text-primary"
    if current_status == "Completed":
        s_class = "bg-success-subtle text-success"
    elif "Delivery" in current_status:
        s_class = "bg-info-subtle text-info"
    elif "Service" in current_status:
        s_class = "bg-warning-subtle text-warning"

    print(f"""
        <div class="order-card p-4">
            <div class="row align-items-center">
                <div class="col-md-3">
                    <small class="text-muted d-block text-uppercase fw-bold" style="font-size: 0.65rem;">Order Reference</small>
                    <span class="fw-bold text-dark">#BK-{row['id']}</span>
                </div>
                <div class="col-md-2">
                    <small class="text-muted d-block text-uppercase fw-bold" style="font-size: 0.65rem;">Service</small>
                    <h6 class="m-0 fw-bold">{row['service_type']}</h6>
                </div>
                <div class="col-md-3">
                    <small class="text-muted d-block text-uppercase fw-bold" style="font-size: 0.65rem;">Status</small>
                    <span class="badge {s_class} status-badge">{current_status}</span>
                </div>
                <div class="col-md-2">
                    <small class="text-muted d-block text-uppercase fw-bold" style="font-size: 0.65rem;">Amount</small>
                    <span class="fw-bold text-dark">₹{row['amount']}</span>
                    <small class="d-block {"text-success" if payment_status == "Paid" else "text-danger"}" style="font-size: 0.7rem;">{payment_status}</small>
                </div>
                <div class="col-md-2">
                    {action_html}
                </div>
            </div>
            <div class="mt-4">
                <div class="progress progress-tiny">
                    <div class="progress-bar bg-primary progress-bar-striped progress-bar-animated" style="width: {progress_pct}%"></div>
                </div>
            </div>
        </div>
    """)

print("""
    </div>
</div>
</body>
</html>
""")