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
reviews = []

try:
    con = get_db()
    cur = con.cursor()

    # --- FEATURE: DELETE INAPPROPRIATE REVIEW ---
    if form.getvalue("delete_review"):
        rid = form.getvalue("review_id")
        cur.execute("DELETE FROM reviews WHERE id=%s", (rid,))
        con.commit()
        message = f'<div class="alert alert-warning">Review #{rid} has been removed.</div>'

    # Count unread
    cur.execute("SELECT COUNT(*) as unread FROM notifications WHERE is_read=0")
    unread_count = cur.fetchone()['unread']

    # --- FEATURE: VIEW REVIEWS WITH CUSTOMER & PROVIDER NAMES ---
    cur.execute("""
        SELECT r.*, 
               c.full_name as customer_name, 
               p.business_name as provider_name,
               b.service_type
        FROM reviews r
        JOIN customer_registration c ON r.customer_id = c.id
        JOIN bookings b ON r.booking_id = b.id
        JOIN service_providers p ON b.provider_id = p.id
        ORDER BY r.created_at DESC
    """)
    reviews = cur.fetchall()
    con.close()
except Exception as e:
    message = f"<div class='alert alert-danger'>Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Admin | Ratings & Reviews</title>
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
        .review-card {{ background: white; border-radius: 12px; border: none; transition: 0.3s; }}
        .low-rating {{ border-left: 5px solid #dc3545 !important; background-color: #fff8f8; }}
        .star-filled {{ color: #ffc107; }}
        .star-empty {{ color: #dee2e6; }}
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
        <a href="admin_reviews.py" class="active"><i class="bi bi-star me-2"></i> Quality & Reviews</a>
        <a href="admin_reports.py"><i class="bi bi-graph-up-arrow me-2"></i> Reports</a>
        <a href="admin_settings.py"><i class="bi bi-gear me-2"></i> System Settings</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <h3 class="fw-bold mb-2">Service Quality Monitoring</h3>
    <p class="text-muted mb-4">Monitor customer feedback and manage service ratings.</p>

    {message}

    <div class="row g-4">
""")

if not reviews:
    print("<div class='col-12 text-center py-5'><p class='text-muted'>No reviews submitted yet.</p></div>")

for row in reviews:
    # Alert logic for Low Ratings (1 or 2 stars)
    is_low = "low-rating" if int(row['rating']) <= 2 else ""
    alert_badge = '<span class="badge bg-danger ms-2"><i class="bi bi-exclamation-triangle"></i> Low Rating Alert</span>' if is_low else ""

    # Generate Star Icons
    stars = ""
    for i in range(1, 6):
        if i <= int(row['rating']):
            stars += '<i class="bi bi-star-fill star-filled"></i> '
        else:
            stars += '<i class="bi bi-star star-empty"></i> '

    print(f"""
        <div class="col-12">
            <div class="card review-card shadow-sm p-3 {is_low}">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <div class="d-flex align-items-center">
                            <h5 class="mb-0 fw-bold">{row['customer_name']}</h5>
                            {alert_badge}
                        </div>
                        <div class="text-muted small mb-2">
                            Reviewed <strong>{row['provider_name']}</strong> ({row['service_type']}) 
                            for Booking <span class="badge bg-light text-dark">#BK-{row['booking_id']}</span>
                        </div>
                        <div class="mb-2">{stars} <span class="fw-bold ms-2">{row['rating']}/5</span></div>
                        <p class="text-dark italic mb-1">"{row['comment']}"</p>
                        <small class="text-muted">{row['created_at'].strftime('%d %b %Y, %I:%M %p')}</small>
                    </div>
                    <div class="text-end">
                        <form method="POST" onsubmit="return confirm('Delete this review permanently?');">
                            <input type="hidden" name="review_id" value="{row['id']}">
                            <button type="submit" name="delete_review" value="1" class="btn btn-sm btn-outline-danger">
                                <i class="bi bi-trash me-1"></i> Delete
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    """)

print("""
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")