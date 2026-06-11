#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys, os

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
dm_id = form.getvalue("id") or 3  # Default to 3 based on your SQL dump


# --- DATABASE CONNECTION ---
def get_db():
    return pymysql.connect(
        host="localhost", user="root", password="", database="smartservice",
        cursorclass=pymysql.cursors.DictCursor
    )


message = ""

# --- ACTION: UPDATE PROFILE DETAILS (Matching provider_profile logic) ---
if form.getvalue("update_profile"):
    full_name = form.getvalue("full_name")
    mobile = form.getvalue("mobile")
    assigned_area = form.getvalue("assigned_area")
    new_pass = form.getvalue("password")

    try:
        con = get_db()
        cur = con.cursor()

        # Base SQL for updating profile
        sql = """UPDATE delivery_managers 
                 SET full_name=%s, mobile=%s, assigned_area=%s 
                 WHERE id=%s"""
        params = (full_name, mobile, assigned_area, dm_id)

        # Include password update if provided
        if new_pass and new_pass.strip():
            sql = """UPDATE delivery_managers 
                     SET full_name=%s, mobile=%s, assigned_area=%s, password=%s 
                     WHERE id=%s"""
            params = (full_name, mobile, assigned_area, new_pass, dm_id)

        cur.execute(sql, params)
        con.commit()
        con.close()
        message = """<div class='alert alert-success shadow-sm border-0 mb-4'>
                        <i class='bi bi-check-circle-fill me-2'></i>Profile updated successfully!
                    </div>"""
    except Exception as e:
        message = f"<div class='alert alert-danger shadow-sm border-0 mb-4'>Error: {e}</div>"

# --- FETCH PROFILE DATA ---
try:
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM delivery_managers WHERE id=%s", (dm_id,))
    profile = cur.fetchone()
    con.close()
except Exception as e:
    print(f"Database Error: {e}")
    sys.exit()

if not profile:
    print("<div class='alert alert-warning'>Delivery Manager profile not found.</div>")
    sys.exit()

# Setup display values
name_val = profile.get('full_name', '')
email_val = profile.get('email', '')
mobile_val = profile.get('mobile', '')
area_val = profile.get('assigned_area', '')

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Manage Profile | Delivery Manager</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        
       .sidebar {{
            min-height: 100vh; background: #2c3e50; color: white;
            position: fixed; width: 250px; z-index: 1000;
        }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .main-content {{ margin-left: 16.66%; padding: 40px; }}
        .profile-header {{ 
            background: linear-gradient(135deg, #0d6efd, #004fb1); 
            color: white; padding: 40px; border-radius: 15px; margin-bottom: 30px;
        }}
        .profile-card {{ 
            background: white; border-radius: 15px; border: none; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.08); 
        }}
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
        <a href="dm_earnings.py?id={dm_id}"><i class="bi bi-wallet2 me-2"></i> Earnings</a>
        <a href="dm_history.py?id={dm_id}"><i class="bi bi-clock-history me-2"></i> History</a>
        <a href="dm_profile.py?id={dm_id}" class="active"><i class="bi bi-person-gear me-2"></i> Profile</a>
        <hr class="mx-3 text-secondary">
        <a href="home.py" class="text-danger"><i class="bi bi-power me-2"></i> Logout</a>
    </nav>
</div>

<div class="main-content">
    {message}

    <div class="profile-header shadow-sm">
        <div class="d-flex align-items-center">
            <div class="bg-white rounded-circle p-3 text-primary me-4">
                <i class="bi bi-person-badge" style="font-size: 3rem;"></i>
            </div>
            <div>
                <h2 class="fw-bold m-0">{name_val}</h2>
                <p class="text-white-50 m-0"><i class="bi bi-geo-alt-fill me-1"></i> {profile.get('pincode', '')} | Assigned Manager</p>
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-lg-8">
            <div class="card profile-card p-4 p-md-5">
                <h4 class="fw-bold mb-4 border-bottom pb-3"><i class="bi bi-pencil-square me-2"></i>Edit Profile Information</h4>

                <form method="POST">
                    <input type="hidden" name="id" value="{dm_id}">
                    <div class="row g-4">
                        <div class="col-md-6">
                            <label class="form-label small fw-bold">Full Name</label>
                            <input type="text" name="full_name" class="form-control py-2" value="{name_val}" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label small fw-bold">Email (Read Only)</label>
                            <input type="email" class="form-control bg-light py-2" value="{email_val}" readonly>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label small fw-bold">Mobile Number</label>
                            <input type="text" name="mobile" class="form-control py-2" value="{mobile_val}" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label small fw-bold">New Password</label>
                            <input type="password" name="password" class="form-control py-2" placeholder="Leave blank to keep current">
                        </div>
                        <div class="col-12">
                            <label class="form-label small fw-bold">Assigned Area / Address</label>
                            <textarea name="assigned_area" class="form-control" rows="3" required>{area_val}</textarea>
                        </div>
                        <div class="col-12 mt-4">
                            <button type="submit" name="update_profile" value="1" class="btn btn-primary px-5 py-2 fw-bold shadow-sm">
                                Save All Changes
                            </button>
                        </div>
                    </div>
                </form>
            </div>
        </div>

        <div class="col-lg-4 mt-4 mt-lg-0">
            <div class="card profile-card p-4 text-center">
                <h5 class="fw-bold mb-3">Pincode Status</h5>
                <div class="p-3 bg-light rounded-3 mb-3">
                    <h2 class="fw-bold text-primary m-0">{profile.get('pincode', '')}</h2>
                    <small class="text-muted">Primary Zone</small>
                </div>
                <p class="small text-muted mb-0">Your profile is visible to service providers and customers within this specific area code.</p>
            </div>
        </div>
    </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")