#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
pid = form.getvalue("id") or 1

# --- DATABASE CONNECTION ---
def get_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )

# --- FETCH COORDINATION DATA ---
coordination_tasks = []
try:
    con = get_db()
    cur = con.cursor()
    # Corrected SQL: Using 'full_name' and 'mobile' from delivery_managers table
    # Also fetching pickup_time as requested
    sql = """
        SELECT b.id, b.status, b.service_type, b.pickup_date, b.pickup_time, b.delivery_date, 
               c.full_name as customer_name,
               dm.full_name as manager_name, dm.mobile as manager_phone
        FROM bookings b
        JOIN customer_registration c ON b.customer_id = c.id
        LEFT JOIN delivery_managers dm ON b.delivery_manager_id = dm.id
        WHERE b.provider_id = %s AND b.status IN ('Pickup Assigned', 'Ready for Delivery', 'Out for Delivery')
        ORDER BY b.id DESC
    """
    cur.execute(sql, (pid,))
    coordination_tasks = cur.fetchall()
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {e}</div>")

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Delivery Coordination | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}
        .coord-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px; }}
        .manager-chip {{ background: #f8f9fa; border-radius: 10px; padding: 15px; border-left: 4px solid #3498db; }}
        .status-pill {{ font-size: 0.75rem; padding: 5px 12px; border-radius: 50px; font-weight: bold; text-transform: uppercase; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Provider Portal</p>
    </div>
    <nav class="mt-3">
        <a href="provider_dashboard.py?id={pid}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="provider_orders.py?id={pid}"><i class="bi bi-list-task me-2"></i> Assigned Orders</a>
        <a href="provider_coordination.py?id={pid}" class="active"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" ><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h2 class="fw-bold mb-1">Delivery Coordination</h2>
    <p class="text-muted mb-4">Coordinate pickups and drop-offs with assigned delivery managers.</p>

    <div class="container-fluid p-0">
""")

if not coordination_tasks:
    print("""
    <div class="text-center py-5 bg-white rounded-4 shadow-sm">
        <i class="bi bi-truck-flatbed display-4 text-muted"></i>
        <p class="mt-3 text-muted">No active deliveries to coordinate right now.</p>
    </div>
    """)

for row in coordination_tasks:
    manager_name = row['manager_name'] if row['manager_name'] else "Waiting for Admin..."
    manager_phone = row['manager_phone'] if row['manager_phone'] else ""

    print(f"""
        <div class="coord-card p-4">
            <div class="row align-items-center">
                <div class="col-md-5">
                    <div class="mb-2">
                        <span class="badge bg-primary-subtle text-primary status-pill">{row['status']}</span>
                        <span class="ms-2 text-muted small">Order #BK-{row['id']}</span>
                    </div>
                    <h5 class="fw-bold mb-1">{row['customer_name']}</h5>
                    <p class="text-info small mb-3 fw-bold">{row['service_type']}</p>

                    <div class="row g-3">
                        <div class="col-4">
                            <small class="text-muted d-block">PICKUP DATE</small>
                            <span class="fw-bold small">{row['pickup_date']}</span>
                        </div>
                        <div class="col-4">
                            <small class="text-muted d-block">PICKUP TIME</small>
                            <span class="fw-bold small text-primary">{row['pickup_time']}</span>
                        </div>
                        <div class="col-4">
                            <small class="text-muted d-block">DELIVERY DATE</small>
                            <span class="fw-bold small">{row['delivery_date'] if row.get('delivery_date') else 'TBD'}</span>
                        </div>
                    </div>
                </div>

                <div class="col-md-7 border-start ps-4">
                    <h6 class="fw-bold mb-3"><i class="bi bi-person-badge me-2"></i>Assigned Delivery Manager</h6>
                    <div class="manager-chip d-flex align-items-center justify-content-between">
                        <div>
                            <p class="mb-0 fw-bold">{manager_name}</p>
                            <p class="mb-0 small text-muted">
                                <i class="bi bi-telephone me-1"></i> {manager_phone if manager_phone else 'N/A'}
                            </p>
                        </div>
                        {f'<a href="tel:{manager_phone}" class="btn btn-success btn-sm rounded-pill px-3 shadow-sm"><i class="bi bi-telephone-outbound me-1"></i> Call Manager</a>' if manager_phone else ''}
                    </div>
                    <div class="mt-3 alert alert-info py-2 small mb-0">
                        <i class="bi bi-info-circle me-1"></i> 
                        Coordinate with the manager for smooth item handover.
                    </div>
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