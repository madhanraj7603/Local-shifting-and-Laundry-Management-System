#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )

data = {}

try:
    con = get_db()
    cur = con.cursor()

    # 1. DAILY BOOKING REPORT (Last 24 Hours)
    cur.execute("""
        SELECT COUNT(*) as count, SUM(amount) as revenue 
        FROM bookings 
        WHERE DATE(created_at) = CURDATE()
    """)
    data['daily'] = cur.fetchone()

    # 2. MONTHLY REVENUE REPORT
    cur.execute("""
        SELECT DATE_FORMAT(created_at, '%M %Y') as month, 
               COUNT(*) as total_orders, 
               SUM(amount) as total_revenue
        FROM bookings 
        GROUP BY month 
        ORDER BY created_at DESC LIMIT 6
    """)
    data['monthly_revenue'] = cur.fetchall()

    # 3. SERVICE PROVIDER PERFORMANCE
    cur.execute("""
        SELECT p.business_name, 
               COUNT(b.id) as total_jobs, 
               AVG(r.rating) as avg_rating
        FROM service_providers p
        LEFT JOIN bookings b ON p.id = b.provider_id
        LEFT JOIN reviews r ON b.id = r.booking_id
        GROUP BY p.id
        ORDER BY avg_rating DESC
    """)
    data['provider_perf'] = cur.fetchall()

    # Count unread
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0")
    unread_count = cur.fetchone()['unread']

    # 4. DELIVERY MANAGER PERFORMANCE
    cur.execute("""
        SELECT dm.full_name, 
               COUNT(b.id) as completed_deliveries
        FROM delivery_managers dm
        LEFT JOIN bookings b ON dm.id = b.delivery_manager_id AND b.status = 'Delivered'
        GROUP BY dm.id
    """)
    data['delivery_perf'] = cur.fetchall()

    # 5. CUSTOMER ACTIVITY REPORT
    cur.execute("""
        SELECT c.full_name, c.email, 
               COUNT(b.id) as total_bookings, 
               SUM(b.amount) as total_spent
        FROM customer_registration c
        JOIN bookings b ON c.id = b.customer_id
        GROUP BY c.id
        ORDER BY total_spent DESC LIMIT 10
    """)
    data['customer_activity'] = cur.fetchall()

    con.close()
except Exception as e:
    print(f"<h3>Analytics Error: {e}</h3>")

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Reports & Analytics</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; }}
        .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 16.66%; z-index: 1000;
        }}
        .sidebar a {{
            color: #bdc3c7; text-decoration: none; padding: 15px 25px;
            display: block; transition: 0.3s;
        }}
        .sidebar a:hover, .sidebar a.active {{
            background: #34495e; color: white; border-left: 5px solid #0d6efd;
        }}
        .main-content {{ margin-left: 250px; padding: 40px; }}
        .report-card {{ background: white; border-radius: 12px; border: none; margin-bottom: 20px; }}
        .stat-box {{ border-radius: 10px; padding: 20px; color: white; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-4 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">Smart Admin</h4>
    </div>
    <nav class="mt-3">
        <a href="admin_dashboard.py"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="admin_customers.py"><i class="bi bi-people me-2"></i> Customers</a>
        <a href="admin_providers.py"><i class="bi bi-shop me-2"></i> Providers</a>
        <a href="admin_delivery.py"><i class="bi bi-truck me-2"></i> Delivery Team</a>
        <a href="admin_bookings.py"><i class="bi bi-calendar-check me-2"></i> All Bookings</a>
        <a href="admin_payments.py"><i class="bi bi-credit-card me-2"></i> Payments</a>
        <a href="admin_reviews.py"><i class="bi bi-star me-2"></i> Quality & Reviews</a>
        <a href="admin_reports.py" class="active"><i class="bi bi-graph-up-arrow me-2"></i> Reports</a>
        <a href="admin_settings.py"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h3 class="fw-bold">Business Analytics</h3>
        <button class="btn btn-outline-dark" onclick="window.print()"><i class="bi bi-download me-2"></i>Export PDF</button>
    </div>

    <div class="row g-3 mb-4">
        <div class="col-md-6">
            <div class="stat-box bg-primary shadow-sm">
                <h5>Today's Bookings</h5>
                <h2>{data['daily']['count'] or 0}</h2>
            </div>
        </div>
        <div class="col-md-6">
            <div class="stat-box bg-success shadow-sm">
                <h5>Today's Revenue</h5>
                <h2>₹{data['daily']['revenue'] or 0.00}</h2>
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-6">
            <div class="card report-card shadow-sm p-4">
                <h5 class="fw-bold mb-3"><i class="bi bi-currency-dollar me-2 text-success"></i>Monthly Revenue</h5>
                <table class="table table-sm">
                    <thead><tr><th>Month</th><th>Orders</th><th>Revenue</th></tr></thead>
                    <tbody>
                        {''.join([f"<tr><td>{m['month']}</td><td>{m['total_orders']}</td><td>₹{m['total_revenue']}</td></tr>" for m in data['monthly_revenue']])}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="col-md-6">
            <div class="card report-card shadow-sm p-4">
                <h5 class="fw-bold mb-3"><i class="bi bi-star-fill me-2 text-warning"></i>Provider Rankings</h5>
                <table class="table table-sm">
                    <thead><tr><th>Provider</th><th>Jobs</th><th>Rating</th></tr></thead>
                    <tbody>
                        {''.join([f"<tr><td>{p['business_name']}</td><td>{p['total_jobs']}</td><td>{round(float(p['avg_rating']),1) if p['avg_rating'] else 'N/A'} ⭐</td></tr>" for p in data['provider_perf']])}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="col-md-6">
            <div class="card report-card shadow-sm p-4">
                <h5 class="fw-bold mb-3"><i class="bi bi-truck me-2 text-info"></i>Delivery Efficiency</h5>
                <table class="table table-sm">
                    <thead><tr><th>Manager</th><th>Completed Deliveries</th></tr></thead>
                    <tbody>
                        {''.join([f"<tr><td>{d['full_name']}</td><td>{d['completed_deliveries']}</td></tr>" for d in data['delivery_perf']])}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="col-md-6">
            <div class="card report-card shadow-sm p-4">
                <h5 class="fw-bold mb-3"><i class="bi bi-people-fill me-2 text-primary"></i>Top Customers (by Spend)</h5>
                <table class="table table-sm">
                    <thead><tr><th>Customer</th><th>Bookings</th><th>Total Spent</th></tr></thead>
                    <tbody>
                        {''.join([f"<tr><td>{c['full_name']}</td><td>{c['total_bookings']}</td><td>₹{c['total_spent']}</td></tr>" for c in data['customer_activity']])}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")