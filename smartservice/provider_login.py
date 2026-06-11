#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

# --- DATABASE CONNECTION ---
con = pymysql.connect(host="localhost", user="root", password="", database="smartservice",
                      cursorclass=pymysql.cursors.DictCursor)
cur = con.cursor()

form = cgi.FieldStorage()
email = form.getvalue("email")
password = form.getvalue("password")
message = ""

# --- LOGIN LOGIC ---
if form.getvalue("login"):
    cur.execute("SELECT id FROM service_providers WHERE email=%s AND password=%s", (email, password))
    user = cur.fetchone()
    if user:
        # Redirect to dashboard with the provider's ID
        print(f"<script>window.location.href='provider_dashboard.py?id={user['id']}';</script>")
    else:
        message = "<div class='alert alert-danger'>Invalid Email or Password!</div>"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Provider Login | Smart Service</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{
            background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
            height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Segoe UI', sans-serif;
        }}
        .login-card {{
            background: rgba(255, 255, 255, 0.95);
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            width: 100%;
            max-width: 400px;
        }}
        .btn-provider {{
            background: #203a43;
            color: white;
            border: none;
            transition: 0.3s;
        }}
        .btn-provider:hover {{
            background: #2c5364;
            color: white;
            transform: translateY(-2px);
        }}
        .logo-text {{
            color: #203a43;
            font-weight: 800;
            letter-spacing: 1px;
            text-align: center;
            margin-bottom: 30px;
        }}
    </style>
</head>
<body>

<div class="login-card">
    <h3 class="logo-text">SERVICE PARTNER</h3>

    {message}

    <form method="post">
        <div class="mb-3">
            <label class="form-label small fw-bold">Email Address</label>
            <input type="email" name="email" class="form-control" placeholder="name@company.com" required>
        </div>

        <div class="mb-3">
            <label class="form-label small fw-bold">Password</label>
            <input type="password" name="password" class="form-control" placeholder="••••••••" required>
        </div>

        <div class="d-grid gap-2 mt-4">
            <button type="submit" name="login" value="1" class="btn btn-provider py-2">Sign In</button>
        </div>
    </form>

    <div class="text-center mt-4">
        <a href="home.py" class="text-decoration-none small text-muted">← Back to Home</a>
    </div>
</div>

</body>
</html>
""")
con.close()