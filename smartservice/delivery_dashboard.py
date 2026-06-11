#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys
from datetime import date

# Ensure UTF-8 encoding for standard output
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
        database="smartservice", #
        cursorclass=pymysql.cursors.DictCursor
    )

# --- FETCH DASHBOARD DATA ---
stats = {'total': 0, 'pickup': 0, 'progress': 0, 'completed': 0, 'today': 0}
dm_name = "Delivery Manager"

try:
    con = get_db()
    cur = con.cursor()

    # 1. Fetch Manager Name
    cur.execute("SELECT full_name FROM delivery_managers WHERE id=%s", (dm_id,))
    res = cur.fetchone()
    if res:
        dm_name = res['full_name']

    # 2. FIXED: Count Total Assigned (Ensuring it counts every row linked to this ID)
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE delivery_manager_id=%s", (dm_id,))
    stats['total'] = cur.fetchone()['c']

    # 3. Count Pending Pickups
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE delivery_manager_id=%s AND LOWER(status)='pickup assigned'", (dm_id,))
    stats['pickup'] = cur.fetchone()['c']

    # 4. Count In Progress
    cur.execute("""
        SELECT COUNT(*) as c 
        FROM bookings 
        WHERE delivery_manager_id=%s 
        AND LOWER(status) IN ('picked up', 'out for delivery', 'in transit')
    """, (dm_id,))
    stats['progress'] = cur.fetchone()['c']

    # 5. FIXED: Count Completed (Expanded to catch all final states)
    cur.execute("""
        SELECT COUNT(*) as c 
        FROM bookings 
        WHERE delivery_manager_id=%s 
        AND LOWER(status) IN ('delivered', 'completed', 'success')
    """, (dm_id,))
    stats['completed'] = cur.fetchone()['c']

    # 6. Count Today's Tasks
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE delivery_manager_id=%s AND DATE(created_at) = CURDATE()", (dm_id,))
    stats['today'] = cur.fetchone()['c']

    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {str(e)}</div>")

# --- HTML OUTPUT ---
print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}

       .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 250px; z-index: 1000;
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .main-content {{ margin-left: 250px; padding: 30px; }}

        .stat-card {{ background: white; border-radius: 12px; padding: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; border: none; height: 100%; }}
        .quick-btn {{ background: white; border-radius: 15px; padding: 25px; text-align: center; display: block; text-decoration: none; color: #333; transition: 0.3s; border: 1px solid #eee; }}
        .quick-btn:hover {{ transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.1); border-color: var(--accent-blue); }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Delivery Portal</p>
    </div>
    <nav class="mt-3">
        <a href="delivery_dashboard.py?id={dm_id}" class="active"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="dm_pickups.py?id={dm_id}"><i class="bi bi-box-seam me-2"></i> Pickup Orders</a>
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
            <h2 class="fw-bold mb-0">Welcome, {dm_name}</h2>
            <p class="text-muted">Overview of your delivery performance.</p>
        </div>
        <div class="badge bg-white text-dark shadow-sm p-3 border rounded-pill">
            <i class="bi bi-calendar3 me-2 text-primary"></i> {date.today().strftime('%d %b, %Y')}
        </div>
    </div>

    <div class="row g-4 mb-5">
        <div class="col-md-3">
            <div class="stat-card border-bottom border-primary border-4">
                <i class="bi bi-list-task fs-1 text-primary mb-2"></i>
                <h2 class="fw-bold">{stats['total']}</h2>
                <small class="text-muted fw-bold">TOTAL ASSIGNED</small>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card border-bottom border-warning border-4">
                <i class="bi bi-box-seam fs-1 text-warning mb-2"></i>
                <h2 class="fw-bold">{stats['pickup']}</h2>
                <small class="text-muted fw-bold">PICKUP ORDERS</small>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card border-bottom border-info border-4">
                <i class="bi bi-bicycle fs-1 text-info mb-2"></i>
                <h2 class="fw-bold">{stats['progress']}</h2>
                <small class="text-muted fw-bold">IN PROGRESS</small>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card border-bottom border-success border-4">
                <i class="bi bi-check-circle fs-1 text-success mb-2"></i>
                <h2 class="fw-bold">{stats['completed']}</h2>
                <small class="text-muted fw-bold">COMPLETED</small>
            </div>
        </div>
    </div>

    <h5 class="fw-bold mb-3">Quick Options</h5>
    <div class="row g-4">
        <div class="col-md-3">
            <a href="dm_pickups.py?id={dm_id}" class="quick-btn shadow-sm">
                <i class="bi bi-box-arrow-in-down fs-2 text-warning mb-2"></i>
                <h6 class="fw-bold">View Pickups</h6>
            </a>
        </div>
        <div class="col-md-3">
            <a href="dm_deliveries.py?id={dm_id}" class="quick-btn shadow-sm">
                <i class="bi bi-truck-flatbed fs-2 text-primary mb-2"></i>
                <h6 class="fw-bold">View Deliveries</h6>
            </a>
        </div>
        <div class="col-md-3">
            <a href="dm_status.py?id={dm_id}" class="quick-btn shadow-sm">
                <i class="bi bi-pencil-square fs-2 text-info mb-2"></i>
                <h6 class="fw-bold">Update Status</h6>
            </a>
        </div>
        <div class="col-md-3">
            <a href="dm_earnings.py?id={dm_id}" class="quick-btn shadow-sm">
                <i class="bi bi-wallet2 fs-2 text-success mb-2"></i>
                <h6 class="fw-bold">View Earnings</h6>
            </a>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")