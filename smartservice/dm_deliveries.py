#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, urllib.parse
from datetime import date

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
dm_id = form.getvalue("id") or 1


# --- DATABASE CONNECTION ---
def get_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""

# --- ACTION: MARK AS DELIVERED ---
if form.getvalue("action") == "mark_delivered":
    bid = form.getvalue("bid")
    try:
        con = get_db()
        cur = con.cursor()
        # Update status from 'Out For Delivery' to 'Delivered'
        cur.execute("UPDATE bookings SET status='Delivered' WHERE id=%s AND delivery_manager_id=%s", (bid, dm_id))
        con.commit()
        con.close()
        message = """
            <div class='alert alert-success alert-dismissible fade show shadow-sm' role='alert'>
                <i class='bi bi-house-check-fill me-2'></i> Order marked as <strong>Delivered</strong> successfully!
                <button type='button' class='btn-close' data-bs-dismiss='alert' aria-label='Close'></button>
            </div>
        """
    except Exception as e:
        message = f"<div class='alert alert-danger'>Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Delivery Tasks | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}

       .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 16.66%; z-index: 1000;
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .main-content {{ margin-left: 16.66%; padding: 30px; }}
        .delivery-card {{ background: white; border-radius: 12px; border: none; transition: 0.3s; border-left: 5px solid var(--accent-blue); }}
        .delivery-card:hover {{ transform: translateY(-3px); box-shadow: 0 10px 20px rgba(0,0,0,0.08) !important; }}

        /* New Button Styles */
        .btn-call {{ background-color: #28a745; color: white; border: none; }}
        .btn-call:hover {{ background-color: #218838; color: white; }}
        .btn-map {{ background-color: #4285F4; color: white; border: none; }}
        .btn-map:hover {{ background-color: #357ae8; color: white; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Delivery Portal</p>
    </div>
    <nav class="mt-3">
        <a href="delivery_dashboard.py?id={dm_id}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="dm_pickups.py?id={dm_id}"><i class="bi bi-box-seam me-2"></i> Pickup Orders</a>
        <a href="dm_deliveries.py?id={dm_id}" class="active"><i class="bi bi-truck me-2"></i> Delivery Orders</a>
        <a href="dm_earnings.py?id={dm_id}"><i class="bi bi-wallet2 me-2"></i> Earnings</a>
        <a href="dm_history.py?id={dm_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="dm_profile.py?id={dm_id}"><i class="bi bi-person-gear me-2"></i> Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
            <h2 class="fw-bold mb-0">Delivery Orders</h2>
            <p class="text-muted">Drop-off tasks for completed services.</p>
        </div>
        <div class="text-end">
             <span class="badge bg-white text-dark shadow-sm p-2 px-3 border rounded-pill small fw-bold">
                <i class="bi bi-clock-history me-1 text-primary"></i> Pending Deliveries
            </span>
        </div>
    </div>

    {message}

    <div class="row">
""")

try:
    con = get_db()
    cur = con.cursor()

    # Query: Updated to join with customer_registration for mobile_number
    cur.execute("""
        SELECT b.*, c.full_name as cust_name, c.mobile_number as cust_mobile, s.business_name as provider_name 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id
        LEFT JOIN service_providers s ON b.provider_id = s.id
        WHERE b.delivery_manager_id = %s AND b.status = 'Out For Delivery'
        ORDER BY b.id DESC
    """, (dm_id,))

    rows = cur.fetchall()

    if not rows:
        print("""
            <div class='col-12 text-center py-5 bg-white rounded-4 shadow-sm mt-3'>
                <i class='bi bi-check2-all fs-1 text-success'></i>
                <h5 class='mt-3 text-muted'>All Deliveries Completed</h5>
                <p class='small text-muted'>No pending drop-offs at the moment.</p>
            </div>
        """)
    else:
        for row in rows:
            # Prepare Maps Link
            dest_address = row['delivery_address'] or row['pickup_address']
            encoded_addr = urllib.parse.quote(dest_address)
            map_url = f"https://www.google.com/maps/search/?api=1&query={encoded_addr}"

            print(f"""
            <div class="col-12 mb-3">
                <div class="card delivery-card shadow-sm p-4">
                    <div class="row align-items-center">
                        <div class="col-md-2 border-end">
                            <span class="badge bg-info-subtle text-info mb-2 px-3">#BK-{row['id']}</span>
                            <h6 class="fw-bold mb-0">{row['service_type']}</h6>
                            <small class="text-muted">Drop-off Task</small>
                        </div>

                        <div class="col-md-4 border-end">
                            <small class="text-muted d-block text-uppercase fw-bold">Customer Contact</small>
                            <span class="fw-bold d-block">{row['cust_name']}</span>
                            <a href="tel:{row['cust_mobile']}" class="btn btn-sm btn-call mt-2 rounded-pill px-3 shadow-sm">
                                <i class="bi bi-telephone-fill me-1"></i> Call: {row['cust_mobile']}
                            </a>
                        </div>

                        <div class="col-md-3 border-end">
                            <small class="text-muted d-block text-uppercase fw-bold">Delivery Address</small>
                            <small class="text-muted d-block mb-2"><i class="bi bi-geo-alt-fill text-primary me-1"></i>{dest_address}</small>
                            <a href="{map_url}" target="_blank" class="btn btn-sm btn-map rounded-pill px-3 shadow-sm">
                                <i class="bi bi-map-fill me-1"></i> Locate in Map
                            </a>
                        </div>

                        <div class="col-md-3 text-end">
                            <a href="dm_deliveries.py?id={dm_id}&action=mark_delivered&bid={row['id']}" 
                               class="btn btn-primary fw-bold px-4 shadow-sm w-100"
                               onclick="return confirm('Is the delivery completed successfully?')">
                                <i class="bi bi-house-check me-2"></i> Mark Delivered
                            </a>
                        </div>
                    </div>
                </div>
            </div>
            """)
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {e}</div>")

print("""
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")