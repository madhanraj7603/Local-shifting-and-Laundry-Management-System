#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
booking_id = form.getvalue("booking_id")
customer_id = form.getvalue("id")


def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""

if form.getvalue("submit_review"):
    rating = form.getvalue("rating")
    comment = form.getvalue("comment")

    try:
        con = get_db()
        cur = con.cursor()
        # Save to reviews table
        cur.execute("""
            INSERT INTO reviews (booking_id, customer_id, rating, comment) 
            VALUES (%s, %s, %s, %s)
        """, (booking_id, customer_id, rating, comment))

        # Log Notification for Admin if rating is low
        if int(rating) <= 2:
            cur.execute("INSERT INTO notifications (type, message) VALUES (%s, %s)",
                        ('Booking', f"Low Rating Alert! Booking #{booking_id} received {rating} stars."))

        con.commit()
        con.close()
        print(
            f"<script>alert('Thank you for your feedback!'); window.location.href='customer_dashboard.py?id={customer_id}';</script>")
    except Exception as e:
        message = f"<div class='alert alert-danger'>Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Rate Service | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        .star-rating {{ font-size: 2rem; color: #ddd; cursor: pointer; }}
        .star-rating i:hover, .star-rating i.active {{ color: #ffc107; }}
    </style>
</head>
<body class="bg-light">
<div class="container py-5">
    <div class="card shadow-sm border-0 max-width-600 mx-auto p-4">
        <h3 class="fw-bold">How was your service?</h3>
        <p class="text-muted">Booking #BK-{booking_id}</p>
        {message}
        <form method="POST">
            <input type="hidden" name="booking_id" value="{booking_id}">
            <input type="hidden" name="id" value="{customer_id}">

            <div class="mb-3">
                <label class="form-label">Rating</label>
                <select name="rating" class="form-select" required>
                    <option value="5">5 Stars - Excellent</option>
                    <option value="4">4 Stars - Good</option>
                    <option value="3">3 Stars - Average</option>
                    <option value="2">2 Stars - Poor</option>
                    <option value="1">1 Star - Terrible</option>
                </select>
            </div>

            <div class="mb-3">
                <label class="form-label">Your Review</label>
                <textarea name="comment" class="form-control" rows="4" placeholder="Share your experience..." required></textarea>
            </div>

            <button type="submit" name="submit_review" value="1" class="btn btn-primary w-100">Submit Review</button>
        </form>
    </div>
</div>
</body>
</html>
""")