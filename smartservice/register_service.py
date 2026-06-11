#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")

import cgi, cgitb, pymysql, sys, os

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

# Create upload directory if it doesn't exist
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Database Connection
try:
    con = pymysql.connect(host="localhost", user="root", password="", database="smartservice")
    cur = con.cursor()
except Exception as e:
    print(f"Database Connection Error: {e}")

form = cgi.FieldStorage()

if "register_btn" in form:
    # 1. Basic Details
    b_name = form.getvalue("b_name")
    o_name = form.getvalue("o_name")
    s_types = ", ".join(form.getlist("s_type"))
    mobile = form.getvalue("mobile")
    email = form.getvalue("email")
    pwd = form.getvalue("pwd")

    # 2. Location
    addr = form.getvalue("addr")
    city = form.getvalue("city")
    state = form.getvalue("state")
    pincode = form.getvalue("pincode")
    coverage = form.getvalue("coverage")

    # 3. Verification & File Uploads
    id_type = form.getvalue("id_type")
    reg_no = form.getvalue("reg_no")


    def handle_upload(field_name):
        if field_name in form:
            fileitem = form[field_name]
            if fileitem.filename:
                fn = os.path.basename(fileitem.filename)
                filepath = os.path.join(UPLOAD_DIR, fn)
                with open(filepath, 'wb') as f:
                    f.write(fileitem.file.read())
                return filepath
        return ""


    proof_path = handle_upload("id_proof_doc")
    license_path = handle_upload("license_doc")

    # 4. Capabilities
    avail_serv = ", ".join(form.getlist("avail_serv"))
    hours = form.getvalue("hours")
    max_orders = form.getvalue("max_orders") or 0
    staff = form.getvalue("staff") or 0
    vehicles = form.getvalue("vehicles")

    # 5. Bank
    billing = form.getvalue("billing")
    pay_modes = ", ".join(form.getlist("pay_mode"))
    bank_acc = form.getvalue("bank_acc")
    ifsc = form.getvalue("ifsc")

    try:
        sql = """INSERT INTO service_providers 
                 (business_name, owner_name, service_type, mobile, email, password, address, city, state, pincode, 
                  coverage_area, id_proof_type, reg_number, available_services, operating_hours, max_orders_day, 
                  staff_count, vehicles_available, billing_name, payment_modes, bank_account_no, ifsc_code, 
                  id_proof_file, license_file) 
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

        vals = (b_name, o_name, s_types, mobile, email, pwd, addr, city, state, pincode, coverage,
                id_type, reg_no, avail_serv, hours, max_orders, staff, vehicles, billing,
                pay_modes, bank_acc, ifsc, proof_path, license_path)

        cur.execute(sql, vals)
        con.commit()
        print("<script>alert('Successfully Registered!'); window.location.href='login-service.html';</script>")
    except Exception as e:
        print(f"<div class='alert alert-danger'>Error: {e}</div>")

# Render HTML
print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Service Provider Registration</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body {{ background: #f5f7fa; }}
    .section-title {{ font-weight: 600; color: #0d6efd; margin-top: 25px; border-bottom: 2px solid #dee2e6; padding-bottom: 5px; }}
    .card {{ border-radius: 12px; }}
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
  <div class="card shadow-lg p-4">
    <h3 class="text-center mb-4">🧾 Service Provider Registration</h3>

    <form action="register_service.py" method="post" enctype="multipart/form-data">

      <h5 class="section-title">1️⃣ Basic Business Details</h5>
      <div class="row g-3">
        <div class="col-md-6"><label>Business Name</label><input type="text" name="b_name" class="form-control" required></div>
        <div class="col-md-6"><label>Owner Name</label><input type="text" name="o_name" class="form-control" required></div>
        <div class="col-md-12">
          <label>Service Type</label><br>
          <div class="form-check form-check-inline">
            <input class="form-check-input" type="checkbox" name="s_type" value="Laundry"> Laundry
          </div>
          <div class="form-check form-check-inline">
            <input class="form-check-input" type="checkbox" name="s_type" value="Packers"> Packers & Movers
          </div>
        </div>
        <div class="col-md-6"><label>Mobile</label><input type="tel" name="mobile" class="form-control" required></div>
        <div class="col-md-6"><label>Email</label><input type="email" name="email" class="form-control"></div>
        <div class="col-md-6"><label>Password</label><input type="password" name="pwd" class="form-control" required></div>
      </div>

      <h5 class="section-title">2️⃣ Business Location Details</h5>
      <div class="row g-3">
        <div class="col-md-12"><label>Address</label><textarea name="addr" class="form-control" required></textarea></div>
        <div class="col-md-4"><label>City</label><input type="text" name="city" class="form-control" required></div>
        <div class="col-md-4"><label>State</label><input type="text" name="state" class="form-control" required></div>
        <div class="col-md-4"><label>Pincode</label><input type="text" name="pincode" class="form-control" required></div>
        <div class="col-md-12"><label>Coverage Area (KM)</label><input type="text" name="coverage" class="form-control"></div>
      </div>

      <h5 class="section-title">3️⃣ Business Verification & Documents</h5>
      <div class="row g-3">
        <div class="col-md-6">
          <label>ID Proof Type</label>
          <select name="id_type" class="form-select">
            <option>Aadhaar Card</option>
            <option>PAN Card</option>
            <option>GST Certificate</option>
          </select>
        </div>
        <div class="col-md-6"><label>Registration Number</label><input type="text" name="reg_no" class="form-control"></div>

        <div class="col-md-6">
            <label class="fw-bold">Upload ID Proof (PDF/Image)</label>
            <input type="file" name="id_proof_doc" class="form-control" accept=".jpg,.png,.pdf">
        </div>
        <div class="col-md-6">
            <label class="fw-bold">Upload License/Permit</label>
            <input type="file" name="license_doc" class="form-control" accept=".jpg,.png,.pdf">
        </div>
      </div>

      <h5 class="section-title">4️⃣ Service Capability Details</h5>
      <div class="row g-3">
        <div class="col-md-12">
            <label>Available Services</label><br>
            <input type="checkbox" name="avail_serv" value="Wash"> Wash & Fold &nbsp;
            <input type="checkbox" name="avail_serv" value="Dry Clean"> Dry Cleaning &nbsp;
            <input type="checkbox" name="avail_serv" value="House Shifting"> House Shifting
        </div>
        <div class="col-md-4"><label>Operating Hours</label><input type="text" name="hours" class="form-control" placeholder="e.g. 9AM - 9PM"></div>
        <div class="col-md-4"><label>Max Orders/Day</label><input type="number" name="max_orders" class="form-control"></div>
        <div class="col-md-4"><label>Total Staff</label><input type="number" name="staff" class="form-control"></div>
        <div class="col-md-12"><label>Vehicles Available (if any)</label><input type="text" name="vehicles" class="form-control"></div>
      </div>

      <h5 class="section-title">5️⃣ Bank Details</h5>
      <div class="row g-3">
        <div class="col-md-6"><label>Billing/Legal Name</label><input type="text" name="billing" class="form-control"></div>
        <div class="col-md-6">
            <label>Accepted Payment Modes</label><br>
            <input type="checkbox" name="pay_mode" value="Cash"> Cash &nbsp;
            <input type="checkbox" name="pay_mode" value="UPI"> UPI &nbsp;
            <input type="checkbox" name="pay_mode" value="Card"> Card
        </div>
        <div class="col-md-6"><label>Bank Account Number</label><input type="text" name="bank_acc" class="form-control"></div>
        <div class="col-md-6"><label>IFSC Code</label><input type="text" name="ifsc" class="form-control"></div>
      </div>

      <div class="text-center mt-5">
        <button type="submit" name="register_btn" class="btn btn-primary px-5 btn-lg">Register Business</button>
      </div>
    </form>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
""")