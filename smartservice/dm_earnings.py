#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, datetime

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
dm_id = form.getvalue("id") or 1

# --- EXACT TIME CONFIGURATION ---
# Bookings created BEFORE this exact second stay at ₹50 (Old Rate)
CHANGE_TIMESTAMP = datetime.datetime(2026, 3, 17, 22, 59, 0)

def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )

stats = {'total_completed': 0, 'total_amt': 0, 'pending_amt': 0}
history_data = []
new_system_rate = 50.0

try:
    con = get_db()
    cur = con.cursor()

    # 1. Fetch the NEW delivery charge from settings
    cur.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'delivery_charge'")
    setting_res = cur.fetchone()
    if setting_res:
        new_system_rate = float(setting_res['setting_value'])

    # 2. Fetch all bookings with full timestamp for this Delivery Manager
    cur.execute("""
        SELECT id, status, created_at 
        FROM bookings 
        WHERE delivery_manager_id=%s AND status IN ('Delivered', 'Completed')
        ORDER BY created_at DESC
    """, (dm_id,))
    rows = cur.fetchall()

    for row in rows:
        booking_time = row['created_at']

        # --- EXACT TIME RATE LOCK ---
        # Compare booking time to the switch timestamp
        applied_rate = 50.0 if booking_time < CHANGE_TIMESTAMP else new_system_rate

        history_data.append({
            'id': row['id'],
            'status': row['status'],
            'time': booking_time,
            'earning': applied_rate
        })

        # Calculate Statistics based on status
        if row['status'] == 'Completed':
            stats['total_completed'] += 1
            stats['total_amt'] += applied_rate
        elif row['status'] == 'Delivered':
            stats['pending_amt'] += applied_rate

    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Error: {e}</div>")

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>My Earnings | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f8f9fa; font-family: 'Segoe UI', sans-serif; }}
       .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 250px; z-index: 1000;
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .main-content {{ margin-left: 16.66%; padding: 40px; }}
        .earning-card {{ background: white; border-radius: 15px; padding: 25px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }}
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
        <a href="dm_deliveries.py?id={dm_id}"><i class="bi bi-truck me-2"></i> Delivery Orders</a>
        <a href="dm_earnings.py?id={dm_id}" class="active"><i class="bi bi-wallet2 me-2"></i> Earnings</a>
        <a href="dm_history.py?id={dm_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="dm_profile.py?id={dm_id}"><i class="bi bi-person-gear me-2"></i> Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>
<div class="main-content">
    <h2 class="fw-bold mb-1 text-center">Financial Overview</h2>
    <p class="text-muted text-center mb-5 small">Payouts are locked at the time of booking for historical accuracy.</p>

    <div class="row g-4 mb-5 text-center">
        <div class="col-md-4">
            <div class="earning-card border-bottom border-primary border-4">
                <small class="text-muted fw-bold d-block mb-1">TOTAL DELIVERIES</small>
                <h2 class="fw-bold m-0">{stats['total_completed']}</h2>
            </div>
        </div>
        <div class="col-md-4">
            <div class="earning-card border-bottom border-success border-4">
                <small class="text-muted fw-bold d-block mb-1">TOTAL EARNED</small>
                <h2 class="fw-bold m-0 text-success">₹{stats['total_amt']:,.2f}</h2>
            </div>
        </div>
        <div class="col-md-4">
            <div class="earning-card border-bottom border-warning border-4">
                <small class="text-muted fw-bold d-block mb-1">PENDING PAYMENTS</small>
                <h2 class="fw-bold m-0 text-warning">₹{stats['pending_amt']:,.2f}</h2>
            </div>
        </div>
    </div>

    <div class="card border-0 shadow-sm rounded-4 overflow-hidden">
        <table class="table table-hover align-middle mb-0">
            <thead class="table-light small text-uppercase">
                <tr>
                    <th class="ps-4">Order ID</th>
                    <th>Booking Time</th>
                    <th>Rate Applied</th>
                    <th>My Earning</th>
                    <th class="pe-4 text-end">Status</th>
                </tr>
            </thead>
            <tbody>
""")

for row in history_data:
    badge_style = "bg-secondary-subtle text-secondary" if row['earning'] == 50.0 else "bg-info-subtle text-info"
    status_badge = "bg-success" if row['status'] == 'Completed' else "bg-warning text-dark"

    print(f"""
                <tr>
                    <td class="ps-4 fw-bold">#BK-{row['id']}</td>
                    <td>
                        <div class="small fw-bold">{row['time'].strftime('%d %b %Y')}</div>
                        <div class="text-muted small">{row['time'].strftime('%H:%M:%S')}</div>
                    </td>
                    <td><span class="badge {badge_style}">₹{row['earning']:,.2f} Per Order</span></td>
                    <td class="fw-bold text-dark">₹{row['earning']:,.2f}</td>
                    <td class="pe-4 text-end">
                        <span class="badge {status_badge}">{row['status']}</span>
                    </td>
                </tr>
    """)

if not history_data:
    print("<tr><td colspan='5' class='text-center py-4 text-muted'>No earnings history found.</td></tr>")

print("""
            </tbody>
        </table>
    </div>
</div>
</body>
</html>
""")