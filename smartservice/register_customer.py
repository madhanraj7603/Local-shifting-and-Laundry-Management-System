#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
# -*- coding: utf-8 -*-

import cgi, cgitb, pymysql, sys

# Enable error display
cgitb.enable()

# UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

print("Content-Type: text/html; charset=utf-8\n")

form = cgi.FieldStorage()

# ---------------- DATABASE CONNECTION ----------------
con = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="smartservice"
)
cur = con.cursor()

msg = ""

# -FORM SUBMIT & INSERT -
if form.getvalue("register"):
    fullname = form.getvalue("fullname")
    mobile = form.getvalue("mobile")
    email = form.getvalue("email")
    password = form.getvalue("password")
    house = form.getvalue("house")
    street = form.getvalue("street")
    city = form.getvalue("city")
    state = form.getvalue("state")
    pincode = form.getvalue("pincode")

    sql = """
    INSERT INTO customer_registration
    (full_name, mobile_number, email, password,
     house_flat, street_area, city, state, pincode)
    VALUES ('%s','%s','%s','%s','%s','%s','%s','%s','%s')
    """%(
        fullname, mobile, email, password,
        house, street, city, state, pincode
    )
    cur.execute(sql)

    con.commit()
    print("""
    <script>
    alert("Registered Successfully");
    # Example: Add this inside your registration script after a successful INSERT
    cur.execute("INSERT INTO notifications (type, message) VALUES (%s, %s)", 
            ('Customer', f"New Customer registered: {full_name}"))
    </script>
    """)

    msg = "<div class='alert alert-success text-center'>✅ Registered Successfully</div>"


# ---------------- HTML OUTPUT ----------------
print("""
<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Customer Registration | Laundry & House Shifting</title>

<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">

<style>
body {{
  background-color: #f5f7fa;
}}
.register-card {{
  border-radius: 10px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
}}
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
  <div class="row justify-content-center">
    <div class="col-md-7 col-lg-6">
""")
print(f"""
      {msg}
""")
print("""
      <div class="card register-card p-4">
        <h3 class="text-center mb-4">Customer Registration</h3>

        <form method="post">

          <div class="mb-3">
            <label class="form-label">Full Name</label>
            <input type="text" name="fullname" class="form-control" required>
          </div>

          <div class="mb-3">
            <label class="form-label">Mobile Number</label>
            <input type="tel" name="mobile" class="form-control" required>
          </div>

          <div class="mb-3">
            <label class="form-label">Email ID (Optional)</label>
            <input type="email" name="email" class="form-control">
          </div>

          <div class="mb-3">
            <label class="form-label">Password</label>
            <input type="password" name="password" class="form-control" required>
          </div>

          <hr>
          <h5>Address Details</h5>

          <div class="mb-3">
            <label class="form-label">House / Flat No</label>
            <input type="text" name="house" class="form-control" required>
          </div>

          <div class="mb-3">
            <label class="form-label">Street / Area</label>
            <input type="text" name="street" class="form-control" required>
          </div>

          <div class="mb-3">
            <label class="form-label">City</label>
            <input type="text" name="city" class="form-control" required>
          </div>

          <div class="mb-3">
            <label class="form-label">State</label>
            <input type="text" name="state" class="form-control" required>
          </div>

          <div class="mb-4">
            <label class="form-label">Pincode</label>
            <input type="number" name="pincode" class="form-control" required>
          </div>

          <div class="d-grid">
            <input type="submit" name="register" class="btn btn-primary btn-lg" value="Register">
          </div>

        </form>
      </div>
    </div>
  </div>
</div>

<footer class="bg-primary text-white text-center p-3">
  © 2026 Smart Services
</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>

</body>
</html>
""")
