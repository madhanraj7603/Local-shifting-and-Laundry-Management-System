#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

# Error reporting for development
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


# --- FETCH REVIEWS DATA ---
reviews = []
avg_rating = 0.0
try:
    con = get_db()
    cur = con.cursor()

    # Detailed SQL to join reviews with bookings and customer information
    sql = """
        SELECT r.rating, r.comment, b.id as booking_id, b.service_type, b.pickup_date, c.full_name 
        FROM reviews r
        JOIN bookings b ON r.booking_id = b.id 
        JOIN customer_registration c ON r.customer_id = c.id 
        WHERE b.provider_id = %s 
        ORDER BY r.id DESC
    """
    cur.execute(sql, (pid,))
    reviews = cur.fetchall()

    # Calculate provider average
    if reviews:
        total_stars = sum(float(r['rating']) for r in reviews)
        avg_rating = round(total_stars / len(reviews), 1)

    con.close()
except Exception as e:
    error_msg = f"<div class='alert alert-danger'>Error loading feedback: {e}</div>"
else:
    error_msg = ""

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Customer Reviews | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* Sidebar Styling */
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        /* Main Content Adjustment */
        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}

        .rating-card {{ background: white; border-radius: 15px; padding: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
        .review-item {{ border-bottom: 1px solid #eee; transition: 0.2s; }}
        .review-item:last-child {{ border-bottom: none; }}
        .review-item:hover {{ background: #fafafa; }}
        .quote-icon {{ font-size: 1.5rem; color: #dee2e6; }}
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
        <a href="provider_orders.py?id={pid}"><i class="bi bi-list-task me-2"></i> Assigned Orders</a>
        <a href="provider_coordination.py?id={pid}" class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="nav-link"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" class="active"><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="provider_profile.py?id={pid}"><i class="bi bi-person-circle me-2"></i> My Profile</a>

        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="row mb-4 align-items-center">
        <div class="col-md-8">
            <h2 class="fw-bold m-0">Customer Feedback & Reviews</h2>
            <p class="text-muted">A detailed breakdown of testimonials from your clients.</p>
        </div>
        <div class="col-md-4 text-end">
            <div class="rating-card py-3 px-4 shadow-sm border-start border-warning border-5">
                <span class="text-muted small fw-bold text-uppercase">Provider Score</span>
                <h2 class="fw-bold mb-0 text-warning">{avg_rating} <i class="bi bi-star-fill fs-4"></i></h2>
                <small class="text-secondary">Based on {len(reviews)} reviews</small>
            </div>
        </div>
    </div>

    {error_msg}

    <div class="card border-0 shadow-sm rounded-4 overflow-hidden">
        <div class="card-header bg-white border-bottom py-3">
            <h5 class="fw-bold mb-0"><i class="bi bi-chat-square-quote me-2 text-primary"></i>Recent Testimonials</h5>
        </div>
        <div class="card-body p-0">
""")

if not reviews:
    print("""
            <div class="text-center py-5">
                <i class="bi bi-chat-left-dots display-1 text-light"></i>
                <p class="mt-3 text-muted">No reviews available yet. Feedback appears after orders are completed.</p>
            </div>
    """)

for row in reviews:
    # Logic to render stars based on numeric rating
    star_html = "".join(['<i class="bi bi-star-fill text-warning me-1"></i>' if i < int(row['rating'])
                         else '<i class="bi bi-star text-muted me-1"></i>' for i in range(5)])

    print(f"""
            <div class="p-4 review-item">
                <div class="row">
                    <div class="col-md-8">
                        <div class="mb-2">{star_html} <span class="ms-2 fw-bold text-dark">{row['rating']}/5.0</span></div>
                        <h6 class="fw-bold text-dark mb-1">{row['full_name']}</h6>
                        <p class="text-secondary mt-2 mb-0 lh-base" style="font-size: 0.95rem;">
                            <i class="bi bi-quote quote-icon me-1"></i>{row['comment']}<i class="bi bi-quote quote-icon ms-1"></i>
                        </p>
                    </div>
                    <div class="col-md-4 text-md-end mt-3 mt-md-0">
                        <div class="ps-md-4">
                            <div class="mb-2">
                                <span class="badge bg-primary-subtle text-primary rounded-pill px-3">
                                    <i class="bi bi-tools me-1"></i> {row['service_type']}
                                </span>
                            </div>
                            <div class="small text-muted mb-1">
                                <i class="bi bi-hash me-1"></i>Order: <strong>#BK-{row['booking_id']}</strong>
                            </div>
                            <div class="small text-muted">
                                <i class="bi bi-calendar-check me-1"></i>Date: {row['pickup_date']}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
    """)

print("""
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")