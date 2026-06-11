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


message = ""

# --- UPDATE LOGIC ---
if form.getvalue("update_profile"):
    # Note: 'name' from the form is mapped to 'owner_name' in the DB
    owner_name = form.getvalue("name")
    email = form.getvalue("email")
    phone = form.getvalue("phone")
    address = form.getvalue("address")
    services = form.getvalue("services")
    new_pass = form.getvalue("password")

    try:
        con = get_db()
        cur = con.cursor()

        # SQL matches the 'service_providers' table and 'owner_name' column
        sql = """UPDATE service_providers 
                 SET owner_name=%s, email=%s, phone=%s, address=%s, service_type=%s 
                 WHERE id=%s"""
        cur.execute(sql, (owner_name, email, phone, address, services, pid))

        # Update password only if the field is not empty
        if new_pass and len(new_pass.strip()) > 0:
            cur.execute("UPDATE service_providers SET password=%s WHERE id=%s", (new_pass, pid))

        con.commit()
        con.close()
        message = """
            <div class='alert alert-success alert-dismissible fade show shadow-sm' role='alert'>
                <i class='bi bi-check-circle-fill me-2'></i> Profile updated successfully!
                <button type='button' class='btn-close' data-bs-dismiss='alert'></button>
            </div>"""
    except Exception as e:
        message = f"<div class='alert alert-danger shadow-sm'>Update Error: {e}</div>"

# --- FETCH CURRENT PROFILE ---
profile = {'owner_name': '', 'email': '', 'phone': '', 'address': '', 'service_type': ''}
try:
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM service_providers WHERE id=%s", (pid,))
    data = cur.fetchone()
    if data:
        profile = data
    con.close()
except Exception as e:
    message = f"<div class='alert alert-warning shadow-sm'>Database Fetch Error: {e}</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Profile Management | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; margin: 0; }}

        /* SIDEBAR - 16.66% FIXED WIDTH MATCH */
        .sidebar {{ 
            min-height: 100vh; background: #2c3e50; color: white; 
            position: fixed; width: 16.66%; z-index: 1000; 
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; transition: 0.3s; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .main-content {{ margin-left: 16.66%; padding: 40px; min-height: 100vh; }}

        .profile-card {{
            background: white; border-radius: 15px; border: none;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05); overflow: hidden;
        }}
        .profile-header {{
            background: linear-gradient(135deg, #2c3e50, #3498db);
            color: white; padding: 30px;
        }}
        .form-label {{ font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #7f8c8d; letter-spacing: 0.5px; }}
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
        <a href="provider_coordination.py?id={pid}" class="nav-link"><i class="bi bi-truck"></i> Delivery Coordination</a>
        <a href="provider_earnings.py?id={pid}" class="nav-link"><i class="bi bi-currency-rupee"></i> Earnings / Payments</a>
        <a href="provider_reviews.py?id={pid}" class="nav-link"><i class="bi bi-star"></i> Ratings & Reviews</a>
        <a href="service_history.py?id={pid}" class="nav-link"><i class="bi bi-clock-history"></i> Service History</a>
        <a href="#" class="active"><i class="bi bi-person-gear me-2"></i> My Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    <div class="container-fluid">
        <h2 class="fw-bold mb-4">Account Settings</h2>

        {message}

        <div class="profile-card">
            <div class="profile-header d-flex align-items-center">
                <div class="bg-white rounded-circle d-flex align-items-center justify-content-center me-4" style="width: 70px; height: 70px;">
                    <i class="bi bi-building fs-2 text-primary"></i>
                </div>
                <div>
                    <h3 class="fw-bold mb-0">{profile.get('owner_name') or 'Service Provider'}</h3>
                    <p class="mb-0 opacity-75">ID: #PRV-00{pid}</p>
                </div>
            </div>

            <div class="p-4">
                <form method="post">
                    <div class="row g-4">
                        <div class="col-md-6">
                            <label class="form-label">Business / Owner Name</label>
                            <input type="text" name="name" class="form-control" value="{profile.get('owner_name') or ''}" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label">Email Address</label>
                            <input type="email" name="email" class="form-control" value="{profile.get('email') or ''}" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label">Phone Number</label>
                            <input type="text" name="phone" class="form-control" value="{profile.get('phone') or ''}" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label">Service Category</label>
                            <select name="services" class="form-select">
                                <option value="Laundry" {"selected" if profile.get('service_type') == "Laundry" else ""}>Laundry</option>
                                <option value="Appliance Repair" {"selected" if profile.get('service_type') == "Appliance Repair" else ""}>Appliance Repair</option>
                                <option value="Cleaning" {"selected" if profile.get('service_type') == "Cleaning" else ""}>Cleaning</option>
                            </select>
                        </div>
                        <div class="col-12">
                            <label class="form-label">Business Address</label>
                            <textarea name="address" class="form-control" rows="3">{profile.get('address') or ''}</textarea>
                        </div>

                        <div class="col-md-6">
                            <label class="form-label">New Password</label>
                            <input type="password" name="password" class="form-control" placeholder="Leave blank to keep current">
                        </div>

                        <div class="col-12 mt-4">
                            <button type="submit" name="update_profile" value="1" class="btn btn-primary px-5 fw-bold shadow-sm">
                                Save Profile Changes
                            </button>
                        </div>
                    </div>
                </form>
            </div>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")