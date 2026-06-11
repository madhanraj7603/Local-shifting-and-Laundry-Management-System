#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys
sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
# In a full-stack project, you'd get this from a session or login redirect
customer_id = form.getvalue("id") if form.getvalue("id") else 1

# --- DATABASE CONNECTION ---
try:
    con = pymysql.connect(host="localhost", user="root", password="", database="smartservice", cursorclass=pymysql.cursors.DictCursor)
    cur = con.cursor()

    # 1. Fetch Customer Name for Welcome Message
    cur.execute("SELECT full_name FROM customer_registration WHERE id=%s", (customer_id,))
    customer = cur.fetchone()
    cust_name = customer['full_name'] if customer else "Customer"

    # 2. Fetch Stats for the Dashboard Cards
    # Active Orders (New or Assigned)
    cur.execute("SELECT COUNT(*) as total FROM bookings WHERE customer_id=%s AND status IN ('New', 'Pickup Assigned')", (customer_id,))
    active_count = cur.fetchone()['total']

    # In Progress (Picked up or In Service)
    cur.execute("SELECT COUNT(*) as total FROM bookings WHERE customer_id=%s AND status IN ('Picked Up', 'In Service', 'Out For Delivery')", (customer_id,))
    progress_count = cur.fetchone()['total']

    # Completed
    cur.execute("SELECT COUNT(*) as total FROM bookings WHERE customer_id=%s AND status='Completed'", (customer_id,))
    completed_count = cur.fetchone()['total']

    # Total Spent
    cur.execute("SELECT SUM(amount) as total_spent FROM bookings WHERE customer_id=%s", (customer_id,))
    total_spent = cur.fetchone()['total_spent'] or 0

except Exception as e:
    cust_name = "Error"
    active_count = progress_count = completed_count = total_spent = 0

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Customer Dashboard | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; }}
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .stat-card {{ border: none; border-radius: 12px; transition: 0.3s; color: white; }}
        .stat-card:hover {{ transform: translateY(-5px); }}
        .quick-btn {{ border-radius: 12px; padding: 20px; text-align: center; background: white; border: 1px solid #eee; transition: 0.3s; cursor: pointer; text-decoration: none; display: block; color: #333; }}
        .quick-btn:hover {{ border-color: #3498db; box-shadow: 0 5px 15px rgba(0,0,0,0.05); }}
    </style>
</head>
<body>

<div class="container-fluid">
    <div class="row">
        <div class="col-md-2 p-0 sidebar shadow">
            <div class="p-3 text-center border-bottom border-secondary">
                <h4 class="fw-bold text-info">ServiceEase</h4>
                <p class="small text-muted mb-0">Customer Portal</p>
            </div>
            <nav class="mt-3">
                <a href="#" class="active"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
                <a href="book_service.py?id={customer_id}"><i class="bi bi-plus-circle me-2"></i> Book Service</a>
                <a href="track_order.py?id={customer_id}"><i class="bi bi-truck me-2"></i> Track Order</a>
                <a href="booking_history.py?id={customer_id}"><i class="bi bi-clock-history me-2"></i> History</a>
                <a href="profile.py?id={customer_id}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
                <hr class="mx-3 text-secondary">
                <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
            </nav>
        </div>

        <div class="col-md-10 p-4">
            <div class="mb-4">
                <h2 class="fw-bold">👋 Welcome, {cust_name}!</h2>
                <p class="text-muted">Manage your shifting and laundry services efficiently.</p>
            </div>

            <div class="row g-3 mb-4">
                <div class="col-md-3">
                    <div class="card stat-card bg-primary p-3 shadow-sm">
                        <h6>📦 Active Orders</h6>
                        <h2>{active_count}</h2>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card stat-card bg-warning text-dark p-3 shadow-sm">
                        <h6>🚚 In Progress</h6>
                        <h2>{progress_count}</h2>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card stat-card bg-success p-3 shadow-sm">
                        <h6>✅ Completed</h6>
                        <h2>{completed_count}</h2>
                    </div>
                </div>
                <div class="col-md-3">
                    <div class="card stat-card bg-info p-3 shadow-sm">
                        <h6>💰 Total Spent</h6>
                        <h2>₹{total_spent}</h2>
                    </div>
                </div>
            </div>

            <div class="row g-4 mb-4">
                <div class="col-md-8">
                    <h5 class="fw-bold mb-3">Quick Actions</h5>
                    <div class="row g-3">
                        <div class="col-md-4">
                            <a href="book_service.py?id={customer_id}" class="quick-btn">
                                <i class="bi bi-plus-lg fs-3 text-primary"></i><br>
                                <strong>Book New Service</strong>
                            </a>
                        </div>
                        <div class="col-md-4">
                            <a href="booking_history.py?id={customer_id}" class="quick-btn">
                                <i class="bi bi-card-list fs-3 text-success"></i><br>
                                <strong>View History</strong>
                            </a>
                        </div>
                        <div class="col-md-4">
                            <a href="profile.py?id={customer_id}" class="quick-btn">
                                <i class="bi bi-person-gear fs-3 text-secondary"></i><br>
                                <strong>My Profile</strong>
                            </a>
                        </div>
                    </div>
                </div>

                <div class="col-md-4">
                    <h5 class="fw-bold mb-3">Service Quality</h5>
                    <div class="card p-4 text-center border-0 shadow-sm rounded-4">
                        <h6 class="text-muted">Average Rating Given</h6>
                        <h1 class="text-warning fw-bold">4.8 <small class="fs-4">⭐</small></h1>
                        <p class="small text-muted">Based on your last 5 orders</p>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

</body>
</html>
""")