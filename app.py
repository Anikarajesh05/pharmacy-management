from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = 'secretkey'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Anii@raj#05'
app.config['MYSQL_DB'] = 'Pharmacy'
mysql = MySQL(app)

# ---------------- Dashboard ----------------
@app.route('/')
def dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) FROM Medicine")
    total_medicines = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Sales")
    total_sales = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Customer")
    total_customers = cur.fetchone()[0]
    return render_template('dashboard.html',
                           total_medicines=total_medicines,
                           total_sales=total_sales,
                           total_customers=total_customers)

# ---------------- Medicines ----------------
@app.route('/medicines')
def medicines():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM Medicine")
    medicines = cur.fetchall()
    return render_template('medicines.html', medicines=medicines)

# Add new medicine using stored procedure
@app.route('/add_medicine', methods=['GET', 'POST'])
def add_medicine():
    if request.method == 'POST':
        name = request.form['name']
        manufacturer = request.form['manufacturer']
        batch = request.form['batch']
        price = request.form['price']
        expiry = request.form['expiry']
        stock = request.form['stock']
        cur = mysql.connection.cursor()
        cur.callproc('AddMedicine', (name, manufacturer, batch, price, expiry, stock))
        mysql.connection.commit()
        flash('Medicine added successfully!', 'success')
        return redirect(url_for('medicines'))
    return render_template('add_medicine.html')

# ---------------- Customers ----------------
@app.route('/customers')
def customers():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM Customer")
    customers = cur.fetchall()
    return render_template('customers.html', customers=customers)

# ---------------- Customer Sales ----------------
@app.route('/customer_sales', methods=['GET', 'POST'])
def customer_sales():
    cur = mysql.connection.cursor()
    cur.execute("SELECT Customer_ID, Name FROM Customer")
    customers = cur.fetchall()

    sales = None
    if request.method == 'POST':
        cid = request.form['customer_id']
        cur.callproc('GetCustomerSales', [cid])
        sales = cur.fetchall()

    return render_template('customer_sales.html', customers=customers, sales=sales)

# ---------------- Check Stock ----------------
@app.route('/check_stock', methods=['GET', 'POST'])
def check_stock():
    cur = mysql.connection.cursor()
    cur.execute("SELECT Medicine_ID, Name FROM Medicine")
    meds = cur.fetchall()
    result = None
    if request.method == 'POST':
        mid = request.form['medicine_id']
        cur.callproc('CheckStock', [mid])
        result = cur.fetchall()
    return render_template('check_stock.html', medicines=meds, result=result)

# ---------------- Sales List ----------------
@app.route('/sales')
def sales():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT s.Sale_ID, c.Name, u.Name, s.Sale_Date
        FROM Sales s
        JOIN Customer c ON s.Customer_ID = c.Customer_ID
        JOIN User u ON s.User_ID = u.User_ID
    """)
    sales = cur.fetchall()
    return render_template('sales.html', sales=sales)

if __name__ == '__main__':
    app.run(debug=True)
