#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, datetime

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()

# --- EXACT TIME CONFIGURATION ---
# Matches the rate switch time for historical accuracy
CHANGE_TIMESTAMP = datetime.datetime(2026, 3, 17, 22, 59, 0)


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""
payments = []
stats = {'total': 0, 'online': 0, 'cod': 0, 'pending': 0, 'admin_commission': 0}
unread_count = 0

try:
    con = get_db()
    cur = con.cursor()

    # --- ACTION: MARK AS PAID ---
    # Manually clear COD payments
    mark_paid_id = form.getvalue("mark_paid")
    if mark_paid_id:
        cur.execute("UPDATE bookings SET payment_status='Paid' WHERE id=%s", (mark_paid_id,))
        con.commit()
        message = f"""<div class='alert alert-success shadow-sm border-0 mb-4'>
                        <i class='bi bi-check-circle-fill me-2'></i>
                        Payment for Booking #BK-{mark_paid_id} marked as Paid successfully!
                      </div>"""

    # 1. Fetch current dynamic commission rate
    cur.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'admin_commission'")
    res = cur.fetchone()
    current_system_rate = float(res['setting_value']) if res else 10.0

    # 2. Fetch Live Unread Notification Count
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0 AND user_type='Admin'")
    notif_res = cur.fetchone()
    unread_count = notif_res['unread'] if notif_res else 0

    # 3. Fetch all payment records
    cur.execute("""
        SELECT b.id as booking_id, b.amount, b.payment_method, b.payment_status, b.created_at,
               c.full_name as customer_name
        FROM bookings b
        JOIN customer_registration c ON b.customer_id = c.id
        ORDER BY b.created_at DESC
    """)
    payments = cur.fetchall()

    # 4. Calculate Revenue and Commission
    for p in payments:
        amt = float(p['amount'])
        booking_time = p['created_at']
        stats['total'] += amt
        applied_rate = 10.0 if booking_time < CHANGE_TIMESTAMP else current_system_rate

        if p['payment_status'] == 'Paid':
            stats['admin_commission'] += (amt * (applied_rate / 100))
            if p['payment_method'] == 'Online':
                stats['online'] += amt
            else:
                stats['cod'] += amt
        else:
            stats['pending'] += amt

    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'>Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Payments</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; }}
        /* EXACT SIDEBAR STYLE */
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
        .table-card {{ background: white; border-radius: 12px; padding: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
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
        <a href="admin_payments.py" class="active"><i class="bi bi-credit-card me-2"></i> Payments</a>
        <a href="admin_reviews.py"><i class="bi bi-star me-2"></i> Quality & Reviews</a>
        <a href="admin_reports.py"><i class="bi bi-graph-up-arrow me-2"></i> Reports</a>
        <a href="admin_settings.py"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h3 class="fw-bold mb-4">Financial Dashboard</h3>

    <div class="row g-3 mb-4 text-center">
        <div class="col-md-4">
            <div class="card stat-card bg-dark p-4 shadow-sm">
                <small class="text-uppercase fw-bold opacity-75">Platform Commission</small>
                <h2 class="fw-bold mt-1 text-info">₹{stats['admin_commission']:,.2f}</h2>
            </div>
        </div>
        <div class="col-md-4">
            <div class="card stat-card bg-success p-4 shadow-sm">
                <small class="text-uppercase fw-bold opacity-75">Gross Revenue (Paid)</small>
                <h2 class="fw-bold mt-1">₹{(stats['online'] + stats['cod']):,.2f}</h2>
            </div>
        </div>
        <div class="col-md-4">
            <div class="card stat-card bg-warning text-dark p-4 shadow-sm">
                <small class="text-uppercase fw-bold opacity-75">Pending Settlements</small>
                <h2 class="fw-bold mt-1">₹{stats['pending']:,.2f}</h2>
            </div>
        </div>
    </div>

    {message}

    <div class="table-card border-0 shadow-sm">
        <h5 class="fw-bold mb-4">Transaction Records</h5>
        <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
                <thead class="table-light small text-uppercase">
                    <tr>
                        <th>Booking ID</th>
                        <th>Customer</th>
                        <th>Amount</th>
                        <th>Commission</th>
                        <th>Method</th>
                        <th>Status</th>
                        <th class="text-end">Action</th>
                    </tr>
                </thead>
                <tbody>
""")

for row in payments:
    amt = float(row['amount'])
    booking_time = row['created_at']
    applied_rate = 10.0 if booking_time < CHANGE_TIMESTAMP else current_system_rate
    fee = amt * (applied_rate / 100) if row['payment_status'] == 'Paid' else 0.0

    s_badge = "bg-success" if row['payment_status'] == 'Paid' else "bg-warning text-dark"

    action_btn = ""
    if row['payment_status'] != 'Paid':
        action_btn = f"""
            <a href="admin_payments.py?mark_paid={row['booking_id']}" 
               class="btn btn-sm btn-outline-success" 
               onclick="return confirm('Confirm payment received for #BK-{row['booking_id']}?')">
               <i class="bi bi-check2-circle me-1"></i> Mark Paid
            </a>"""

    print(f"""
                    <tr>
                        <td class="fw-bold">#BK-{row['booking_id']}</td>
                        <td>{row['customer_name']}</td>
                        <td>₹{amt:,.2f}</td>
                        <td class="text-primary fw-bold">₹{fee:,.2f}</td>
                        <td>{row['payment_method']}</td>
                        <td><span class="badge {s_badge}">{row['payment_status']}</span></td>
                        <td class="text-end">{action_btn}</td>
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