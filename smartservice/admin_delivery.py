#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
# -*- coding: utf-8 -*-

import cgi, cgitb, pymysql, sys, os

cgitb.enable()
sys.stdout.reconfigure(encoding='utf-8')

print("Content-Type: text/html; charset=utf-8\n")

form = cgi.FieldStorage()


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""
drivers = []

try:
    con = get_db()
    cur = con.cursor()

    # --- ACTION: UPDATE STATUS ---
    if form.getvalue("update_status"):
        mid = form.getvalue("manager_id")
        new_status = form.getvalue("status_val")
        if mid and new_status:
            cur.execute("UPDATE delivery_managers SET status=%s WHERE id=%s", (new_status, mid))
            con.commit()
            message = f'<div class="alert alert-success shadow-sm"><strong>Success!</strong> Status updated to {new_status}</div>'

    # --- ACTION: DELETE MANAGER ---
    if form.getvalue("delete_manager"):
        mid = form.getvalue("manager_id")
        cur.execute("DELETE FROM delivery_managers WHERE id=%s", (mid,))
        con.commit()
        message = f'<div class="alert alert-danger shadow-sm"><strong>Deleted!</strong> Delivery Manager removed from system.</div>'

    # --- FETCH ALL DATA FROM REGISTER_DELIVER.PY ---
    cur.execute("""
        SELECT dm.*, 
        (SELECT COUNT(*) FROM bookings b WHERE b.delivery_manager_id = dm.id AND b.status='Delivered') as perf_count
        FROM delivery_managers dm
        ORDER BY dm.id DESC
    """)
    drivers = cur.fetchall()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'><b>Error:</b> {e}</div>"

# UI Badge Map
badge_map = {
    'Pending': 'bg-warning text-dark',
    'Approved': 'bg-success',
    'Rejected': 'bg-danger',
    'Inactive': 'bg-secondary'
}

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Delivery Management</title>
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
        .small-text {{ font-size: 0.85rem; }}
        .emergency-box {{ font-size: 0.75rem; background: #fff3cd; padding: 5px; border-radius: 5px; color: #856404; }}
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
        <a href="admin_delivery.py" class="active"><i class="bi bi-truck me-2"></i> Delivery Team</a>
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
        <h3 class="fw-bold m-0">Delivery Staff Management</h3>
        <span class="badge bg-primary px-3 py-2">{len(drivers)} Total Staff</span>
    </div>

    {message}

    <div class="card card-custom p-4">
        <div class="table-responsive">
            <table class="table table-hover align-middle">
                <thead class="table-light text-uppercase small">
                    <tr>
                        <th>ID & Profile</th>
                        <th>Logistics</th>
                        <th>Documents</th>
                        <th>Safety & Area</th>
                        <th>Status</th>
                        <th class="text-center">Action</th>
                    </tr>
                </thead>
                <tbody>
""")

for row in drivers:
    status = row.get('status') or 'Pending'
    status_class = badge_map.get(status, 'bg-info')

    # Correct path for ID proof viewing
    id_file = row.get('id_proof_file')
    doc_link = f'<a href="uploads/{id_file}" target="_blank" class="btn btn-sm btn-outline-primary mb-1"><i class="bi bi-file-earmark-person"></i> View {row.get("id_proof_type", "ID")}</a>' if id_file and id_file != "no_file.png" else '<span class="text-muted small">No File</span>'

    print(f"""
                    <tr>
                        <td>
                            <div class="fw-bold text-primary">#DEL-{row['id']}</div>
                            <div class="fw-bold">{row['full_name']}</div>
                            <div class="small-text">{row['mobile']}<br>{row['email']}</div>
                        </td>
                        <td>
                            <span class="badge bg-light text-dark border">{row['vehicle_type']}</span><br>
                            <small class="fw-bold text-secondary">{row['work_shift']} Shift</small><br>
                            <div class="small-text mt-1 text-success"><strong>{row['perf_count']}</strong> Delivered</div>
                        </td>
                        <td>
                            {doc_link}
                        </td>
                        <td>
                            <div class="small-text"><strong>Loc:</strong> {row.get('assigned_city')}, {row.get('assigned_area')}</div>
                            <div class="emergency-box mt-1">
                                <strong>Emergency:</strong> {row.get('emergency_name')} ({row.get('emergency_relation')})<br>
                                Ph: {row.get('emergency_mobile')}
                            </div>
                        </td>
                        <td><span class="badge {status_class}">{status}</span></td>
                        <td class="text-center">
                            <form method="POST">
                                <input type="hidden" name="manager_id" value="{row['id']}">
                                <div class="btn-group btn-group-sm mb-1 w-100">
                                    <button type="submit" name="status_val" value="Approved" class="btn btn-success" {"disabled" if status == "Approved" else ""}>Approve</button>
                                    <button type="submit" name="status_val" value="Rejected" class="btn btn-danger" {"disabled" if status == "Rejected" else ""}>Reject</button>
                                </div>
                                <div class="d-flex gap-1">
                                    <button type="submit" name="status_val" value="Blocked" class="btn btn-sm btn-dark flex-grow-1">Block</button>
                                    <button type="submit" name="delete_manager" value="1" class="btn btn-sm btn-outline-danger" onclick="return confirm('Delete this staff member permanently?');">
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

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")