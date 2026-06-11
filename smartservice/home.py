#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi,cgitb,pymysql
import sys
sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()
form = cgi.FieldStorage()
con=pymysql.connect(host="localhost",user="root",password="",database="smartservice")
cur = con.cursor()
print("""
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>Smart Services | Laundry & House Shifting</title>

    <!-- Bootstrap -->
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css"
      rel="stylesheet"
    />

    <!-- Icons -->
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css"
      rel="stylesheet"
    />

    <!-- Custom CSS -->
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <!-- Navbar -->
   <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
  <div class="container">
    <a class="navbar-brand fw-bold" href="#">🏠︎ Smart Services</a>
    <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNavbar">
      <span class="navbar-toggler-icon"></span>
    </button>

    <div class="collapse navbar-collapse" id="mainNavbar">
      <ul class="navbar-nav ms-auto">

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
            <li><a class="dropdown-item" href="customer_login.py">Customer Login</a></li>
            <li><a class="dropdown-item" href="provider_login.py">Service Provider Login</a></li>
            <li><a class="dropdown-item" href="delivery_login.py">Delivery Manager Login</a></li>
          </ul>
        </li>
      </ul>
    </div>
  </div>
</nav>
    
    <!--  Hero Section -->
    <section class="hero text-white text-left">
      <div class="container">
        <h1 class="fw-bold">Laundry & House Shifting Made Easy</h1>
        <p>Doorstep Pickup • Professional Handling • Affordable Pricing</p>
      </div>
    </section>

    <!--  Services -->
    <section class="container my-5">
      <div class="row g-4">
        <!-- Laundry -->
        <div class="col-md-6">
          <div class="card service-card">
            <img src="laundry.jpg" class="card-img-top" />
            <div class="card-body">
              <h4>🧺 Laundry Services</h4>
              <ul>
                <li>Washing & Ironing</li>
                <li>Dry Cleaning</li>
                <li>Express Same Day Service</li>
                <li>Doorstep Pickup & Delivery</li>
              </ul>
              <button class="btn btn-primary">View Laundry Plans</button>
            </div>
          </div>
        </div>

        <!-- House Shifting -->
        <div class="col-md-6">
          <div class="card service-card">
            <img src="House shifting.jpg" class="card-img-top" />
            <div class="card-body">
              <h4>🚚 House Shifting Services</h4>
              <ul>
                <li>Packing & Unpacking</li>
                <li>Safe Transportation</li>
                <li>Local & Long Distance</li>
                <li>Experienced Moving Staff</li>
              </ul>
              <button class="btn btn-success">Get Shifting Quote</button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!--  How It Works -->
    <section class="bg-light py-5">
      <div class="container text-center">
        <h3 class="mb-4">How It Works</h3>
        <div class="row">
          <div class="col-md-3">📝 Register</div>
          <div class="col-md-3">📦 Schedule Service</div>
          <div class="col-md-3">🛠 We Handle It</div>
          <div class="col-md-3">🏠 Delivered Safely</div>
        </div>
      </div>
    </section>

    <!--  Footer -->
    <footer class="bg-primary text-white text-center p-3">
      © 2026 Smart Services | support@smartservices.com
    </footer>

    <!--  Login Modal -->
    <div class="modal fade" id="loginModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-primary text-white">
            <h5>Login</h5>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <input type="email" class="form-control mb-3" placeholder="Email" />
            <input
              type="password"
              class="form-control mb-3"
              placeholder="Password"
            />
            <button class="btn btn-primary w-100">Login</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 🔹 Register Modal -->
    <div class="modal fade" id="registerModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-success text-white">
            <h5>Register</h5>
            <button class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <input
              type="text"
              class="form-control mb-2"
              placeholder="Full Name"
            />
            <input type="email" class="form-control mb-2" placeholder="Email" />
            <input
              type="password"
              class="form-control mb-2"
              placeholder="Password"
            />
            <button class="btn btn-success w-100">Register</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Bootstrap JS -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>

    <!-- Custom JS -->
    <script src="script.js"></script>
  </body>
</html>

""")