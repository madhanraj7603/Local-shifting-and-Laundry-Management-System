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
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Smart Service | Admin Login</title>

<style>
  body{
    margin:0;
    font-family: "Segoe UI", sans-serif;
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
  }

  .login-card{
    background:#fff;
    width:360px;
    padding:35px;
    border-radius:12px;
    box-shadow:0 10px 30px rgba(0,0,0,.3);
    text-align:center;
  }

  .logo{
    font-size:22px;
    font-weight:700;
    color:#2c5364;
    margin-bottom:5px;
  }

  .sub{
    font-size:14px;
    color:#777;
    margin-bottom:25px;
  }

  input{
    width:100%;
    padding:12px;
    margin:10px 0;
    border:1px solid #ccc;
    border-radius:6px;
    font-size:15px;
  }

  button{
    width:100%;
    padding:12px;
    border:none;
    border-radius:6px;
    background:#2c5364;
    color:#fff;
    font-size:16px;
    cursor:pointer;
    margin-top:10px;
  }

  button:hover{
    background:#1c3b4a;
  }

  .error{
    color:red;
    font-size:14px;
    margin-top:10px;
  }
</style>
</head>

<body>

<div class="login-card">
  <div class="logo">SMART SERVICE</div>
  <div class="sub">Admin Control Panel</div>

  <input type="text" id="username" placeholder="Admin Username">
  <input type="password" id="password" placeholder="Password">

  <button onclick="login()">Login</button>
  <div class="error" id="error"></div>
</div>

<script>
function login(){
  const u = document.getElementById("username").value;
  const p = document.getElementById("password").value;
  const err = document.getElementById("error");

  if(u==="admin" && p==="admin123"){
    localStorage.setItem("adminLogin","true");
    window.location.href="admin_dashboard.py";
  }else{
    err.innerText="Invalid Admin Username or Password";
  }
}
</script>

</body>
</html>
""")