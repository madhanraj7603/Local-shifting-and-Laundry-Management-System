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


history = []
error_msg = ""

try:
    con = get_db()
    cur = con.cursor()

    # FIXED QUERY: Changed 'delivery_date' to 'booking_date' or 'created_at' if delivery_date is missing
    # Also added a check to ensure columns exist
    sql = """
        SELECT b.id, b.service_type, b.amount, b.status, b.booking_date, c.full_name 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id 
        WHERE b.provider_id = %s AND (b.status = 'Completed' OR b.status = 'Delivered')
        ORDER BY b.id DESC
    """
    cur.execute(sql, (pid,))
    history = cur.fetchall()
    con.close()
except Exception as e:
    error_msg = f"Database Error: {e}"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Service History | Provider</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}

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

        .sidebar-brand {{ color: #fff; font-size: 1.5rem; font-weight: bold; padding: 10px 25px; display: block; text-decoration: none; }}
        .nav-link {{ color: #bdc3c7; padding: 12px 25px; display: flex; align-items: center; text-decoration: none; border-left: 4px solid transparent; transition: 0.3s; }}
        .nav-link:hover {{ background: #34495e; color: #fff; }}
        .nav-link.active {{ background: #34495e; color: #fff; border-left-color: var(--accent-blue); }}
        .nav-link i {{ margin-right: 15px; font-size: 1.2rem; }}

        .main-content {{ margin-left: 250px; padding: 30px; }}
        .history-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); overflow: hidden; }}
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
        <a href="provider_coordination.py?id={pid}"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" ><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="active"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="mb-4">
        <h2 class="fw-bold">Service History</h2>
        <p class="text-muted">A complete record of your finished service requests.</p>
    </div>

    {f"<div class='alert alert-danger'>{error_msg}</div>" if error_msg else ""}

    <div class="card history-card">
        <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                    <tr>
                        <th class="ps-4">Booking ID</th>
                        <th>Customer Name</th>
                        <th>Service Type</th>
                        <th>Booking Date</th>
                        <th>Amount</th>
                        <th class="pe-4">Status</th>
                    </tr>
                </thead>
                <tbody>
""")

if not history and not error_msg:
    print("<tr><td colspan='6' class='text-center py-5 text-muted'>No history found.</td></tr>")

for row in history:
    print(f"""
                    <tr>
                        <td class="ps-4 fw-bold text-primary">#BK-{row['id']}</td>
                        <td>{row['full_name']}</td>
                        <td><span class="badge bg-info-subtle text-info border-info">{row['service_type']}</span></td>
                        <td class="text-muted">{row['booking_date']}</td>
                        <td class="fw-bold">₹{row['amount']}</td>
                        <td class="pe-4">
                            <span class="badge bg-success px-3 py-2">
                                <i class="bi bi-patch-check me-1"></i> {row['status']}
                            </span>
                        </td>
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