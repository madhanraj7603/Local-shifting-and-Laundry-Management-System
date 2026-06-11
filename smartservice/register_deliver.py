#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
# -*- coding: utf-8 -*-

import cgi, cgitb, pymysql, sys

# Enable error display
cgitb.enable()
sys.stdout.reconfigure(encoding='utf-8')

print("Content-Type: text/html; charset=utf-8\n")

form = cgi.FieldStorage()
import os

# ... (rest of your imports)

if "submit_reg" in form:
    try:
        con = pymysql.connect(host="localhost", user="root", password="", database="smartservice")
        cur = con.cursor()

        # --- File Upload Logic ---
        fileitem = form['id_file']
        filename = "no_file.png"  # Default if no file is uploaded

        if fileitem.filename:
            # Strip leading path from file name to avoid directory traversal attacks
            fn = os.path.basename(fileitem.filename)
            filename = fn
            # Save file to 'uploads' folder
            upload_path = os.path.join('uploads', fn)
            with open(upload_path, 'wb') as f:
                f.write(fileitem.file.read())

        # --- Extracting Data from Form ---
        # (Same as your previous code, adding the filename)
        name = form.getvalue("full_name")
        mobile = form.getvalue("mobile")
        email = form.getvalue("email")
        pwd = form.getvalue("password")
        city = form.getvalue("city")
        area = form.getvalue("area")
        state = form.getvalue("state")
        pin = form.getvalue("pincode")
        shift = form.getvalue("shift")
        v_type = form.getvalue("v_type")
        id_type = form.getvalue("id_type")
        e_name = form.getvalue("e_name")
        e_mobile = form.getvalue("e_mobile")
        e_rel = form.getvalue("e_rel")

        # --- SQL Query with id_proof_file ---
        sql = """INSERT INTO delivery_managers 
                 (full_name, mobile, email, password, assigned_city, assigned_area, 
                  state, pincode, work_shift, vehicle_type, id_proof_type, 
                  id_proof_file, emergency_name, emergency_mobile, emergency_relation) 
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

        cur.execute(sql, (name, mobile, email, pwd, city, area, state, pin,
                          shift, v_type, id_type, filename, e_name, e_mobile, e_rel))

        con.commit()
        con.close()

        print(
            "<script>alert('Delivery Manager Registered Successfully!'); window.location.href='login-delivery.html';</script>")
    except Exception as e:
        print(f"<div class='alert alert-danger'>Error: {str(e)}</div>")
# ---------------- HTML RENDERING ----------------
# NOTE: Ensure the 'action' below matches your actual filename (register-delivery.py)
print(f"""
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>Delivery Manager Registration</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet" />
    <style>
      body {{ background: #f4f6f9; }}
      .card {{ border-radius: 12px; }}
      .section-title {{ font-weight: 600; margin-top: 25px; margin-bottom: 10px; color: #0d6efd; }}
    </style>
  </head>
  <body>
<!-- ================= HEADER ================= -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container">
        <a class="navbar-brand fw-bold" href="#">🏠︎ Smart Services</a>
        <button
          class="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto">
            <li class="nav-item"><a class="nav-link" href="home.py">Home</a></li>
            <!-- Register Dropdown -->
        <li class="nav-item dropdown">
          <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
            Register
          </a>
          <ul class="dropdown-menu">
            <li><a class="dropdown-item" href="register_customer.py">Customer</a></li>
            <li><a class="dropdown-item" href="register_service.py">Service Provider</a></li>
            <li><a class="dropdown-item" href="register_deliver.py">Delivery Manager</a></li>
          </ul>
        </li>
           <!-- Login Dropdown -->
        <li class="nav-item dropdown">
          <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
            Login
          </a>
          <ul class="dropdown-menu">
            <li><a class="dropdown-item" href="login_Admin.py">Admin Login</a></li>
            <li><a class="dropdown-item" href="login-customer.html">Customer Login</a></li>
            <li><a class="dropdown-item" href="login-service.html">Service Provider Login</a></li>
            <li><a class="dropdown-item" href="login-delivery.html">Delivery Manager Login</a></li>
          </ul>
        </li>
          </ul>
        </div>
      </div>
    </nav>
    <div class="container my-5">
      <div class="card shadow">
        <div class="card-body p-4">
          <h3 class="text-center mb-3">🚚 Delivery Manager Registration</h3>

          <form action="register_deliver.py" method="post" enctype="multipart/form-data">

          <div class="section-title">1️⃣ Basic Profile Details</div>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Full Name</label>
              <input type="text" name="full_name" class="form-control" required />
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Mobile Number</label>
              <input type="tel" name="mobile" class="form-control" required />
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Email ID</label>
              <input type="email" name="email" class="form-control" required />
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Password</label>
              <input type="password" name="password" class="form-control" required />
            </div>
          </div>

          <div class="section-title">2️⃣ Work & Location Details</div>
          <div class="row">
            <div class="col-md-4 mb-3"><label>Assigned City</label><input type="text" name="city" class="form-control" required /></div>
            <div class="col-md-4 mb-3"><label>Assigned Area</label><input type="text" name="area" class="form-control" /></div>
            <div class="col-md-4 mb-3"><label>State</label><input type="text" name="state" class="form-control" /></div>
            <div class="col-md-4 mb-3"><label>Pincode</label><input type="text" name="pincode" class="form-control" /></div>
            <div class="col-md-4 mb-3">
              <label>Work Shift</label>
              <select name="shift" class="form-select">
                <option>Morning</option><option>Evening</option><option>Night</option>
              </select>
            </div>
            <div class="col-md-4 mb-3">
              <label>Vehicle Type</label>
              <select name="v_type" class="form-select">
                <option>Bike</option><option>Van</option><option>Truck</option>
              </select>
            </div>
          </div>

          <div class="section-title">3️⃣ Identity & Verification</div>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label>ID Proof Type</label>
              <select name="id_type" class="form-select">
                <option>Aadhaar</option><option>PAN</option><option>Driving License</option>
              </select>
            </div>
            <div class="col-md-6 mb-3"><label>Upload ID</label><input type="file" name="id_file" class="form-control" /></div>
          </div>

          <div class="section-title">4️⃣ Emergency Contact</div>
          <div class="row">
            <div class="col-md-4 mb-3"><label>Contact Name</label><input type="text" name="e_name" class="form-control" /></div>
            <div class="col-md-4 mb-3"><label>Mobile</label><input type="tel" name="e_mobile" class="form-control" /></div>
            <div class="col-md-4 mb-3"><label>Relationship</label><input type="text" name="e_rel" class="form-control" /></div>
          </div>

          <div class="text-center mt-4">
            <button type="submit" name="submit_reg" class="btn btn-primary px-5">Register</button>
          </div>

          </form>
        </div>
      </div>
    </div>
    <footer class="bg-primary text-white text-center p-3">© 2026 Smart Services</footer>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
  </body>
</html>
""")