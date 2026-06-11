#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()

# Python Logic for Database Authentication
error_message = ""
if form.getvalue("login_btn"):
    email = form.getvalue("email")
    pwd = form.getvalue("password")

    try:
        # Database connection using your smartservice schema
        con = pymysql.connect(host="localhost", user="root", password="", database="smartservice",
                              cursorclass=pymysql.cursors.DictCursor)
        cur = con.cursor()

        # Querying the delivery_managers table specifically
        cur.execute("SELECT id FROM delivery_managers WHERE email=%s AND password=%s", (email, pwd))
        user = cur.fetchone()

        if user:
            # Successful login redirect to Delivery Manager Dashboard
            print(f"<script>window.location.href='delivery_dashboard.py?id={user['id']}';</script>")
        else:
            error_message = "Invalid Email or Password"
        con.close()
    except Exception as e:
        error_message = f"Database Error: {e}"

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Smart Service | Delivery Login</title>

<style>
  body{{
    margin:0;
    font-family: "Segoe UI", sans-serif;
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    /* Exact background gradient from customer_login.py */
    background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
  }}

  .login-card{{
    background:#fff;
    width:360px;
    padding:35px;
    border-radius:12px;
    box-shadow:0 10px 30px rgba(0,0,0,.3);
    text-align:center;
  }}

  .logo{{
    font-size:22px;
    font-weight:700;
    color:#2c5364;
    margin-bottom:5px;
  }}

  .sub{{
    font-size:14px;
    color:#777;
    margin-bottom:25px;
  }}

  input{{
    width:100%;
    padding:12px;
    margin:10px 0;
    border:1px solid #ccc;
    border-radius:6px;
    font-size:15px;
    box-sizing: border-box;
  }}

  button{{
    width:100%;
    padding:12px;
    border:none;
    border-radius:6px;
    background:#2c5364;
    color:#fff;
    font-size:16px;
    cursor:pointer;
    margin-top:10px;
  }}

  button:hover{{
    background:#1c3b4a;
  }}

  .error{{
    color:red;
    font-size:14px;
    margin-top:10px;
  }}

  .footer-link{{
    margin-top: 20px;
    font-size: 13px;
    color: #888;
  }}

  .footer-link a{{
    color: #2c5364;
    text-decoration: none;
    font-weight: 600;
  }}
</style>
</head>

<body>

<div class="login-card">
  <div class="logo">SMART SERVICE</div>
  <div class="sub">Delivery Manager Access</div>

  <form method="post">
    <input type="email" name="email" placeholder="Email Address" required>
    <input type="password" name="password" placeholder="Password" required>

    <button type="submit" name="login_btn" value="1">Login Securely</button>
  </form>

  <div class="error">{error_message}</div>

  <div class="footer-link">
    Need help? <a href="contact_admin.py">Contact Support</a>
  </div>
</div>

</body>
</html>
""")