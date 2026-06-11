#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, urllib.parse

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

# --- ACTION: MARK AS PICKED UP ---
if form.getvalue("action") == "confirm_pickup":
    bid = form.getvalue("bid")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("UPDATE bookings SET status='Picked Up' WHERE id=%s AND delivery_manager_id=%s", (bid, dm_id))
        con.commit()
        con.close()
        message = """
            <div class='alert alert-success alert-dismissible fade show shadow-sm' role='alert'>
                <i class='bi bi-check-circle-fill me-2'></i> Order marked as <strong>Picked Up</strong> successfully!
                <button type='button' class='btn-close' data-bs-dismiss='alert' aria-label='Close'></button>
            </div>
        """
    except Exception as e:
        message = f"<div class='alert alert-danger'>Error: {e}</div>"

# --- UI START ---
print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pickup Tasks | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .main-content {{ margin-left: 16.66%; padding: 30px; }}
        .order-card {{ background: white; border-radius: 12px; border: none; transition: 0.3s; }}
        .order-card:hover {{ transform: translateY(-3px); box-shadow: 0 10px 20px rgba(0,0,0,0.08) !important; }}
        .btn-call {{ background-color: #28a745; color: white; }}
        .btn-call:hover {{ background-color: #218838; color: white; }}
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
        <a href="dm_pickups.py?id={dm_id}" class="active"><i class="bi bi-box-seam me-2"></i> Pickup Orders</a>
        <a href="dm_deliveries.py?id={dm_id}"><i class="bi bi-truck me-2"></i> Delivery Orders</a>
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
            <h2 class="fw-bold mb-0">Pickup Orders</h2>
            <p class="text-muted">Orders ready for pickup from customer locations.</p>
        </div>
    </div>

    {message}

    <div class="row">
""")

try:
    con = get_db()
    cur = con.cursor()

    # CORRECTED QUERY: Use 'mobile_number' for customer and 'business_name' for provider
    cur.execute("""
        SELECT b.*, c.full_name as cust_name, c.mobile_number as cust_mobile, s.business_name as provider_name 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id
        LEFT JOIN service_providers s ON b.provider_id = s.id
        WHERE b.delivery_manager_id = %s AND b.status = 'Pickup Assigned'
        ORDER BY b.pickup_date ASC, b.pickup_time ASC
    """, (dm_id,))

    rows = cur.fetchall()

    if not rows:
        print("<div class='col-12 text-center py-5'><h5 class='text-muted'>No Pending Pickups</h5></div>")
    else:
        for row in rows:
            # Generate Google Maps link based on pickup address
            encoded_addr = urllib.parse.quote(row['pickup_address'])
            map_url = f"https://www.google.com/maps/search/?api=1&query={encoded_addr}"

            print(f"""
            <div class="col-12 mb-3">
                <div class="card order-card shadow-sm p-4">
                    <div class="row align-items-center">
                        <div class="col-md-2 border-end text-center">
                            <span class="badge bg-primary-subtle text-primary mb-2 px-3">#BK-{row['id']}</span>
                            <h6 class="fw-bold mb-0">{row['service_type']}</h6>
                        </div>

                        <div class="col-md-3 border-end">
                            <small class="text-muted d-block">CUSTOMER</small>
                            <span class="fw-bold d-block">{row['cust_name']}</span>
                            <a href="tel:{row['cust_mobile']}" class="btn btn-sm btn-call mt-2 rounded-pill px-3">
                                <i class="bi bi-telephone-fill me-1"></i> Call Customer
                            </a>
                        </div>

                        <div class="col-md-3 border-end">
                            <small class="text-muted d-block">PICKUP ADDRESS</small>
                            <small class="text-dark d-block mb-2"><i class="bi bi-geo-alt-fill text-danger me-1"></i>{row['pickup_address']}</small>
                            <a href="{map_url}" target="_blank" class="btn btn-sm btn-outline-primary rounded-pill px-3">
                                <i class="bi bi-map-fill me-1"></i> Locate in Map
                            </a>
                        </div>

                        <div class="col-md-2 border-end">
                            <small class="text-muted d-block">SCHEDULE</small>
                            <span class="fw-bold d-block small">{row['pickup_date']}</span>
                            <span class="fw-bold d-block small text-primary">{row['pickup_time']}</span>
                        </div>

                        <div class="col-md-2 text-end">
                            <a href="dm_pickups.py?id={dm_id}&action=confirm_pickup&bid={row['id']}" 
                               class="btn btn-warning fw-bold shadow-sm text-dark w-100"
                               onclick="return confirm('Confirm pickup?')">
                                <i class="bi bi-box-seam me-1"></i> Picked Up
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
</body>
</html>
""")