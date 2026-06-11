#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
pid = form.getvalue("id") or 1
bid = form.getvalue("bid")  # The specific Booking ID to process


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

# --- UPDATE STATUS LOGIC ---
if form.getvalue("update_step"):
    new_status = form.getvalue("new_status")
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("UPDATE bookings SET status=%s WHERE id=%s AND provider_id=%s", (new_status, bid, pid))
        con.commit()
        con.close()
        message = f"""
            <div class='alert alert-success alert-dismissible fade show shadow-sm' role='alert'>
                <i class='bi bi-check-circle-fill me-2'></i>
                Status updated to <b>{new_status}</b>. Customer and Admin dashboards updated.
                <button type='button' class='btn-close' data-bs-dismiss='alert'></button>
            </div>"""
    except Exception as e:
        message = f"<div class='alert alert-danger'>Error: {e}</div>"

# --- FETCH ORDER DETAILS ---
order = None
try:
    con = get_db()
    cur = con.cursor()
    sql = "SELECT b.*, c.full_name FROM bookings b JOIN customer_registration c ON b.customer_id = c.id WHERE b.id=%s"
    cur.execute(sql, (bid,))
    order = cur.fetchone()
    con.close()
except:
    pass

# Status list for the progress tracker
steps = ["Picked Up", "In Service", "Ready for Delivery", "Out for Delivery", "Completed"]

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Service Processing | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* Sidebar - Matching Customer Dashboard */
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}

        /* Timeline UI */
        .process-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); overflow: hidden; }}
        .step-item {{ padding: 15px; border-radius: 10px; border: 2px solid #f1f1f1; text-align: center; flex: 1; transition: 0.3s; font-weight: 600; }}
        .step-item.active {{ border-color: #3498db; background: #ebf5fb; color: #3498db; }}
        .step-item.done {{ border-color: #2ecc71; background: #eafaf1; color: #2ecc71; }}

        .info-label {{ font-size: 0.75rem; text-transform: uppercase; color: #95a5a6; font-weight: bold; letter-spacing: 1px; }}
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
        <a href="provider_orders.py?id={pid}"><i class="bi bi-list-task me-2"></i>Assigned Orders</a>
       <a href="provider_orders.py?id={pid}" class ="active"><i class="bi bi-gear-wide-connected me-2"></i> Process</a>
        <a href="provider_coordination.py?id={pid} class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="nav-link"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" class="nav-link"><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_notifications.py?id={pid}"><i class="bi bi-bell"></i> Notifications</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="container-fluid">
        <nav aria-label="breadcrumb">
            <ol class="breadcrumb">
                <li class="breadcrumb-item"><a href="assigned_tasks.py?id={pid}">Orders</a></li>
                <li class="breadcrumb-item active">Service Processing</li>
            </ol>
        </nav>

        <h2 class="fw-bold mb-4">Order Processing: #{bid}</h2>
        {message}

        <div class="row g-4">
            <div class="col-md-8">
                <div class="process-card p-4">
                    <h5 class="fw-bold mb-4">Live Status Update</h5>

                    <div class="d-flex gap-2 mb-5">
""")

# Loop to create the visual timeline
current_status = order['status'] if order else ""
for step in steps:
    status_class = ""
    if step == current_status:
        status_class = "active"
    elif steps.index(step) < (steps.index(current_status) if current_status in steps else 0):
        status_class = "done"

    icon = "bi-check-circle-fill" if status_class == "done" else "bi-circle"
    print(f"""<div class="step-item {status_class}"><i class="bi {icon} me-1"></i> {step}</div>""")

print(f"""
                    </div>

                    <form method="post" class="bg-light p-4 rounded-4">
                        <input type="hidden" name="bid" value="{bid}">
                        <div class="row align-items-end">
                            <div class="col-md-8">
                                <label class="form-label fw-bold">Update to Next Stage</label>
                                <select name="new_status" class="form-select form-select-lg shadow-sm">
                                    <option value="Picked Up" {"selected" if current_status == "Picked Up" else ""}>Picked Up</option>
                                    <option value="In Service" {"selected" if current_status == "In Service" else ""}>In Service</option>
                                    <option value="Ready for Delivery" {"selected" if current_status == "Ready for Delivery" else ""}>Ready for Delivery</option>
                                    <option value="Out For Delivery" {"selected" if current_status == "Out For Delivery" else ""}>Out For Delivery</option>
                                    <option value="Completed" {"selected" if current_status == "Completed" else ""}>Mark as Completed</option>
                                </select>
                            </div>
                            <div class="col-md-4">
                                <button type="submit" name="update_step" value="1" class="btn btn-primary btn-lg w-100 shadow">
                                    Update Status
                                </button>
                            </div>
                        </div>
                    </form>
                </div>
            </div>

            <div class="col-md-4">
                <div class="process-card p-4">
                    <h5 class="fw-bold mb-3">Order Details</h5>
                    <div class="mb-3">
                        <p class="info-label mb-0">Customer Name</p>
                        <p class="fw-bold mb-0 text-dark">{order['full_name'] if order else 'N/A'}</p>
                    </div>
                    <div class="mb-3">
                        <p class="info-label mb-0">Service Type</p>
                        <p class="fw-bold mb-0"><i class="bi bi-tools text-primary me-1"></i> {order['service_type'] if order else 'N/A'}</p>
                    </div>
                    <div class="mb-3">
                        <p class="info-label mb-0">Pickup Address</p>
                        <p class="small text-muted">{order['pickup_address'] if order else 'N/A'}</p>
                    </div>
                    <hr>
                    <div class="alert alert-secondary py-2 small">
                        <i class="bi bi-info-circle me-2"></i> Changes here are visible to the customer immediately.
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")