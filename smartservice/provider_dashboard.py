#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
# Get Provider ID from URL (e.g., provider_dashboard.py?id=1)
pid = form.getvalue("id") or 1

# --- DATABASE CONNECTION ---
try:
    con = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )
    cur = con.cursor()

    # 1. Fetch Stats for the Provider Dashboard Cards
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE provider_id=%s", (pid,))
    total_assigned = cur.fetchone()['c']

    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE provider_id=%s AND status='In Service'", (pid,))
    in_progress = cur.fetchone()['c']

    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE provider_id=%s AND status='Completed'", (pid,))
    completed = cur.fetchone()['c']

    # 2. FULLY CORRECTED: Fetch Provider Owner Name
    # Changed table from 'providers' to 'service_providers'
    # Changed column from 'name' to 'owner_name'
    cur.execute("SELECT owner_name FROM service_providers WHERE id=%s", (pid,))
    provider = cur.fetchone()

    # Updated dictionary key to 'owner_name'
    p_name = provider['owner_name'] if provider else "Provider Not Found"

    con.close()
except Exception as e:
    p_name = "User"
    total_assigned = in_progress = completed = 0
print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Provider Dashboard | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* Sidebar - Exact match to customer_dashboard.py */
        .sidebar {{ 
            min-height: 100vh; 
            background: #2c3e50; 
            color: white; 
            position: fixed; 
            width: 16.66%; 
            z-index: 1000; 
        }}
        .sidebar a {{ 
            color: #bdc3c7; 
            text-decoration: none; 
            padding: 12px 20px; 
            display: block; 
            transition: 0.3s; 
        }}
        .sidebar a:hover, .sidebar a.active {{ 
            background: #34495e; 
            color: white; 
            border-left: 4px solid #3498db; 
        }}

        /* Main Content - Right Side */
        .main-content {{ 
            margin-left: 16.66%; 
            padding: 40px; 
            min-height: 100vh; 
        }}

        .stat-card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            border: none;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }}

        .quick-btn {{
            display: block;
            background: white;
            padding: 20px;
            border-radius: 15px;
            text-decoration: none;
            color: #2c3e50;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            transition: 0.3s;
            text-align: center;
        }}
        .quick-btn:hover {{ transform: translateY(-5px); background: #f8f9fa; color: #3498db; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Provider Portal</p>
    </div>
    <nav class="mt-3">
        <a href="provider_dashboard.py?id={pid}" class="active"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="provider_orders.py?id={pid}"><i class="bi bi-list-task me-2"></i>Assigned Orders</a>
        <a href="provider_coordination.py?id={pid}" class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="nav-link"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" class="nav-link"><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="container-fluid p-0">
        <div class="d-flex justify-content-between align-items-center mb-5">
            <div>
                <h1 class="fw-bold m-0 text-dark">Welcome back, {p_name}!</h1>
                <p class="text-muted">Manage your service requests and track performance.</p>
            </div>
        </div>

        <div class="row g-4 mb-5">
            <div class="col-md-4">
                <div class="stat-card">
                    <h6 class="text-muted text-uppercase small fw-bold">Total Assigned</h6>
                    <h2 class="fw-bold m-0 text-primary">{total_assigned}</h2>
                </div>
            </div>
            <div class="col-md-4">
                <div class="stat-card">
                    <h6 class="text-muted text-uppercase small fw-bold">In Progress</h6>
                    <h2 class="fw-bold m-0 text-warning">{in_progress}</h2>
                </div>
            </div>
            <div class="col-md-4">
                <div class="stat-card">
                    <h6 class="text-muted text-uppercase small fw-bold">Completed</h6>
                    <h2 class="fw-bold m-0 text-success">{completed}</h2>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-8">
                <h5 class="fw-bold mb-3">Quick Actions</h5>
                <div class="row g-3">
                    <div class="col-md-4">
                        <a href="assigned_tasks.py?id={pid}" class="quick-btn">
                            <i class="bi bi-clipboard-check fs-3 text-primary"></i><br>
                            <strong>Assigned Tasks</strong>
                        </a>
                    </div>
                    <div class="col-md-4">
                        <a href="service_history.py?id={pid}" class="quick-btn">
                            <i class="bi bi-card-list fs-3 text-success"></i><br>
                            <strong>View History</strong>
                        </a>
                    </div>
                    <div class="col-md-4">
                        <a href="provider_profile.py?id={pid}" class="quick-btn">
                            <i class="bi bi-person-gear fs-3 text-secondary"></i><br>
                            <strong>My Profile</strong>
                        </a>
                    </div>
                </div>
            </div>

            <div class="col-md-4">
                <h5 class="fw-bold mb-3">Performance</h5>
                <div class="card p-4 text-center border-0 shadow-sm rounded-4">
                    <h6 class="text-muted">Average Rating</h6>
                    <h1 class="text-warning fw-bold">4.9 <small class="fs-4">⭐</small></h1>
                    <p class="small text-muted">Based on your completed services</p>
                </div>
            </div>
        </div>
    </div>
</div>

</body>
</html>
""")