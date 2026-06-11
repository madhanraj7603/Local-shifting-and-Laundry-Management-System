#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""

try:
    con = get_db()
    cur = con.cursor()

    # --- FEATURE: UPDATE ASSIGNMENTS OR STATUS ---
    if form.getvalue("update_booking"):
        bid = form.getvalue("booking_id")
        new_status = form.getvalue("status")
        prov_id = form.getvalue("prov_id")
        del_id = form.getvalue("del_id")

        cur.execute("""
            UPDATE bookings SET 
            status=%s, provider_id=%s, delivery_manager_id=%s 
            WHERE id=%s
        """, (new_status, prov_id if prov_id != "" else None, del_id if del_id != "" else None, bid))
        con.commit()
        message = f'<div class="alert alert-success">Booking #{bid} updated successfully!</div>'

    # --- FETCH DATA FOR DROPDOWNS ---
    cur.execute("SELECT id, business_name FROM service_providers WHERE status='Approved'")
    all_providers = cur.fetchall()

    cur.execute("SELECT id, full_name FROM delivery_managers WHERE status='Approved'")
    all_delivery = cur.fetchall()

    # Count unread
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0")
    unread_count = cur.fetchone()['unread']

    # --- FETCH ALL BOOKINGS ---
    cur.execute("""
        SELECT b.*, c.full_name as cust_name, 
        p.business_name as prov_name, d.full_name as del_name
        FROM bookings b
        LEFT JOIN customer_registration c ON b.customer_id = c.id
        LEFT JOIN service_providers p ON b.provider_id = p.id
        LEFT JOIN delivery_managers d ON b.delivery_manager_id = d.id
        ORDER BY b.id DESC
    """)
    bookings = cur.fetchall()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'>Error: {e}</div>"
    bookings = []

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Booking Management</title>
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
        .status-badge {{ font-size: 0.8rem; padding: 5px 10px; border-radius: 20px; }}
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
        <a href="admin_bookings.py" class="active"><i class="bi bi-calendar-check me-2"></i> All Bookings</a>
        <a href="admin_payments.py"><i class="bi bi-credit-card me-2"></i> Payments</a>
        <a href="admin_reviews.py"><i class="bi bi-star me-2"></i> Quality & Reviews</a>
        <a href="admin_reports.py"><i class="bi bi-graph-up-arrow me-2"></i> Reports</a>
        <a href="admin_settings.py"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h3 class="fw-bold mb-4">Manage Service Bookings</h3>
    {message}

    <div class="card shadow-sm border-0 p-4">
        <div class="table-responsive">
            <table class="table table-hover align-middle">
                <thead class="table-light">
                    <tr class="small text-uppercase">
                        <th>Booking ID</th>
                        <th>Customer & Service</th>
                        <th>Staff Assignment</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
""")

status_flow = ['New', 'Pickup Assigned', 'Picked Up', 'In Service', 'Out For Delivery', 'Delivered', 'Completed',
               'Cancelled']

for row in bookings:
    status_color = "bg-primary" if row['status'] == 'New' else "bg-success" if row[
                                                                                   'status'] == 'Completed' else "bg-warning text-dark"

    print(f"""
                    <tr>
                        <td><span class="fw-bold">#BK-{row['id']}</span></td>
                        <td>
                            <div class="fw-bold">{row['cust_name']}</div>
                            <div class="small badge bg-info-subtle text-info">{row['service_type']}</div>
                        </td>
                        <td>
                            <form method="POST" id="form_{row['id']}" class="row g-1">
                                <input type="hidden" name="booking_id" value="{row['id']}">
                                <div class="col-12">
                                    <select name="prov_id" class="form-select form-select-sm">
                                        <option value="">-- Assign Provider --</option>
""")
    for p in all_providers:
        selected = "selected" if p['id'] == row['provider_id'] else ""
        print(f'<option value="{p["id"]}" {selected}>{p["business_name"]}</option>')

    print(f"""
                                    </select>
                                </div>
                                <div class="col-12">
                                    <select name="del_id" class="form-select form-select-sm">
                                        <option value="">-- Assign Delivery --</option>
""")
    for d in all_delivery:
        selected = "selected" if d['id'] == row['delivery_manager_id'] else ""
        print(f'<option value="{d["id"]}" {selected}>{d["full_name"]}</option>')

    print(f"""
                                    </select>
                                </div>
                        </td>
                        <td>
                            <select name="status" class="form-select form-select-sm">
""")
    for s in status_flow:
        selected = "selected" if s == row['status'] else ""
        print(f'<option value="{s}" {selected}>{s}</option>')

    print(f"""
                            </select>
                        </td>
                        <td>
                            <button type="submit" name="update_booking" value="1" class="btn btn-sm btn-primary">
                                <i class="bi bi-save"></i>
                            </button>
                            </form>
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