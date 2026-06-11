#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, os

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()

def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )

message = ""
customers = []

try:
    con = get_db()
    cur = con.cursor()

    # --- ACTION: TOGGLE STATUS (Active/Blocked) ---
    if form.getvalue("toggle_status"):
        cid = form.getvalue("customer_id")
        new_status = form.getvalue("new_status")
        cur.execute("UPDATE customer_registration SET status=%s WHERE id=%s", (new_status, cid))
        con.commit()
        message = f'<div class="alert alert-success shadow-sm"><strong>Success!</strong> Customer #{cid} is now {new_status}</div>'

    # --- ACTION: DELETE CUSTOMER ---
    if form.getvalue("delete_customer"):
        cid = form.getvalue("customer_id")
        cur.execute("DELETE FROM customer_registration WHERE id=%s", (cid,))
        con.commit()
        message = f'<div class="alert alert-danger shadow-sm"><strong>Deleted!</strong> Customer profile removed from system.</div>'

    # --- FETCH ALL CUSTOMER DATA ---
    cur.execute("SELECT * FROM customer_registration ORDER BY id DESC")
    customers = cur.fetchall()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'><b>Error:</b> {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Customer Management</title>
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
        .main-content {{ margin-left: 16.66%; padding: 40px; }}
        .card-custom {{ background: white; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); border: none; }}
        .address-box {{ font-size: 0.8rem; color: #6c757d; background: #f8f9fa; padding: 8px; border-radius: 8px; line-height: 1.2; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-4 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">Smart Admin</h4>
    </div>
    <nav class="mt-3">
        <a href="admin_dashboard.py"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="admin_customers.py" class="active"><i class="bi bi-people me-2"></i> Customers</a>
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
        <h3 class="fw-bold m-0">Customer Directory</h3>
        <span class="badge bg-primary px-3 py-2">{len(customers)} Total Users</span>
    </div>

    {message}

    <div class="card card-custom p-4">
        <div class="table-responsive">
            <table class="table table-hover align-middle">
                <thead class="table-light text-uppercase small">
                    <tr>
                        <th>ID & Name</th>
                        <th>Contact Info</th>
                        <th>Primary Address</th>
                        <th>Status</th>
                        <th class="text-center">Action</th>
                    </tr>
                </thead>
                <tbody>
""")

for row in customers:
    status = row.get('status') or 'Active'
    is_active = status == 'Active'
    status_class = 'bg-success' if is_active else 'bg-danger'

    print(f"""
                    <tr>
                        <td>
                            <div class="fw-bold text-primary">#CUS-{row['id']}</div>
                            <div class="fw-bold">{row['full_name']}</div>
                        </td>
                        <td>
                            <div class="small"><i class="bi bi-envelope me-1"></i>{row['email']}</div>
                            <div class="small"><i class="bi bi-phone me-1"></i>{row['mobile_number']}</div>
                        </td>
                        <td>
                            <div class="address-box">
                                {row['house_flat']}, {row['street_area']}<br>
                                <strong>{row['city']}, {row['pincode']}</strong>
                            </div>
                        </td>
                        <td><span class="badge {status_class}">{status}</span></td>
                        <td class="text-center">
                            <form method="POST">
                                <input type="hidden" name="customer_id" value="{row['id']}">
                                <div class="d-flex flex-column gap-1">
                                    <a href="admin_customer_history.py?id={row['id']}" class="btn btn-sm btn-outline-primary" title="History">
                                        <i class="bi bi-clock-history me-1"></i> View History
                                    </a>
                                    <div class="d-flex gap-1">
                                        <input type="hidden" name="new_status" value="{'Blocked' if is_active else 'Active'}">
                                        <button type="submit" name="toggle_status" value="1" class="btn btn-sm {'btn-dark' if is_active else 'btn-success'} flex-grow-1">
                                            { 'Block' if is_active else 'Activate' }
                                        </button>
                                        <button type="submit" name="delete_customer" value="1" class="btn btn-sm btn-outline-danger" onclick="return confirm('Permanently delete this customer account?');">
                                            <i class="bi bi-trash"></i>
                                        </button>
                                    </div>
                                </div>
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

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")