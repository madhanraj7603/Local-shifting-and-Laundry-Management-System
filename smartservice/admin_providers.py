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
providers = []

try:
    con = get_db()
    cur = con.cursor()

    # --- ACTION: UPDATE STATUS ---
    if form.getvalue("update_status"):
        pid = form.getvalue("provider_id")
        new_status = form.getvalue("status_val")
        cur.execute("UPDATE service_providers SET status=%s WHERE id=%s", (new_status, pid))
        con.commit()
        message = f'<div class="alert alert-success shadow-sm border-0"><strong>Success!</strong> Provider #{pid} status updated to {new_status}</div>'

    # --- NEW ACTION: DELETE PROVIDER ---
    if form.getvalue("delete_provider"):
        pid = form.getvalue("provider_id")
        cur.execute("DELETE FROM service_providers WHERE id=%s", (pid,))
        con.commit()
        message = f'<div class="alert alert-danger shadow-sm border-0"><strong>Deleted!</strong> Provider #{pid} has been removed from the system.</div>'

    # --- FETCH ALL DATA ---
    cur.execute("SELECT * FROM service_providers ORDER BY id DESC")
    providers = cur.fetchall()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'>Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Provider Verification</title>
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
        .provider-card {{ background: white; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); border: none; }}
        .bank-details {{ font-size: 0.75rem; color: #6c757d; background: #f8f9fa; padding: 8px; border-radius: 8px; }}
        .doc-btn {{ font-size: 0.7rem; margin-bottom: 2px; width: 100%; text-align: left; }}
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
        <a href="admin_providers.py" class="active"><i class="bi bi-shop me-2"></i> Providers</a>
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
        <h3 class="fw-bold m-0">Verification & Documents</h3>
        <span class="badge bg-primary px-3 py-2">{len(providers)} Total Providers</span>
    </div>

    {message}

    <div class="provider-card p-4">
        <div class="table-responsive">
            <table class="table table-hover align-middle" style="font-size: 0.9rem;">
                <thead class="table-light text-uppercase small">
                    <tr>
                        <th>Business & Reg</th>
                        <th>Documents & Services</th>
                        <th>Coverage & Capacity</th>
                        <th>Bank Details</th>
                        <th>Status</th>
                        <th class="text-center">Action</th>
                    </tr>
                </thead>
                <tbody>
""")

for row in providers:
    id_file = row.get('id_proof_file')
    lc_file = row.get('license_file')

    id_link = f'<a href="{id_file}" target="_blank" class="btn btn-sm btn-outline-primary doc-btn"><i class="bi bi-file-earmark-person"></i> View ID ({row.get("id_proof_type", "Proof")})</a>' if id_file else '<span class="text-muted small">No ID Uploaded</span>'
    lc_link = f'<a href="{lc_file}" target="_blank" class="btn btn-sm btn-outline-secondary doc-btn"><i class="bi bi-file-earmark-check"></i> View License</a>' if lc_file else '<span class="text-muted small">No License Uploaded</span>'

    status = row['status']
    status_class = "bg-warning text-dark" if status == 'Pending' else "bg-success" if status == 'Approved' else "bg-danger"

    print(f"""
                    <tr>
                        <td>
                            <div class="fw-bold text-primary">{row['business_name']}</div>
                            <div class="small">Owner: {row['owner_name']}</div>
                            <div class="small text-muted">Reg: {row.get('reg_number', 'N/A')}</div>
                            <div class="small text-muted">{row['mobile']}</div>
                        </td>
                        <td>
                            <div class="mb-2">{id_link}<br>{lc_link}</div>
                            <div class="small fw-bold text-info">{row['service_type']}</div>
                            <div class="small text-muted italic" style="font-size:0.75rem;">Tools: {row.get('available_services', 'N/A')}</div>
                        </td>
                        <td>
                            <div class="small"><strong>Area:</strong> {row.get('coverage_area', 'N/A')} KM</div>
                            <div class="small"><strong>Staff:</strong> {row.get('staff_count', 0)} | <strong>Fleet:</strong> {row.get('vehicles_available', 'N/A')}</div>
                            <div class="small text-muted">Hours: {row.get('operating_hours', 'N/A')}</div>
                        </td>
                        <td>
                            <div class="bank-details">
                                <strong>{row.get('billing_name', 'N/A')}</strong><br>
                                Acc: {row.get('bank_account_no', 'N/A')}<br>
                                IFSC: {row.get('ifsc_code', 'N/A')}
                            </div>
                        </td>
                        <td><span class="badge {status_class}">{status}</span></td>
                        <td class="text-center">
                            <form method="POST" class="d-flex flex-column gap-1">
                                <input type="hidden" name="provider_id" value="{row['id']}">
                                <div class="btn-group btn-group-sm">
                                    <button type="submit" name="status_val" value="Approved" class="btn btn-success" {"disabled" if status == 'Approved' else ""}>Approve</button>
                                    <button type="submit" name="status_val" value="Rejected" class="btn btn-danger" {"disabled" if status == 'Rejected' else ""}>Reject</button>
                                </div>
                                <div class="d-flex gap-1">
                                    <button type="submit" name="status_val" value="Blocked" class="btn btn-sm btn-dark flex-grow-1" {"disabled" if status == 'Blocked' else ""}>Block</button>
                                    <button type="submit" name="delete_provider" value="1" class="btn btn-sm btn-outline-danger" onclick="return confirm('Are you sure you want to delete this provider permanently?');">
                                        <i class="bi bi-trash"></i>
                                    </button>
                                </div>
                                <input type="hidden" name="update_status" value="1">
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