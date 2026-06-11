#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()

# --- FIX FOR OPERATIONAL ERROR 4078 ---
# Ensure customer_id and booking_id are single values, not lists
cust_raw = form.getvalue("id")
customer_id = cust_raw[0] if isinstance(cust_raw, list) else (cust_raw or 1)

bid_raw = form.getvalue("bid")
booking_id = bid_raw[0] if isinstance(bid_raw, list) else bid_raw

# --- DATABASE CONNECTION ---
con = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="smartservice",
    cursorclass=pymysql.cursors.DictCursor
)
cur = con.cursor()

message = ""

# 1. Handle Submission
if form.getvalue("submit_review"):
    rating = form.getvalue("rating")
    comment = form.getvalue("comment")

    try:
        # Using parameterized query to prevent SQL injection and data type errors
        cur.execute("INSERT INTO reviews (booking_id, customer_id, rating, comment) VALUES (%s, %s, %s, %s)",
                    (booking_id, customer_id, rating, comment))
        con.commit()
        print(f"<script>alert('Thank you for your feedback!'); window.location.href='customer_dashboard.py?id={customer_id}';</script>")
    except Exception as e:
        message = f"<div class='alert alert-danger'>Error saving review: {e}</div>"

# 2. Fetch Booking Details
order = None
if booking_id:
    # This query failed previously because booking_id was passed as a list
    cur.execute("SELECT * FROM bookings WHERE id=%s", (booking_id,))
    order = cur.fetchone()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Rate Your Service | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background: #f0f2f5; font-family: 'Segoe UI', sans-serif; }}
        .review-card {{ max-width: 600px; margin: 60px auto; background: white; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.1); padding: 40px; }}

        /* Star Rating System */
        .star-rating {{ 
            display: flex; flex-direction: row-reverse; justify-content: center; gap: 10px; margin-bottom: 20px;
        }}
        .star-rating input {{ display: none; }}
        .star-rating label {{ 
            font-size: 3rem; color: #ddd; cursor: pointer; transition: 0.2s; 
        }}
        .star-rating label:hover,
        .star-rating label:hover ~ label,
        .star-rating input:checked ~ label {{ color: #ffc107; }}

        .service-info {{ background: #f8f9fa; border-radius: 12px; padding: 15px; margin-bottom: 25px; border-left: 5px solid #0d6efd; }}
    </style>
</head>
<body>

<div class="container">
    <div class="review-card">
        <div class="text-center mb-4">
            <h2 class="fw-bold">Rate Your Service</h2>
            <p class="text-muted">How was your experience with Order #SRV-{booking_id}?</p>
        </div>

        {message}

        {f'''
        <div class="service-info">
            <h6 class="mb-1 fw-bold">{order['service_type']} Service</h6>
            <p class="mb-0 small text-muted">Service Date: {order['pickup_date']}</p>
        </div>
        ''' if order else ""}

        <form method="post">
            <input type="hidden" name="bid" value="{booking_id}">
            <input type="hidden" name="id" value="{customer_id}">

            <div class="star-rating">
                <input type="radio" id="star5" name="rating" value="5" required/><label for="star5" class="bi bi-star-fill"></label>
                <input type="radio" id="star4" name="rating" value="4" /><label for="star4" class="bi bi-star-fill"></label>
                <input type="radio" id="star3" name="rating" value="3" /><label for="star3" class="bi bi-star-fill"></label>
                <input type="radio" id="star2" name="rating" value="2" /><label for="star2" class="bi bi-star-fill"></label>
                <input type="radio" id="star1" name="rating" value="1" /><label for="star1" class="bi bi-star-fill"></label>
            </div>

            <div class="mb-4">
                <label class="form-label fw-bold">Write a Review</label>
                <textarea name="comment" class="form-control" rows="4" placeholder="Share your feedback with us..." required></textarea>
            </div>

            <button type="submit" name="submit_review" value="1" class="btn btn-primary btn-lg w-100 shadow">Submit Review</button>
            <a href="customer_dashboard.py?id={customer_id}" class="btn btn-link w-100 mt-2 text-decoration-none text-muted">Maybe Later</a>
        </form>
    </div>
</div>

</body>
</html>
""")
con.close()