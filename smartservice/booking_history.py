#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
customer_id = form.getvalue("id") or 1

# --- DATABASE CONNECTION ---
bookings = []
try:
    con = pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )
    cur = con.cursor()
    # Fetch all past and current bookings
    cur.execute("SELECT * FROM bookings WHERE customer_id=%s ORDER BY id DESC", (customer_id,))
    bookings = cur.fetchall()
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {e}</div>")

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Booking History | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* Sidebar Styling exactly from customer_dashboard.py */
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        /* Main Content Adjustment */
        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}

        .history-card {{ background: white; border-radius: 15px; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.05); overflow: hidden; }}
        .status-badge {{ padding: 6px 12px; border-radius: 50px; font-size: 0.85rem; font-weight: 600; }}
        .table thead {{ background: #f8f9fa; }}
        .table th {{ border: none; padding: 15px; color: #7f8c8d; text-transform: uppercase; font-size: 0.8rem; }}
        .table td {{ padding: 15px; vertical-align: middle; border-top: 1px solid #f1f1f1; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Customer Portal</p>
    </div>
    <nav class="mt-3">
        <a href="customer_dashboard.py?id={customer_id}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="book_service.py?id={customer_id}"><i class="bi bi-plus-circle me-2"></i> Book Service</a>
        <a href="track_order.py?id={customer_id}"><i class="bi bi-truck me-2"></i> Track Order</a>
        <a href="booking_history.py?id={customer_id}" class="active"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="profile.py?id={customer_id}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
            <h2 class="fw-bold m-0">Booking History</h2>
            <p class="text-muted">Review all your past and current service requests</p>
        </div>
        <button class="btn btn-outline-primary" onclick="window.print()">
            <i class="bi bi-printer me-2"></i>Print Report
        </button>
    </div>

    <div class="history-card">
        <div class="table-responsive">
            <table class="table mb-0">
                <head>
                    <tr>
                        <th>Order ID</th>
                        <th>Service Type</th>
                        <th>Pickup Date</th>
                        <th>Amount</th>
                        <th>Status</th>
                        <th class="text-center">Action</th>
                    </tr>
                </head>
                <body>
""")

if not bookings:
    print("<tr><td colspan='6' class='text-center py-5 text-muted'>No bookings found in your history.</td></tr>")

for row in bookings:
    status = row['status'] or "New Request"
    s_class = "bg-primary-subtle text-primary"
    if status == "Completed":
        s_class = "bg-success-subtle text-success"
    elif status == "Cancelled":
        s_class = "bg-danger-subtle text-danger"
    elif "Processing" in status:
        s_class = "bg-warning-subtle text-warning"

    print(f"""
                    <tr>
                        <td><span class="fw-bold">#{row['id']}</span></td>
                        <td>
                            <div class="d-flex align-items-center">
                                <i class="bi {"bi-water text-info" if row['service_type'] == "Laundry" else "bi-truck text-success"} me-2 fs-5"></i>
                                {row['service_type']}
                            </div>
                        </td>
                        <td>{row['pickup_date']}</td>
                        <td><span class="fw-bold text-dark">₹{row['amount']}</span></td>
                        <td><span class="badge {s_class} status-badge">{status}</span></td>
                        <td class="text-center">
                            <div class="btn-group">
                                <a href="details.py?bid={row['id']}" class="btn btn-sm btn-light border" title="View Details">
                                    <i class="bi bi-eye"></i>
                                </a>
                                <a href="book_service.py?id={customer_id}&rebook={row['id']}" class="btn btn-sm btn-dark" title="Rebook">
                                    <i class="bi bi-arrow-repeat"></i>
                                </a>
                            </div>
                        </td>
                    </tr>
    """)

print("""
                </body>
            </table>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")