#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

# Enable error reporting for debugging
sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
# Extract the 'id' parameter from the URL
cust_id = form.getvalue("id")


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


customer_data = None
booking_history = []

try:
    con = get_db()
    cur = con.cursor()

    if cust_id:
        # 1. Fetch the specific customer's profile info
        cur.execute("SELECT * FROM customer_registration WHERE id=%s", (cust_id,))
        customer_data = cur.fetchone()

        # 2. Fetch all bookings related to this specific customer ID
        sql = """
            SELECT b.*, p.business_name as provider_name 
            FROM bookings b 
            LEFT JOIN service_providers p ON b.provider_id = p.id 
            WHERE b.customer_id = %s 
            ORDER BY b.id DESC
        """
        cur.execute(sql, (cust_id,))
        booking_history = cur.fetchall()

    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Database Error: {e}</div>")

# If no ID is provided or customer not found
if not customer_data:
    print(f"""
    <div class="container mt-5 text-center">
        <div class="alert alert-warning shadow-sm">
            <i class="bi bi-exclamation-triangle fs-1"></i>
            <h4 class="mt-3">Customer Not Found</h4>
            <p>Please provide a valid Customer ID in the URL (e.g., ?id=1).</p>
            <a href="admin_dashboard.py" class="btn btn-primary mt-3">Return to Dashboard</a>
        </div>
    </div>
    """)
    sys.exit()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Customer History - {customer_data['full_name']}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; }}
        .profile-card {{ background: white; border-radius: 15px; padding: 30px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
        .table-card {{ background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
        .status-badge {{ font-size: 0.75rem; padding: 6px 15px; border-radius: 50px; font-weight: 600; text-transform: uppercase; }}
    </style>
</head>
<body>

<div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h3 class="fw-bold m-0"><i class="bi bi-person-badge text-primary me-2"></i>Customer History</h3>
        <a href="admin_dashboard.py" class="btn btn-dark btn-sm rounded-pill px-4 shadow-sm">
            <i class="bi bi-arrow-left me-1"></i> Back
        </a>
    </div>

    <div class="profile-card mb-4 border-start border-primary border-5">
        <div class="row">
            <div class="col-md-8">
                <small class="text-muted text-uppercase fw-bold">Customer Name</small>
                <h2 class="fw-bold mb-3">{customer_data['full_name']}</h2>
                <div class="d-flex gap-4">
                    <span><i class="bi bi-telephone-fill text-primary me-2"></i>{customer_data['mobile_number']}</span>
                    <span><i class="bi bi-envelope-at-fill text-primary me-2"></i>{customer_data['email']}</span>
                </div>
            </div>
            <div class="col-md-4 text-md-end">
                <p class="mb-1 text-muted">Customer ID: <strong>#CUST-{customer_data['id']}</strong></p>
                <p class="mb-0 text-muted">Member Since: <strong>{customer_data['created_at'].strftime('%d %b, %Y')}</strong></p>
            </div>
        </div>
    </div>

    <div class="table-card card border-0">
        <div class="card-header bg-white py-3 border-bottom d-flex justify-content-between">
            <h5 class="fw-bold m-0">Recent Service Activity</h5>
            <span class="badge bg-secondary">{len(booking_history)} Records Found</span>
        </div>
        <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
                <thead class="table-light small text-uppercase">
                    <tr>
                        <th class="ps-4">Booking ID</th>
                        <th>Service Type</th>
                        <th>Address</th>
                        <th>Assigned Provider</th>
                        <th>Status</th>
                        <th>Payment</th>
                        <th class="pe-4 text-end">Action</th>
                    </tr>
                </thead>
                <tbody>
""")

for row in booking_history:
    # Color coding for status
    s_class = "bg-primary-subtle text-primary"
    if row['status'] == 'Completed':
        s_class = "bg-success-subtle text-success"
    elif row['status'] == 'Cancelled':
        s_class = "bg-danger-subtle text-danger"

    pay_color = "text-success" if row['payment_status'] == 'Paid' else "text-danger"

    print(f"""
                    <tr>
                        <td class="ps-4 fw-bold">#BK-{row['id']}</td>
                        <td>
                            <i class="bi {"bi-water text-info" if row['service_type'] == "Laundry" else "bi-truck text-success"} me-2"></i>
                            {row['service_type']}
                        </td>
                        <td class="small text-muted" title="{row['pickup_address']}">{row['pickup_address'][:30]}...</td>
                        <td>{row['provider_name'] if row['provider_name'] else '<span class="text-muted italic small">Unassigned</span>'}</td>
                        <td><span class="badge {s_class} status-badge">{row['status'] if row['status'] else 'New'}</span></td>
                        <td>
                            <div class="{pay_color} fw-bold small">{row['payment_status']}</div>
                            <small class="text-muted">{row['payment_method']}</small>
                        </td>
                        <td class="pe-4 text-end">
                            <a href="receipt.py?bid={row['id']}" class="btn btn-sm btn-outline-primary" title="View Receipt">
                                <i class="bi bi-file-earmark-pdf"></i>
                            </a>
                        </td>
                    </tr>
    """)

if not booking_history:
    print(
        "<tr><td colspan='7' class='text-center py-5 text-muted'>No service logs available for this customer.</td></tr>")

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