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

    # --- FEATURE: UPDATE SETTINGS ---
    if form.getvalue("save_settings"):
        for key in ['delivery_charge', 'admin_commission', 'website_name', 'contact_email', 'service_types']:
            val = form.getvalue(key)
            cur.execute("UPDATE system_settings SET setting_value=%s WHERE setting_key=%s", (val, key))
        con.commit()
        message = '<div class="alert alert-success shadow-sm"><i class="bi bi-check-circle-fill me-2"></i>System settings updated successfully!</div>'

    # --- FETCH CURRENT SETTINGS ---
    cur.execute("SELECT setting_key, setting_value FROM system_settings")
    rows = cur.fetchall()
    settings = {row['setting_key']: row['setting_value'] for row in rows}

    # Count unread
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0")
    unread_count = cur.fetchone()['unread']

    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'>Error: {e}</div>"
    settings = {}

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | System Settings</title>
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
        .settings-card {{ background: white; border-radius: 15px; border: none; }}
        .form-label {{ font-weight: 600; color: #495057; }}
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
        <a href="admin_bookings.py"><i class="bi bi-calendar-check me-2"></i> All Bookings</a>
        <a href="admin_payments.py"><i class="bi bi-credit-card me-2"></i> Payments</a>
        <a href="admin_reviews.py"><i class="bi bi-star me-2"></i> Quality & Reviews</a>
        <a href="admin_reports.py"><i class="bi bi-graph-up-arrow me-2"></i> Reports</a>
        <a href="admin_settings.py" class="active"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h3 class="fw-bold mb-4">System Configurations</h3>

    {message}

    <form method="POST">
        <div class="row g-4">
            <div class="col-md-6">
                <div class="card settings-card shadow-sm p-4 h-100">
                    <h5 class="mb-4 text-primary"><i class="bi bi-cash-stack me-2"></i>Financial Controls</h5>
                    <div class="mb-3">
                        <label class="form-label">Delivery Charge (₹)</label>
                        <input type="number" name="delivery_charge" class="form-control" value="{settings.get('delivery_charge', '')}">
                        <small class="text-muted">Flat rate applied to every booking.</small>
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Admin Commission (%)</label>
                        <input type="number" name="admin_commission" class="form-control" value="{settings.get('admin_commission', '')}">
                        <small class="text-muted">Percentage taken from provider earnings.</small>
                    </div>
                </div>
            </div>

            <div class="col-md-6">
                <div class="card settings-card shadow-sm p-4 h-100">
                    <h5 class="mb-4 text-primary"><i class="bi bi-tools me-2"></i>Service Management</h5>
                    <div class="mb-3">
                        <label class="form-label">Active Service Types</label>
                        <textarea name="service_types" class="form-control" rows="4">{settings.get('service_types', '')}</textarea>
                        <small class="text-muted">Comma separated (e.g. Laundry, Cleaning, Plumbing)</small>
                    </div>
                </div>
            </div>

            <div class="col-12">
                <div class="card settings-card shadow-sm p-4">
                    <h5 class="mb-4 text-primary"><i class="bi bi-globe me-2"></i>Website Information</h5>
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label class="form-label">Website Name</label>
                            <input type="text" name="website_name" class="form-control" value="{settings.get('website_name', '')}">
                        </div>
                        <div class="col-md-6 mb-3">
                            <label class="form-label">Support Email</label>
                            <input type="email" name="contact_email" class="form-control" value="{settings.get('contact_email', '')}">
                        </div>
                    </div>
                </div>
            </div>

            <div class="col-12 text-end">
                <button type="submit" name="save_settings" value="1" class="btn btn-primary btn-lg px-5 shadow">
                    <i class="bi bi-save me-2"></i>Save All Settings
                </button>
            </div>
        </div>
    </form>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")