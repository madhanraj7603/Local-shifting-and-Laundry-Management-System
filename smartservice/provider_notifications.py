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


message_alert = ""

# Action: Mark all as read
if form.getvalue("action") == "clear":
    try:
        con = get_db()
        cur = con.cursor()
        cur.execute("UPDATE notifications SET is_read=1 WHERE user_id=%s AND user_type='Provider'", (pid,))
        con.commit()
        con.close()
        message_alert = "<div class='alert alert-success alert-dismissible fade show shadow-sm'>All notifications cleared.</div>"
    except Exception as e:
        message_alert = f"<div class='alert alert-danger'>{e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Provider Notifications | SmartService</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        :root {{ --primary-dark: #2c3e50; --accent-blue: #3498db; --bg-light: #f8f9fa; }}
        body {{ background-color: var(--bg-light); font-family: 'Segoe UI', sans-serif; }}

        /* Sidebar - Exact match to customer_dashboard.py */
        .sidebar {{ 
            min-height: 100vh; 
            background: #2c3e50; 
            color: white; 
            position: fixed; 
            width: 16.66%; 
            z-index: 1000; 
        }}
        .sidebar a {{ 
            color: #bdc3c7; 
            text-decoration: none; 
            padding: 12px 20px; 
            display: block; 
            transition: 0.3s; 
        }}
        .sidebar a:hover, .sidebar a.active {{ 
            background: #34495e; 
            color: white; 
            border-left: 4px solid #3498db; 
        }}
        .nav-link {{ color: #bdc3c7; padding: 12px 25px; display: flex; align-items: center; text-decoration: none; border-left: 4px solid transparent; transition: 0.3s; }}
        .nav-link:hover {{ background: #34495e; color: #fff; }}
        .nav-link.active {{ background: #34495e; color: #fff; border-left-color: var(--accent-blue); }}
        .nav-link i {{ margin-right: 15px; font-size: 1.2rem; }}

        .main-content {{ margin-left: 250px; padding: 30px; }}

        /* NOTIFICATION STYLING */
        .notif-card {{ 
            background: white; border-radius: 12px; border: none; 
            margin-bottom: 15px; transition: 0.3s; border-left: 5px solid #dee2e6;
        }}
        .notif-card.unread {{ border-left-color: var(--accent-blue); background-color: #f8faff; }}
        .icon-box {{
            width: 45px; height: 45px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center; font-size: 1.2rem;
        }}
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
        <a href="provider_process.py?id={pid}"> <i class="bi bi-gear-wide-connected me-2"></i> Process</a>
        <a href="provider_coordination.py?id={pid}" class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="nav-link"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" class="nav-link"><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_notifications.py?id={pid}"class="active"><i class="bi bi-bell"></i> Notifications</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
            <h2 class="fw-bold m-0">Notifications</h2>
            <p class="text-muted">Stay updated with your service requests and payments.</p>
        </div>
        <a href="provider_notifications.py?id={pid}&action=clear" class="btn btn-outline-primary btn-sm rounded-pill px-3">
            Mark all as read
        </a>
    </div>

    {message_alert}

    <div class="row">
""")

try:
    con = get_db()
    cur = con.cursor()
    cur.execute("""
        SELECT * FROM notifications 
        WHERE user_id = %s AND user_type = 'Provider' 
        ORDER BY created_at DESC LIMIT 20
    """, (pid,))

    rows = cur.fetchall()

    if not rows:
        print("""
            <div class="col-12 text-center py-5">
                <i class="bi bi-bell-slash fs-1 text-muted"></i>
                <h5 class="mt-3 text-muted">No notifications yet</h5>
            </div>
        """)
    else:
        for row in rows:
            is_unread = "unread shadow-sm" if not row['is_read'] else "border-light"

            # ICON LOGIC
            icon, color = "bi-info-circle", "bg-secondary-subtle text-secondary"
            msg = row['message']

            if "Order" in msg or "Booking" in msg:
                icon, color = "bi-bag-plus-fill", "bg-primary-subtle text-primary"
            elif "Pickup" in msg or "Delivery" in msg:
                icon, color = "bi-truck", "bg-info-subtle text-info"
            elif "Payment" in msg:
                icon, color = "bi-currency-rupee", "bg-success-subtle text-success"
            elif "review" in msg.lower():
                icon, color = "bi-star-fill", "bg-warning-subtle text-warning"

            print(f"""
            <div class="col-12">
                <div class="card notif-card {is_unread} p-3">
                    <div class="d-flex align-items-center">
                        <div class="icon-box {color} me-3">
                            <i class="bi {icon}"></i>
                        </div>
                        <div class="flex-grow-1">
                            <div class="d-flex justify-content-between align-items-start">
                                <span class="fw-bold text-dark">{row['message']}</span>
                                <small class="text-muted">{row['created_at'].strftime('%d %b, %H:%M')}</small>
                            </div>
                            <span class="badge bg-light text-muted border-0 mt-1 small" style="font-size:0.7rem;">{row['type']}</span>
                        </div>
                        {"<div class='ms-3'><span class='badge bg-primary rounded-pill' style='font-size: 0.6rem;'>NEW</span></div>" if not row['is_read'] else ""}
                    </div>
                </div>
            </div>
            """)
    con.close()
except Exception as e:
    print(f"<div class='alert alert-danger'>Error: {e}</div>")

print("""
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")