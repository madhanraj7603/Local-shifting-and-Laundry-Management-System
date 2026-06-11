#!C:\Users\mvidh\AppData\Local\Programs\Python\Python311\python.exe
print("Content-Type: text/html; charset=utf-8\n")
import cgi, cgitb, pymysql, sys

sys.stdout.reconfigure(encoding='utf-8')
cgitb.enable()

form = cgi.FieldStorage()
booking_id = form.getvalue("bid")

# --- DATABASE CONNECTION ---
invoice_data = None
try:
    con = pymysql.connect(
        host="localhost", user="root", password="",
        database="smartservice", cursorclass=pymysql.cursors.DictCursor
    )
    cur = con.cursor()
    query = """
        SELECT b.*, c.full_name, c.email, c.mobile_number 
        FROM bookings b 
        JOIN customer_registration c ON b.customer_id = c.id 
        WHERE b.id=%s
    """
    cur.execute(query, (booking_id,))
    invoice_data = cur.fetchone()
    con.close()
except Exception as e:
    print(f"Error: {e}")

if not invoice_data:
    print("<h1>Invoice Not Found</h1>")
    sys.exit()

print(f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Invoice_SRV-{invoice_data['id']}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css" rel="stylesheet">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>

    <style>
        body {{ background-color: #f4f7f6; padding-top: 50px; font-family: 'Segoe UI', sans-serif; }}
        #invoice-card {{ 
            max-width: 850px; margin: auto; padding: 40px; 
            background: #fff; border-radius: 0; border: 1px solid #ddd;
        }}
        .invoice-header {{ border-bottom: 2px solid #0d6efd; padding-bottom: 20px; }}
        .total-row {{ background-color: #f8f9fa; font-weight: bold; }}
        @media print {{ .no-print {{ display: none !important; }} }}
    </style>
</head>
<body>

<div class="container no-print mb-4 text-center">
    <button onclick="window.history.back()" class="btn btn-outline-secondary me-2">
        <i class="bi bi-arrow-left"></i> Back
    </button>
    <button onclick="downloadPDF()" class="btn btn-success me-2">
        <i class="bi bi-file-earmark-pdf"></i> Download PDF
    </button>
    <button onclick="window.print()" class="btn btn-primary">
        <i class="bi bi-printer"></i> Print
    </button>
</div>

<div id="invoice-card">
    <div class="invoice-header d-flex justify-content-between align-items-center mb-4">
        <div>
            <h2 class="text-primary fw-bold mb-0">SERVICE EASE</h2>
            <p class="text-muted small">Your Trusted Home Service Partner</p>
        </div>
        <div class="text-end">
            <h3 class="fw-bold">INVOICE</h3>
            <span class="text-muted">#{invoice_data['id']}</span>
        </div>
    </div>

    <div class="row mb-5">
        <div class="col-6">
            <h6 class="text-muted fw-bold">FROM:</h6>
            <p class="mb-0 fw-bold text-uppercase">Smart Service Solutions Ltd.</p>
            <p class="text-muted small">123 Service Hub, Tech City<br>Support: support@serviceease.com</p>
        </div>
        <div class="col-6 text-end">
            <h6 class="text-muted fw-bold">TO:</h6>
            <p class="mb-0 fw-bold text-uppercase">{invoice_data['full_name']}</p>
            <p class="text-muted small">{invoice_data['pickup_address']}<br>Ph: {invoice_data['mobile_number']}</p>
        </div>
    </div>

    <table class="table table-bordered mb-4">
        <thead class="table-light">
            <tr>
                <th>Service Details</th>
                <th class="text-center">Schedule</th>
                <th class="text-end">Amount</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>
                    <div class="fw-bold">{invoice_data['service_type']} Service</div>
                    <div class="small text-muted">{invoice_data['items_detail']}</div>
                    <div class="small text-muted italic">Extras: {invoice_data['extra_services']}</div>
                </td>
                <td class="text-center">{invoice_data['pickup_date']}</td>
                <td class="text-end">₹{invoice_data['amount']}</td>
            </tr>
            <tr>
                <td colspan="2" class="text-end">Subtotal</td>
                <td class="text-end">₹{invoice_data['amount']}</td>
            </tr>
            <tr class="total-row">
                <td colspan="2" class="text-end h5">Grand Total</td>
                <td class="text-end h5 text-primary">₹{invoice_data['amount']}</td>
            </tr>
        </tbody>
    </table>

    <div class="mt-5 text-center">
        <p class="small text-muted">Thank you for your business! This invoice was generated on {invoice_data['created_at']}.</p>
    </div>
</div>

<script>
function downloadPDF() {{
    const element = document.getElementById('invoice-card');
    const opt = {{
        margin:       1,
        filename:     'Invoice_SRV-{invoice_data['id']}.pdf',
        image:        {{ type: 'jpeg', quality: 0.98 }},
        html2canvas:  {{ scale: 2 }},
        jsPDF:        {{ unit: 'in', format: 'letter', orientation: 'portrait' }}
    }};
    html2pdf().set(opt).from(element).save();
}}
</script>

</body>
</html>
""")