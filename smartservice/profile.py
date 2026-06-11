#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
customer_id = form.getvalue("id") or 1


# --- DATABASE CONNECTION ---
def get_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""

# --- UPDATE LOGIC ---
if form.getvalue("update_profile"):
    name = form.getvalue("full_name")
    password = form.getvalue("password")
    mobile = form.getvalue("mobile")
    # Address is usually stored in parts in your DB
    h_flat = form.getvalue("h_flat")
    city = form.getvalue("city")
    pincode = form.getvalue("pincode")

    try:
        con = get_db()
        cur = con.cursor()
        sql = """UPDATE customer_registration 
                 SET full_name=%s, password=%s, mobile_number=%s, 
                     house_flat=%s, city=%s, pincode=%s 
                 WHERE id=%s"""
        cur.execute(sql, (name, password, mobile, h_flat, city, pincode, customer_id))
        con.commit()
        con.close()
        message = "<div class='alert alert-success shadow-sm'>Profile updated successfully!</div>"
    except Exception as e:
        message = f"<div class='alert alert-danger'>Update Error: {e}</div>"

# --- FETCH CURRENT DATA ---
try:
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM customer_registration WHERE id=%s", (customer_id,))
    user = cur.fetchone()
    con.close()
except Exception as e:
    print(f"Error: {e}")
    sys.exit()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>My Profile | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* Sidebar Styling - Matching Dashboard */
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; position: fixed; width: 16.66%; z-index: 1000; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        /* Main Content */
        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}

        .profile-card {{ 
            background: white; 
            border-radius: 15px; 
            border: none; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.08); 
            overflow: hidden;
        }}
        .profile-header {{
            background: linear-gradient(135deg, #2c3e50, #34495e);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .profile-img {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            border: 5px solid rgba(255,255,255,0.2);
            object-fit: cover;
            margin-bottom: 15px;
        }}
    </style>
</head>
<body>

<div class="sidebar shadow">
    <div class="p-3 text-center border-bottom border-secondary">
        <h4 class="fw-bold text-info">ServiceEase</h4>
        <p class="small text-muted mb-0">Customer Portal</p>
    </div>
    <nav class="mt-3">
        <a href="customer_dashboard.py?id={customer_id}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
        <a href="book_service.py?id={customer_id}"><i class="bi bi-plus-circle me-2"></i> Book Service</a>
        <a href="track_order.py?id={customer_id}"><i class="bi bi-truck me-2"></i> Track Order</a>
        <a href="booking_history.py?id={customer_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="profile.py?id={customer_id}" class="active"><i class="bi bi-person-circle me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="container-fluid">
        <h2 class="fw-bold mb-4">My Account Settings</h2>
        {message}

        <div class="profile-card">
            <div class="profile-header">
                <img src="https://ui-avatars.com/api/?name={user['full_name']}&size=128&background=0DCAF0&color=fff" class="profile-img">
                <h3 class="fw-bold m-0">{user['full_name']}</h3>
                <p class="opacity-75">{user['email']}</p>
            </div>

            <form method="post" class="p-5">
                <div class="row g-4">
                    <div class="col-md-6">
                        <label class="form-label fw-bold">Full Name</label>
                        <input type="text" name="full_name" class="form-control form-control-lg" value="{user['full_name']}">
                    </div>
                    <div class="col-md-6">
                        <label class="form-label fw-bold">Mobile Number</label>
                        <input type="text" name="mobile" class="form-control form-control-lg" value="{user.get('mobile_number', '')}">
                    </div>

                    <div class="col-md-4">
                        <label class="form-label fw-bold">House / Flat No.</label>
                        <input type="text" name="h_flat" class="form-control" value="{user.get('house_flat', '')}">
                    </div>
                    <div class="col-md-4">
                        <label class="form-label fw-bold">City</label>
                        <input type="text" name="city" class="form-control" value="{user.get('city', '')}">
                    </div>
                    <div class="col-md-4">
                        <label class="form-label fw-bold">Pincode</label>
                        <input type="text" name="pincode" class="form-control" value="{user.get('pincode', '')}">
                    </div>

                    <div class="col-md-6">
                        <label class="form-label fw-bold">Account Password</label>
                        <div class="input-group">
                            <span class="input-group-text"><i class="bi bi-lock"></i></span>
                            <input type="password" name="password" class="form-control" value="{user['password']}">
                        </div>
                    </div>

                    <div class="col-12 mt-5 border-top pt-4">
                        <button type="submit" name="update_profile" value="1" class="btn btn-primary btn-lg px-5 shadow">
                            Save Profile Changes
                        </button>
                    </div>
                </div>
            </form>
        </div>
    </div>
</div>

</body>
</html>
""")