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


message = ""

# --- ACTION: UPDATE STATUS ---
if form.getvalue("update_status"):
    bid = form.getvalue("bid")
    new_status = form.getvalue("new_status")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("UPDATE bookings SET status=%s WHERE id=%s AND provider_id=%s", (new_status, bid, pid))
        con.commit()
        con.close()
        message = f"<div class='alert alert-success shadow-sm'>Order #{bid} updated to <b>{new_status}</b></div>"
    except Exception as e:
        message = f"<div class='alert alert-danger'>Update Error: {e}</div>"

# --- FETCH ASSIGNED ORDERS ---
tasks = []
try:
    con = get_db()
    cur = con.cursor()
    # Joining with customer table to show Customer Name
    sql = """
        SELECT b.*, c.full_name as customer_name 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id 
        WHERE b.provider_id = %s 
        ORDER BY b.id DESC
    """
    cur.execute(sql, (pid,))
    tasks = cur.fetchall()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'>Database Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Assigned Orders | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* Sidebar Styling - Matching Dashboard */
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}

        .order-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); overflow: hidden; }}
        .status-badge {{ padding: 6px 12px; border-radius: 50px; font-size: 0.85rem; font-weight: 600; }}
        .table thead {{ background: #f8f9fa; }}
        .table th {{ border: none; padding: 15px; color: #7f8c8d; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 1px; }}
        .table td {{ padding: 18px 15px; vertical-align: middle; border-top: 1px solid #f1f1f1; }}
        .address-text {{ font-size: 0.85rem; color: #6c757d; max-width: 200px; display: block; }}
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
        <a href="provider_orders.py?id={pid}" class="active"><i class="bi bi-list-task me-2"></i> Assigned Orders</a>
        <a href="provider_coordination.py?id={pid}" class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="nav-link"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" ><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
            <h2 class="fw-bold m-0">Assigned Orders</h2>
            <p class="text-muted">Manage and update status for orders assigned by Admin</p>
        </div>
    </div>

    {message}

    <div class="order-card mt-3">
        <div class="table-responsive">
            <table class="table mb-0">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Customer</th>
                        <th>Service</th>
                        <th>Pickup Address</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
""")

if not tasks:
    print("<tr><td colspan='6' class='text-center py-5 text-muted'>No orders currently assigned to you.</td></tr>")

for row in tasks:
    status = row['status']
    badge_color = "bg-primary-subtle text-primary"
    if status == "Completed":
        badge_color = "bg-success-subtle text-success"
    elif "Processing" in status or "In Service" in status:
        badge_color = "bg-warning-subtle text-warning"

    print(f"""
                    <tr>
                        <td><span class="fw-bold text-dark">#{row['id']}</span></td>
                        <td>
                            <div class="fw-bold">{row['customer_name']}</div>
                            <small class="text-muted">ID: {row['customer_id']}</small>
                        </td>
                        <td>
                            <span class="badge bg-light text-dark border">
                                <i class="bi {"bi-water text-info" if row['service_type'] == "Laundry" else "bi-truck text-success"} me-1"></i>
                                {row['service_type']}
                            </span>
                        </td>
                        <td>
                            <span class="address-text">
                                <i class="bi bi-geo-alt me-1"></i> {row['pickup_address']}
                            </span>
                        </td>
                        <td>
                            <span class="badge {badge_color} status-badge">{status}</span>
                        </td>
                        <td>
                            <form method="post" class="d-flex gap-2">
                                <input type="hidden" name="bid" value="{row['id']}">
                                <select name="new_status" class="form-select form-select-sm shadow-sm" style="width: 150px;">
                                    <option value="New Request" {"selected" if status == "New Request" else ""}>Accept Order</option>
                                    <option value="Pickup Assigned" {"selected" if status == "Pickup Assigned" else ""}>Pickup Assigned</option>
                                    <option value="Picked Up" {"selected" if status == "Picked Up" else ""}>Picked Up</option>
                                    <option value="In Service" {"selected" if status == "In Service" else ""}>In Service</option>
                                    <option value="Out For Delivery" {"selected" if status == "Out For Delivery" else ""}>Out For Delivery</option>
                                    <option value="Completed" {"selected" if status == "Completed" else ""}>Mark Completed</option>
                                </select>
                                <button type="submit" name="update_status" value="1" class="btn btn-sm btn-dark">
                                    <i class="bi bi-check2"></i>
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

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")