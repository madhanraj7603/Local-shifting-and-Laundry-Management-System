#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
customer_id = form.getvalue("id") or 1

# --- DATABASE LOGIC ---
if form.getvalue("confirm_booking"):
    service_type = form.getvalue("service_type")
    p_date = form.getvalue("p_date")
    p_time = form.getvalue("p_time")
    amount = form.getvalue("est_price")

    if service_type == "Laundry":
        pickup_addr = form.getvalue("l_address")
        delivery_addr = "N/A"
        details = f"Clothes: {form.getvalue('clothes_count')}"
        extras = form.getvalue("instructions")
    else:
        pickup_addr = form.getvalue("s_from")
        delivery_addr = form.getvalue("s_to")
        details = f"House: {form.getvalue('house_type')}"
        extras = ", ".join(form.getlist("extras")) if form.getlist("extras") else "None"

    try:
        con = pymysql.connect(host="localhost", user="root", password="", database="smartservice")
        cur = con.cursor()
        sql = """INSERT INTO bookings (customer_id, service_type, pickup_address, delivery_address, 
                 pickup_date, pickup_time, items_detail, extra_services, amount, status) 
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'New Request')"""
        cur.execute(sql,
                    (customer_id, service_type, pickup_addr, delivery_addr, p_date, p_time, details, extras, amount))
        con.commit()
        print(
            f"<script>alert('Booking Successful!'); window.location.href='customer_dashboard.py?id={customer_id}';</script>")
    except Exception as e:
        print(f"<div class='alert alert-danger'>Error: {e}</div>")

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Book Service | ServiceEase</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        body {{ background-color: #f4f7f6; font-family: 'Segoe UI', sans-serif; }}
        .sidebar {{ min-height: 100vh; background: #2c3e50; color: white; }}
        .sidebar a {{ color: #bdc3c7; text-decoration: none; padding: 12px 20px; display: block; }}
        .sidebar a:hover, .sidebar a.active {{ background: #34495e; color: white; border-left: 4px solid #3498db; }}

        .booking-card {{ 
            background: white; border-radius: 20px; overflow: hidden; 
            box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: none;
        }}
        .header-section {{ background: #0d6efd; color: white; padding: 25px; text-align: center; }}
        .form-body {{ padding: 30px; }}
        .service-tile {{ 
            border: 2px solid #f0f0f0; border-radius: 15px; padding: 15px; 
            cursor: pointer; transition: 0.3s; text-align: center; 
        }}
        .service-tile:hover {{ border-color: #0d6efd; background: #f8fbff; }}
        .service-tile.active {{ border-color: #0d6efd; background: #e7f1ff; }}
        .service-tile i {{ font-size: 2rem; display: block; margin-bottom: 5px; }}
        .section-label {{ font-weight: 700; font-size: 0.8rem; text-transform: uppercase; color: #6c757d; letter-spacing: 1px; margin-bottom: 15px; }}
        .price-box {{ background: #f8f9fa; border-radius: 12px; padding: 15px; border: 1px dashed #dee2e6; }}
    </style>
</head>
<body>

<div class="container-fluid">
    <div class="row">
        <div class="col-md-2 p-0 sidebar shadow">
            <div class="p-3 text-center border-bottom border-secondary">
                <h4 class="fw-bold text-info">ServiceEase</h4>
                <p class="small text-muted mb-0">Customer Portal</p>
            </div>
            <nav class="mt-3">
                <a href="customer_dashboard.py?id={customer_id}"><i class="bi bi-speedometer2 me-2"></i> Dashboard</a>
                <a href="#" class="active"><i class="bi bi-plus-circle me-2"></i> Book Service</a>
                <a href="track_order.py?id={customer_id}"><i class="bi bi-truck me-2"></i> Track Order</a>
                <a href="booking_history.py?id={customer_id}"><i class="bi bi-clock-history me-2"></i> History</a>
                <a href="profile.py?id={customer_id}"><i class="bi bi-person-circle me-2"></i> My Profile</a>
                <hr class="mx-3 text-secondary">
                <a href="home.py" class="text-danger"><i class="bi bi-box-arrow-right me-2"></i> Logout</a>
            </nav>
        </div>

        <div class="col-md-10 p-4">
            <div class="booking-card mx-auto" style="max-width: 900px;">
                <div class="header-section">
                    <h3 class="fw-bold mb-1">New Service Booking</h3>
                    <p class="mb-0 opacity-75 small">Fill in the details below to request a service.</p>
                </div>

                <div class="form-body">
                    <form method="post" id="bookingForm">
                        <input type="hidden" name="service_type" id="service_type" value="Laundry">
                        <input type="hidden" name="est_price" id="est_price_input" value="0">

                        <div class="section-label">Step 1: Select Your Service</div>
                        <div class="row g-3 mb-4">
                            <div class="col-md-6">
                                <div class="service-tile active" id="tile_laundry" onclick="switchService('Laundry')">
                                    <i class="bi bi-water text-primary"></i>
                                    <h6 class="fw-bold mb-1">Laundry Service</h6>
                                    <small class="text-muted">Wash, Fold, and Dry Cleaning</small>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="service-tile" id="tile_shifting" onclick="switchService('Shifting')">
                                    <i class="bi bi-truck text-success"></i>
                                    <h6 class="fw-bold mb-1">House Shifting</h6>
                                    <small class="text-muted">Safe Packing and Relocation</small>
                                </div>
                            </div>
                        </div>

                        <div class="section-label">Step 2: Service Details</div>

                        <div class="row g-3 mb-3">
                            <div class="col-md-6">
                                <label class="form-label fw-bold small text-secondary">Pickup Date</label>
                                <input type="date" name="p_date" class="form-control" required>
                            </div>
                            <div class="col-md-6">
                                <label class="form-label fw-bold small text-secondary">Pickup Time</label>
                                <input type="time" name="p_time" class="form-control" required>
                            </div>
                        </div>

                        <div id="laundry_ui">
                            <div class="mb-3">
                                <label class="form-label fw-bold small text-secondary">Pickup Address</label>
                                <textarea name="l_address" class="form-control" rows="2" placeholder="Where should we pick up your clothes?"></textarea>
                            </div>
                            <div class="row g-3">
                                <div class="col-md-6">
                                    <label class="form-label fw-bold small text-secondary">No. of Clothes</label>
                                    <input type="number" name="clothes_count" id="clothes_count" class="form-control" value="5" oninput="calcPrice()">
                                </div>
                                <div class="col-md-6">
                                    <label class="form-label fw-bold small text-secondary">Instructions</label>
                                    <input type="text" name="instructions" class="form-control" placeholder="E.g. Use mild soap">
                                </div>
                            </div>
                        </div>

                        <div id="shifting_ui" style="display:none;">
                            <div class="mb-3">
                                <label class="form-label fw-bold small text-secondary">From (Current Address)</label>
                                <input type="text" name="s_from" class="form-control" placeholder="Moving from...">
                            </div>
                            <div class="mb-3">
                                <label class="form-label fw-bold small text-secondary">To (Destination Address)</label>
                                <input type="text" name="s_to" class="form-control" placeholder="Moving to...">
                            </div>
                            <div class="row g-3">
                                <div class="col-md-6">
                                    <label class="form-label fw-bold small text-secondary">House Type</label>
                                    <select name="house_type" id="house_type" class="form-select" onchange="calcPrice()">
                                        <option value="1BHK">1 BHK</option>
                                        <option value="2BHK">2 BHK</option>
                                        <option value="3BHK">3 BHK</option>
                                    </select>
                                </div>
                                <div class="col-md-6 pt-4">
                                     <div class="form-check form-check-inline">
                                        <input class="form-check-input" type="checkbox" name="extras" value="Packing" onchange="calcPrice()"> <label class="small">Packing</label>
                                    </div>
                                    <div class="form-check form-check-inline">
                                        <input class="form-check-input" type="checkbox" name="extras" value="Unpacking" onchange="calcPrice()"> <label class="small">Unpacking</label>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div class="price-box mt-4 d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="text-muted mb-0">Estimated Total</h6>
                                <small class="text-secondary">Payable after service</small>
                            </div>
                            <div class="text-end">
                                <span class="h3 fw-bold text-primary mb-0">₹<span id="display_price">0</span></span>
                            </div>
                        </div>

                        <div class="row mt-4">
                            <div class="col-6">
                                <a href="customer_dashboard.py?id={customer_id}" class="btn btn-light w-100">Cancel</a>
                            </div>
                            <div class="col-6">
                                <button type="submit" name="confirm_booking" value="1" class="btn btn-primary w-100 shadow">Confirm Order</button>
                            </div>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
function switchService(type) {{
    document.getElementById('service_type').value = type;
    document.getElementById('laundry_ui').style.display = (type === 'Laundry') ? 'block' : 'none';
    document.getElementById('shifting_ui').style.display = (type === 'Shifting') ? 'block' : 'none';

    document.getElementById('tile_laundry').classList.toggle('active', type === 'Laundry');
    document.getElementById('tile_shifting').classList.toggle('active', type === 'Shifting');
    calcPrice();
}}

function calcPrice() {{
    let type = document.getElementById('service_type').value;
    let total = 0;

    if(type === 'Laundry') {{
        let count = document.getElementById('clothes_count').value || 0;
        total = count * 40; 
    }} else {{
        let house = document.getElementById('house_type').value;
        if(house === '1BHK') total = 4500;
        else if(house === '2BHK') total = 8000;
        else total = 12000;

        let extras = document.querySelectorAll('input[name=\"extras\"]:checked');
        total += (extras.length * 1200);
    }}

    document.getElementById('display_price').innerText = total;
    document.getElementById('est_price_input').value = total;
}}
calcPrice();
</script>

</body>
</html>
""")