#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
booking_id = form.getvalue("bid")

# --- DATABASE CONNECTION & DATA RETRIEVAL ---
booking = None
try:
    con = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )
    cur = con.cursor()

    # Query focused on booking details and progress
    query = "SELECT * FROM bookings WHERE id = %s"
    cur.execute(query, (booking_id,))
    booking = cur.fetchone()
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {e}</div>")

if not booking:
    print("<h3>Order not found.</h3>")
    sys.exit()

# Define progress steps based on database ENUM
status_steps = ["New", "Pickup Assigned", "Picked Up", "In Service", "Out For Delivery", "Completed"]
current_status = booking['status'] or "New"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Order Progress #BK-{booking['id']}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f8f9fa; font-family: 'Segoe UI', sans-serif; }}
        .detail-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 12px rgba(0,0,0,0.08); padding: 30px; margin-top: 30px; }}
        .status-timeline {{ display: flex; justify-content: space-between; margin-top: 40px; position: relative; padding-bottom: 20px; }}
        .status-timeline::before {{ content: ''; position: absolute; top: 15px; left: 0; width: 100%; height: 4px; background: #e9ecef; z-index: 1; }}
        .step {{ z-index: 2; text-align: center; width: 100px; }}
        .step-icon {{ width: 35px; height: 35px; border-radius: 50%; background: #e9ecef; display: flex; align-items: center; justify-content: center; margin: 0 auto 10px; font-weight: bold; color: #6c757d; }}
        .step.active .step-icon {{ background: #0d6efd; color: white; }}
        .step.completed .step-icon {{ background: #198754; color: white; }}
        .info-label {{ color: #6c757d; font-size: 0.85rem; font-weight: 600; text-transform: uppercase; }}
        .info-value {{ color: #212529; font-weight: 500; }}
    </style>
</head>
<body>

<div class="container pb-5">
    <div class="d-flex justify-content-between align-items-center mt-4">
        <h2 class="fw-bold">Tracking <span class="text-primary">#BK-{booking['id']}</span></h2>
        <a href="track_order.py?id={booking['customer_id']}" class="btn btn-outline-secondary btn-sm"><i class="bi bi-arrow-left"></i> Back</a>
    </div>

    <div class="detail-card">
        <h5 class="fw-bold mb-4"><i class="bi bi-geo-alt me-2 text-primary"></i>Service Progress</h5>

        <div class="status-timeline mb-5">
""")

# Generate dynamic timeline steps
found_current = False
for step in status_steps:
    is_completed = False
    is_active = False

    if step == current_status:
        is_active = True
        found_current = True
    elif not found_current:
        is_completed = True

    status_class = "completed" if is_completed else ("active" if is_active else "")
    icon = '<i class="bi bi-check-lg"></i>' if is_completed else '<i class="bi bi-dot"></i>'

    print(f"""
        <div class="step {status_class}">
            <div class="step-icon">{icon}</div>
            <small class="fw-bold d-block" style="font-size: 0.7rem;">{step}</small>
        </div>
    """)

print(f"""
        </div>

        <div class="row g-4 mt-2">
            <div class="col-md-4">
                <div class="p-3 border rounded shadow-sm">
                    <div class="info-label">Service Type</div>
                    <div class="info-value h5 mb-0">{booking['service_type']}</div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="p-3 border rounded shadow-sm">
                    <div class="info-label">Pickup Schedule</div>
                    <div class="info-value">{booking['pickup_date']} at {booking['pickup_time']}</div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="p-3 border rounded shadow-sm">
                    <div class="info-label">Status</div>
                    <div class="info-value text-primary fw-bold">{booking['status']}</div>
                </div>
            </div>

            <div class="col-12 mt-4">
                <h6 class="fw-bold border-bottom pb-2">Order Details</h6>
                <div class="row">
                    <div class="col-md-6 mb-3">
                        <div class="info-label">Pickup Address</div>
                        <div class="info-value text-muted">{booking['pickup_address']}</div>
                    </div>
                    <div class="col-md-6 mb-3">
                        <div class="info-label">Items / Details</div>
                        <div class="info-value text-muted">{booking['items_detail']}</div>
                    </div>
                    <div class="col-md-6">
                        <div class="info-label">Payment Status</div>
                        <div class="info-value"><span class="badge bg-light text-dark border">{booking['payment_status']}</span></div>
                    </div>
                    <div class="col-md-6">
                        <div class="info-label">Total Amount</div>
                        <div class="info-value fw-bold text-success">₹{booking['amount']}</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

</body>
</html>
""")