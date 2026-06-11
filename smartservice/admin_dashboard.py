#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, datetime
from datetime import date

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

# --- EXACT TIME CONFIGURATION ---
# Matches the rate switch time for financial consistency
CHANGE_TIMESTAMP = datetime.datetime(2026, 3, 17, 22, 59, 0)


def get_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


try:
    con = get_db()
    cur = con.cursor()

    # 1. Fetch User Counts
    cur.execute("SELECT COUNT(*) as c FROM customer_registration")
    cust_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM service_providers")
    prov_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM delivery_managers")
    del_count = cur.fetchone()['c']

    # 2. Fetch Booking Stats
    cur.execute("SELECT COUNT(*) as c FROM bookings")
    total_bookings = cur.fetchone()['c']
    today_str = date.today().strftime('%Y-%m-%d')
    # Updated to use DATE() to handle timestamp mismatches
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE DATE(booking_date)=%s", (today_str,))
    today_bookings = cur.fetchone()['c']

    # 3. Corrected Status Stats
    # Completed: Successfully finished services
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE status='Completed'")
    completed_services = cur.fetchone()['c']

    # Pending: Strictly orders in progress (excludes Completed and Cancelled)
    cur.execute("SELECT COUNT(*) as c FROM bookings WHERE status NOT IN ('Completed', 'Cancelled')")
    pending_services = cur.fetchone()['c']

    # 4. Calculate Platform Revenue (Admin Commission only)
    # Fetch current commission rate from settings
    cur.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'admin_commission'")
    sett_res = cur.fetchone()
    current_rate = float(sett_res['setting_value']) if sett_res else 10.0

    # Calculate earnings from Paid orders using historical vs current rates
    cur.execute("SELECT amount, created_at FROM bookings WHERE payment_status='Paid'")
    paid_bookings = cur.fetchall()

    platform_revenue = 0
    for b in paid_bookings:
        amt = float(b['amount'])
        # Apply 10% for old orders, Dynamic rate for new orders
        rate = 10.0 if b['created_at'] < CHANGE_TIMESTAMP else current_rate
        platform_revenue += (amt * (rate / 100))

    # 5. Count Unread Notifications for Sidebar
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0 AND user_type='Admin'")
    unread_count = cur.fetchone()['unread']

    # 6. Recent Activities
    cur.execute("""
        SELECT b.id, COALESCE(c.full_name, 'Guest') as display_name, b.status, b.amount 
        FROM bookings b 
        LEFT JOIN customer_registration c ON b.customer_id = c.id 
        ORDER BY b.id DESC LIMIT 5
    """)
    recent_activities = cur.fetchall()

    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Dashboard Error: {e}</div>")
    sys.exit()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin Dashboard | Smart Service</title>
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
        .main-content {{ margin-left: 16.66%; padding: 30px; }}
        .stat-card {{ border: none; border-radius: 12px; color: white; position: relative; }}
        .stat-card i {{ position: absolute; right: 15px; top: 15px; font-size: 2.5rem; opacity: 0.3; }}
        .activity-card {{
            background: white; border-radius: 12px; padding: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-4 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">Smart Admin</h4>
    </div>
    <nav class="mt-3">
        <a href="admin_dashboard.py" class="active"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="admin_customers.py"><i class="bi bi-people me-2"></i> Customers</a>
        <a href="admin_providers.py"><i class="bi bi-shop me-2"></i> Providers</a>
        <a href="admin_delivery.py"><i class="bi bi-truck me-2"></i> Delivery Team</a>
        <a href="admin_bookings.py"><i class="bi bi-calendar-check me-2"></i> All Bookings</a>
        <a href="admin_payments.py"><i class="bi bi-credit-card me-2"></i> Payments</a>
        <a href="admin_reviews.py"><i class="bi bi-star me-2"></i> Quality & Reviews</a>
        <a href="admin_reports.py"><i class="bi bi-graph-up-arrow me-2"></i> Reports</a>
        <a href="admin_settings.py"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="fw-bold">System Overview</h2>
        <span class="text-muted">{date.today().strftime('%A, %d %B %Y')}</span>
    </div>

    <div class="row g-4 mb-4">
        <div class="col-md-3">
            <div class="card stat-card bg-primary p-3 shadow-sm">
                <i class="bi bi-people"></i>
                <small>CUSTOMERS</small><h2 class="fw-bold">{cust_count}</h2>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card stat-card bg-success p-3 shadow-sm">
                <i class="bi bi-shop"></i>
                <small>PROVIDERS</small><h2 class="fw-bold">{prov_count}</h2>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card stat-card bg-warning text-dark p-3 shadow-sm">
                <i class="bi bi-truck"></i>
                <small>DELIVERY MGRS</small><h2 class="fw-bold">{del_count}</h2>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card stat-card bg-info text-dark p-3 shadow-sm">
                <i class="bi bi-journal-check"></i>
                <small>TOTAL BOOKINGS</small><h2 class="fw-bold">{total_bookings}</h2>
            </div>
        </div>
    </div>

    <div class="row g-4 mb-5">
        <div class="col-md-3">
            <div class="activity-card text-center border-bottom border-primary border-4">
                <div class="text-muted small fw-bold">TODAY'S ORDERS</div>
                <h3 class="fw-bold text-primary mt-1">{today_bookings}</h3>
            </div>
        </div>
        <div class="col-md-3">
            <div class="activity-card text-center border-bottom border-success border-4">
                <div class="text-muted small fw-bold">COMPLETED</div>
                <h3 class="fw-bold text-success mt-1">{completed_services}</h3>
            </div>
        </div>
        <div class="col-md-3">
            <div class="activity-card text-center border-bottom border-danger border-4">
                <div class="text-muted small fw-bold">PENDING</div>
                <h3 class="fw-bold text-danger mt-1">{pending_services}</h3>
            </div>
        </div>
        <div class="col-md-3">
            <div class="activity-card text-center bg-dark text-white shadow-sm">
                <div class="text-info small fw-bold">PLATFORM REVENUE</div>
                <h3 class="fw-bold mt-1 text-info">₹{platform_revenue:,.2f}</h3>
            </div>
        </div>
    </div>

    <div class="activity-card shadow-sm border-0">
        <h5 class="fw-bold mb-4"><i class="bi bi-clock-history me-2"></i>Recent Booking Activities</h5>
        <div class="table-responsive">
            <table class="table table-hover align-middle">
                <thead class="table-light">
                    <tr>
                        <th>Booking ID</th>
                        <th>Customer Name</th>
                        <th>Status</th>
                        <th>Amount</th>
                    </tr>
                </thead>
                <tbody>
""")

for row in recent_activities:
    status_class = "success" if row['status'] == 'Completed' else "primary"
    print(f"""
                    <tr>
                        <td class="fw-bold">#BK-{row['id']}</td>
                        <td>{row['display_name']}</td>
                        <td><span class="badge bg-{status_class}-subtle text-{status_class} px-3 py-2">{row['status']}</span></td>
                        <td class="fw-bold">₹{row['amount']:,.2f}</td>
                    </tr>
    """)

print("""
                </tbody>
            </table>
        </div>
    </div>
</div>

</body>
</html>
""")