#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, datetime

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
pid = form.getvalue("id") or 1

# --- EXACT TIME CONFIGURATION ---
# This timestamp acts as the "Switch"
# Bookings created BEFORE this exact second stay at 10%
CHANGE_TIMESTAMP = datetime.datetime(2026, 3, 17, 22, 59, 0)


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


earnings_data = []
stats = {'total': 0, 'completed': 0, 'pending': 0, 'commission': 0}
new_system_rate = 10.0

try:
    con = get_db()
    cur = con.cursor()

    # 1. Fetch current Admin commission from settings
    cur.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'admin_commission'")
    res = cur.fetchone()
    if res:
        new_system_rate = float(res['setting_value'])

    # 2. Fetch bookings with full timestamp
    cur.execute("SELECT id, amount, status, created_at FROM bookings WHERE provider_id = %s ORDER BY created_at DESC",
                (pid,))
    bookings = cur.fetchall()

    for row in bookings:
        amt = float(row['amount'])
        booking_time = row['created_at']

        # --- TIME-BASED RATE LOGIC ---
        # Lock rate based on the exact second of booking
        if booking_time < CHANGE_TIMESTAMP:
            applied_rate = 10.0
        else:
            applied_percent = new_system_rate
            applied_rate = new_system_rate

        comm = amt * (applied_rate / 100)
        final = amt - comm

        earnings_data.append({
            'id': row['id'],
            'amount': amt,
            'rate': applied_rate,
            'commission': comm,
            'final': final,
            'status': row['status'],
            'time': booking_time
        })

        # --- STATS CALCULATION ---
        stats['commission'] += comm
        stats['total'] += amt  # Gross total

        if row['status'] == 'Completed':
            stats['completed'] += final  # Net settled
        else:
            stats['pending'] += final  # Net pending

    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Error: {e}</div>")

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Earnings | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; }}
       
        /* Sidebar Styling - Matching Dashboard */
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .main-content {{ margin-left: 16.66%; padding: 40px; }}
        .stat-card {{ background: white; border-radius: 15px; padding: 25px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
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
        <a href="provider_coordination.py?id={pid}" class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="active"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" ><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h2 class="fw-bold mb-1">Financial Overview</h2>
    <p class="text-muted mb-4">Track your earnings and payment settlements based on locked rates.</p>

    <div class="row g-4 mb-5">
        <div class="col-md-3">
            <div class="stat-card">
                <small class="text-muted fw-bold">TOTAL EARNINGS (GROSS)</small>
                <h3 class="fw-bold text-success">₹{stats['total']:,.2f}</h3>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card">
                <small class="text-muted fw-bold">PENDING PAYMENTS</small>
                <h3 class="fw-bold text-warning">₹{stats['pending']:,.2f}</h3>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card">
                <small class="text-muted fw-bold">COMMISSION PAID</small>
                <h3 class="fw-bold text-danger">₹{stats['commission']:,.2f}</h3>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stat-card">
                <small class="text-muted fw-bold">NET SETTLED</small>
                <h3 class="fw-bold text-primary">₹{stats['completed']:,.2f}</h3>
            </div>
        </div>
    </div>

    <div class="card border-0 shadow-sm rounded-4 overflow-hidden">
        <table class="table table-hover align-middle mb-0">
            <thead class="table-light text-uppercase small">
                <tr>
                    <th class="ps-4">Booking ID</th>
                    <th>Time of Booking</th>
                    <th>Rate Applied</th>
                    <th>Commission</th>
                    <th>Net Profit</th>
                    <th class="pe-4 text-end">Status</th>
                </tr>
            </thead>
            <tbody>
""")

for row in earnings_data:
    badge_class = "bg-secondary-subtle text-secondary" if row['rate'] == 10.0 else "bg-primary-subtle text-primary"
    print(f"""
                <tr>
                    <td class="ps-4 fw-bold">#BK-{row['id']}</td>
                    <td>
                        <div class="fw-bold small">{row['time'].strftime('%d %b %Y')}</div>
                        <div class="text-muted small">{row['time'].strftime('%H:%M:%S')}</div>
                    </td>
                    <td><span class="badge {badge_class}">{row['rate']}%</span></td>
                    <td class="text-danger">-₹{row['commission']:,.2f}</td>
                    <td class="fw-bold">₹{row['final']:,.2f}</td>
                    <td class="pe-4 text-end">
                        <span class="badge bg-light text-dark border">{row['status']}</span>
                    </td>
                </tr>
    """)

print("""
            </tbody>
        </table>
    </div>
</div>
</body>
</html>
""")