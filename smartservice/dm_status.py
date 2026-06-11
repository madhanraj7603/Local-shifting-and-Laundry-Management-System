#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys
from datetime import date

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
dm_id = form.getvalue("id") or 1


# --- DATABASE CONNECTION ---
def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""

# --- ACTION: UPDATE STATUS ---
if form.getvalue("action") == "update_status":
    bid = form.getvalue("bid")
    new_status = form.getvalue("new_status")
    try:
        con = get_db()
        cur = con.cursor()
        # Updates status so it's visible to Admin, Customer, and Provider modules
        cur.execute("UPDATE bookings SET status=%s WHERE id=%s AND delivery_manager_id=%s",
                    (new_status, bid, dm_id))
        con.commit()
        con.close()
        message = f"""
            <div class='alert alert-success border-0 shadow-sm'>
                <i class='bi bi-check-circle-fill me-2'></i> 
                Booking #BK-{bid} updated to <strong>{new_status}</strong>
            </div>"""
    except Exception as e:
        message = f"<div class='alert alert-danger'>Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Status Manager | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 250px; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .main-content {{ margin-left: 250px; padding: 30px; }}
        .current-status {{ font-size: 0.9rem; padding: 4px 12px; border-radius: 50px; }}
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
        <a href="dm_status.py?id={dm_id}" class="active"><i class="bi bi-arrow-repeat me-2"></i> Update Status</a>
        <a href="dm_history.py?id={dm_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="mb-4">
        <h2 class="fw-bold">Status Manager</h2>
        <p class="text-muted">Update order progress for Customers and Admins.</p>
    </div>

    {message}

    <div class="table-responsive bg-white p-3 rounded-4 shadow-sm">
        <table class="table align-middle">
            <thead class="table-light">
                <tr>
                    <th>Booking ID</th>
                    <th>Customer & Service</th>
                    <th>Current Status</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
""")

try:
    con = get_db()
    cur = con.cursor()
    # Fetch bookings that are NOT yet fully 'Completed'
    cur.execute("""
        SELECT b.id, b.status, b.service_type, c.full_name 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id
        WHERE b.delivery_manager_id = %s AND b.status != 'Completed'
        ORDER BY b.id DESC
    """, (dm_id,))

    rows = cur.fetchall()

    for row in rows:
        status = row['status']
        options = []

        # Logic to advance status through the lifecycle
        if status == 'Pickup Assigned':
            options = ['Picked Up']
        elif status == 'Picked Up':
            options = ['Out For Delivery']
        elif status == 'Out For Delivery':
            options = ['Delivered']
        elif status == 'Delivered':
            # Added 'Completed' to sync with Admin and Customer modules
            options = ['Completed']

        print(f"""
                <tr>
                    <td><span class="fw-bold">#BK-{row['id']}</span></td>
                    <td>
                        <div class="fw-bold">{row['full_name']}</div>
                        <small class="text-muted">{row['service_type']}</small>
                    </td>
                    <td>
                        <span class="current-status bg-light border text-dark fw-bold">{status}</span>
                    </td>
                    <td>
                        <div class="btn-group">
        """)

        for opt in options:
            print(f"""
                <a href="dm_status.py?id={dm_id}&action=update_status&bid={row['id']}&new_status={opt}" 
                   class="btn btn-sm btn-primary px-3">
                   Mark as {opt}
                </a>
            """)

        if not options:
            print("<span class='text-muted small'>Processing...</span>")

        print("</div></td></tr>")
    con.close()
except Exception as e:
    print(f"<tr><td colspan='4'>Error: {e}</td></tr>")

print("""
            </tbody>
        </table>
    </div>
</div>
</body>
</html>
""")