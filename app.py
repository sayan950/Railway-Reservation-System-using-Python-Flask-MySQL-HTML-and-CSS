from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mysqldb import MySQL
import random
import string

app = Flask(__name__)
app.secret_key = 'secret123'

# MySQL Config
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'railwayreservation'
mysql = MySQL(app)

# -------------------- ROUTES --------------------

@app.route('/')
def home():
    return redirect('/login')

# -------------------- LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM user_accounts WHERE username=%s AND password=%s", (username, password))
        user = cur.fetchone()

        if user:
            session['username'] = username
            flash("Login Successful!", "success")
            return redirect('/dashboard')
        else:
            flash("Invalid Username or Password!", "danger")
        cur.close()

    return render_template('login.html')

# -------------------- SIGNUP --------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        phone = request.form['phone']
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO user_accounts (name, age, gender, phone, username, password) VALUES (%s,%s,%s,%s,%s,%s)",
                    (name, age, gender, phone, username, password))
        mysql.connection.commit()
        cur.close()
        flash("Account created successfully! Please login.", "success")
        return redirect('/login')

    return render_template('signup.html')

# -------------------- DASHBOARD --------------------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')
    return render_template('dashboard.html', username=session['username'])

# -------------------- BOOK TICKET --------------------
@app.route('/book_ticket', methods=['GET', 'POST'])
def book_ticket():
    if 'username' not in session:
        return redirect('/login')

    if request.method == 'POST':
        source = request.form['source']
        destination = request.form['destination']
        date = request.form['date']
        travel_class = request.form['class']
        num_passengers = int(request.form['num_passengers'])

        cur = mysql.connection.cursor()

        # ✅ FIXED table name
        cur.execute("SELECT * FROM available_trains WHERE source=%s AND destination=%s AND date=%s",
                    (source, destination, date))
        train = cur.fetchone()

        if not train:
            flash("No trains found for this route/date.", "danger")
            return redirect('/book_ticket')

        train_no = train[0]

        # ✅ Map class to column
        class_column = {
            '1AC': 'ac1',
            '2AC': 'ac2',
            '3AC': 'ac3',
            'Sleeper': 'sleeper'
        }[travel_class]

        # ✅ Column index mapping
        column_index = {
            'ac1': 5,
            'ac2': 6,
            'ac3': 7,
            'sleeper': 8
        }[class_column]

        available_seats = train[column_index]

        # ✅ Check availability
        if available_seats < num_passengers:
            flash("Not enough seats available!", "danger")
            return redirect('/book_ticket')

        # Passenger details
        passengers = []
        for i in range(1, num_passengers + 1):
            pname = request.form[f'pname{i}']
            page = request.form[f'page{i}']
            passengers.append(f"{pname} ({page})")

        passenger_list = ', '.join(passengers)

        fare = {'1AC': 3000, '2AC': 2000, '3AC': 1500, 'Sleeper': 800}[travel_class] * num_passengers

        pnr = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

        # Insert ticket
        cur.execute("""INSERT INTO tickets 
                    (pnr, username, train_no, source, destination, date, class, passengers, total_fare)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (pnr, session['username'], train_no, source, destination, date, travel_class, passenger_list, fare))

        # ✅ MAIN FIX: Reduce seats
        cur.execute(f"""
            UPDATE available_trains 
            SET {class_column} = {class_column} - %s 
            WHERE train_no=%s AND date=%s
        """, (num_passengers, train_no, date))

        mysql.connection.commit()
        cur.close()

        flash(f"Ticket booked successfully! Your PNR: {pnr}", "success")
        return render_template('success.html', pnr=pnr)

    return render_template('book_ticket.html')

# -------------------- CHECK STATUS --------------------
@app.route('/ticket_status', methods=['GET', 'POST'])
def ticket_status():
    if 'username' not in session:
        return redirect('/login')

    ticket = None
    if request.method == 'POST':
        pnr = request.form['pnr']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM tickets WHERE pnr=%s AND username=%s", (pnr, session['username']))
        ticket = cur.fetchone()
        cur.close()

        if not ticket:
            flash("No ticket found for this PNR!", "danger")

    return render_template('ticket_status.html', ticket=ticket)

# -------------------- CANCEL TICKET --------------------
@app.route('/cancel_ticket', methods=['GET', 'POST'])
def cancel_ticket():
    if 'username' not in session:
        return redirect('/login')

    if request.method == 'POST':
        pnr = request.form['pnr']
        cur = mysql.connection.cursor()

        # ✅ Get ticket details before deleting
        cur.execute("SELECT train_no, date, class FROM tickets WHERE pnr=%s AND username=%s",
                    (pnr, session['username']))
        ticket = cur.fetchone()

        if ticket:
            train_no, date, travel_class = ticket

            class_column = {
                '1AC': 'ac1',
                '2AC': 'ac2',
                '3AC': 'ac3',
                'Sleeper': 'sleeper'
            }[travel_class]

            # Count passengers
            cur.execute("SELECT passengers FROM tickets WHERE pnr=%s", (pnr,))
            passengers_data = cur.fetchone()[0]
            num_passengers = passengers_data.count(',') + 1

            # ✅ Restore seats
            cur.execute(f"""
                UPDATE available_trains 
                SET {class_column} = {class_column} + %s 
                WHERE train_no=%s AND date=%s
            """, (num_passengers, train_no, date))

            # Delete ticket
            cur.execute("DELETE FROM tickets WHERE pnr=%s AND username=%s",
                        (pnr, session['username']))

            mysql.connection.commit()
            flash("Ticket cancelled successfully!", "success")
        else:
            flash("Invalid PNR!", "danger")

        cur.close()
        return redirect('/dashboard')

    return render_template('cancel_ticket.html')

# -------------------- LOGOUT --------------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    flash("Logged out successfully!", "info")
    return redirect('/login')

# -------------------- MAIN --------------------
if __name__ == '__main__':
    app.run(debug=True)