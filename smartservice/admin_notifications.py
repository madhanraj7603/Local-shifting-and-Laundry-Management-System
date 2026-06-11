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

message_info = ""
unread_count = 0

try:
    con = get_db()
    cur = con.cursor()

    # --- MARK AS READ LOGIC ---
    if form.getvalue("action") == "mark_read":
        # Updates only notifications meant for the Admin
        cur.execute("UPDATE notifications SET is_read=1 WHERE user_type='Admin' AND is_read=0")
        con.commit()
        message_info = "<div class='alert alert-success border-0 shadow-sm'><i class='bi bi-check-circle me-2'></i>All alerts marked as read.</div>"

    # --- FETCH LIVE UNREAD COUNT FOR SIDEBAR ---
    # This ensures the badge updates in real-time
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0 AND user_type='Admin'")
    notif_res = cur.fetchone()
    unread_count = notif_res['unread'] if notif_res else 0

    # --- FETCH NOTIFICATION LIST ---
    cur.execute("SELECT * FROM notifications WHERE user_type = 'Admin' ORDER BY created_at DESC LIMIT 50")
    rows = cur.fetchall()

except Exception as e:
    message_info = f"<div class='alert alert-danger'>Error: {e}</div>"
    rows = []

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>System Notifications | Smart Admin</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f6f9; font-family: 'Segoe UI', sans-serif; }}
        /* EXACT SIDEBAR STYLE */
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
        .main-content {{ margin-left: 16.66%; padding: 30px; }}
        .notif-card {{ background: white; border-radius: 12px; padding: 20px; margin-bottom: 15px; display: flex; align-items: center; transition: 0.2s; }}
        .notif-card.unread {{ border-left: 5px solid #0d6efd; background: #f0f7ff; }}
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
        <a href="admin_notifications.py" class="active">
            <i class="bi bi-bell me-2"></i> Notifications 
            {f'<span class="badge bg-danger ms-1">{unread_count}</span>' if unread_count > 0 else ''}
        </a>
        <a href="admin_settings.py"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="fw-bold m-0 text-dark">System Notifications</h2>
        <a href="admin_notifications.py?action=mark_read" class="btn btn-outline-primary btn-sm rounded-pill px-4 shadow-sm">
            <i class="bi bi-check-all me-1"></i> Mark All as Read
        </a>
    </div>
    {message_info}
    <div class="mt-4">
""")

if not rows:
    print("<div class='text-center py-5 text-muted'><h5><i class='bi bi-bell-slash me-2'></i>No notifications found.</h5></div>")
else:
    for row in rows:
        unread_style = "unread shadow-sm" if not row['is_read'] else "border"
        icon, color = "bi-info-circle", "bg-secondary"
        msg = row['message'].lower()

        # Dynamic Icon Assignment based on message content
        if "payment" in msg: icon, color = "bi-currency-rupee", "bg-success"
        elif "booking" in msg: icon, color = "bi-calendar-check", "bg-info"
        elif "registration" in msg: icon, color = "bi-person-plus", "bg-primary"

        print(f"""
        <div class="notif-card {unread_style}">
            <div class="rounded-circle {color} text-white d-flex align-items-center justify-content-center me-3" style="width: 50px; height: 50px;">
                <i class="bi {icon} fs-4"></i>
            </div>
            <div class="flex-grow-1">
                <div class="d-flex justify-content-between">
                    <span class="fw-bold text-dark">{row['message']}</span>
                    <small class="text-muted">{row['created_at'].strftime('%H:%M, %d %b')}</small>
                </div>
            </div>
        </div>
        """)

try:
    con.close()
except:
    pass

print("</div></div></body></html>")