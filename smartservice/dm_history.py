#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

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
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Delivery History | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}

        .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 16.66%; z-index: 1000;
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .nav-link {{ color: #bdc3c7; padding: 12px 25px; display: flex; align-items: center; text-decoration: none; border-left: 4px solid transparent; transition: 0.3s; }}
        .nav-link:hover {{ background: #34495e; color: #fff; }}
        .nav-link.active {{ background: #34495e; color: #fff; border-left-color: var(--accent-blue); }}
        .nav-link i {{ margin-right: 15px; font-size: 1.2rem; }}

        .main-content {{ margin-left: 250px; padding: 30px; }}
        .history-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }}
        .table thead {{ background-color: #f1f3f5; }}
        .status-pill {{ font-size: 0.75rem; padding: 5px 12px; border-radius: 50px; font-weight: bold; }}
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
        <a href="dm_earnings.py?id={dm_id}"><i class="bi bi-wallet2 me-2"></i> Earnings</a>
        <a href="dm_history.py?id={dm_id}" class="active"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="dm_profile.py?id={dm_id}"><i class="bi bi-person-gear me-2"></i> Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>
<div class="main-content">
    <div class="mb-4">
        <h2 class="fw-bold">Delivery History</h2>
        <p class="text-muted">A record of all your completed drop-offs.</p>
    </div>

    <div class="card history-card overflow-hidden">
        <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
                <thead>
                    <tr class="text-muted small">
                        <th class="ps-4">BOOKING ID</th>
                        <th>CUSTOMER NAME</th>
                        <th>SERVICE TYPE</th>
                        <th>PICKUP LOCATION</th>
                        <th>DELIVERY LOCATION</th>
                        <th>DELIVERY DATE</th>
                        <th class="pe-4">STATUS</th>
                    </tr>
                </thead>
                <tbody>
""")

try:
    con = get_db()
    cur = con.cursor()
    # Fetch orders that are Delivered or Completed
    cur.execute("""
        SELECT b.*, c.full_name as cust_name 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id
        WHERE b.delivery_manager_id = %s AND b.status IN ('Delivered', 'Completed')
        ORDER BY b.id DESC
    """, (dm_id,))

    rows = cur.fetchall()

    for row in rows:
        # Style status pill
        status_color = "bg-success-subtle text-success" if row[
                                                               'status'] == 'Completed' else "bg-primary-subtle text-primary"

        print(f"""
                <tr>
                    <td class="ps-4 fw-bold">#BK-{row['id']}</td>
                    <td>{row['cust_name']}</td>
                    <td>{row['service_type']}</td>
                    <td class="small text-muted">{row['pickup_address']}</td>
                    <td class="small text-muted">{row['delivery_address'] or row['pickup_address']}</td>
                    <td>{row['delivery_date'] or 'N/A'}</td>
                    <td class="pe-4">
                        <span class="status-pill {status_color}">{row['status']}</span>
                    </td>
                </tr>
        """)

    if not rows:
        print("<tr><td colspan='7' class='text-center py-5 text-muted'>No completed deliveries found.</td></tr>")

    con.close()
except Exception as e:
    print(f"<tr><td colspan='7' class='text-center text-danger'>Error: {e}</td></tr>")

print("""
                </tbody>
            </table>
        </div>
    </div>
</div>

</body>
</html>
""")