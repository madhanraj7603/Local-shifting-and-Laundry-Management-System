#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
dm_id = form.getvalue("id") or 1


# --- DATABASE CONNECTION ---
def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message_info = ""

# --- ACTION: MARK ALL AS READ ---
if form.getvalue("action") == "mark_read":
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("UPDATE notifications SET is_read=1 WHERE user_id=%s AND user_type='delivery_manager'", (dm_id,))
        con.commit()
        con.close()
        message_info = "<div class='alert alert-success border-0 shadow-sm'>All notifications marked as read.</div>"
    except Exception as e:
        message_info = f"<div class='alert alert-danger'>{e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Notifications | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}

       .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 16.66%; z-index: 1000;
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}
        .nav-link {{ color: #bdc3c7; padding: 12px 25px; display: flex; align-items: center; text-decoration: none; border-left: 4px solid transparent; transition: 0.3s; }}
        .nav-link:hover {{ background: #34495e; color: #fff; }}
        .nav-link.active {{ background: #34495e; color: #fff; border-left-color: var(--accent-blue); }}
        .nav-link i {{ margin-right: 15px; font-size: 1.2rem; }}

        .main-content {{ margin-left: 250px; padding: 30px; }}
        .notif-card {{ background: white; border-radius: 12px; border: none; transition: 0.2s; border-left: 4px solid transparent; }}
        .notif-card.unread {{ border-left-color: var(--accent-blue); background: #f0f7ff; }}
        .notif-icon {{ width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Delivery Portal</p>
    </div>
    <nav class="mt-3">
        <a href="delivery_dashboard.py?id={dm_id}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="dm_pickups.py?id={dm_id}"><i class="bi bi-box-seam me-2"></i> Pickup Orders</a>
        <a href="dm_deliveries.py?id={dm_id}"><i class="bi bi-truck me-2"></i> Delivery Orders</a>
        <a href="dm_status.py?id={dm_id}"><i class="bi bi-arrow-repeat me-2"></i> Update Status</a>
        <a href="dm_notifications.py?id={dm_id}" class="active"><i class="bi bi-bell"></i> Notifications</a>
        <a href="dm_earnings.py?id={dm_id}"><i class="bi bi-wallet2 me-2"></i> Earnings</a>
        <a href="dm_history.py?id={dm_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="dm_profile.py?id={dm_id}"><i class="bi bi-person-gear me-2"></i> Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
            <h2 class="fw-bold mb-0">Notifications</h2>
            <p class="text-muted">Stay updated with your latest assignments.</p>
        </div>
        <a href="dm_notifications.py?id={dm_id}&action=mark_read" class="btn btn-sm btn-outline-primary rounded-pill px-3">
            Mark all as read
        </a>
    </div>

    {message_info}

    <div class="row">
""")

try:
    con = get_db()
    cur = con.cursor()
    cur.execute("""
        SELECT * FROM notifications 
        WHERE user_id = %s AND user_type = 'delivery_manager' 
        ORDER BY created_at DESC LIMIT 20
    """, (dm_id,))

    rows = cur.fetchall()

    if not rows:
        print("""
            <div class="text-center py-5">
                <i class="bi bi-bell-slash fs-1 text-muted"></i>
                <h5 class="mt-3 text-muted">No notifications yet</h5>
            </div>
        """)
    else:
        for row in rows:
            unread_class = "unread shadow-sm" if not row['is_read'] else ""
            icon_bg = "bg-primary-subtle text-primary" if "Pickup" in row[
                'message'] else "bg-success-subtle text-success"
            if "Payment" in row['message']: icon_bg = "bg-warning-subtle text-warning"

            print(f"""
            <div class="col-12 mb-3">
                <div class="card notif-card {unread_class} p-3">
                    <div class="d-flex align-items-center">
                        <div class="notif-icon {icon_bg} me-3">
                            <i class="bi bi-info-circle"></i>
                        </div>
                        <div class="flex-grow-1">
                            <div class="d-flex justify-content-between">
                                <span class="fw-bold text-dark">{row['message']}</span>
                                <small class="text-muted">{row['created_at'].strftime('%I:%M %p, %d %b')}</small>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """)
    con.close()
except Exception as e:
    print(f"<p class='text-danger'>Error fetching notifications: {e}</p>")

print("""
    </div>
</div>
</body>
</html>
""")