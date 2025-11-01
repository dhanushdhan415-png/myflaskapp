from flask import Flask, render_template, request,redirect,url_for,session,flash
from flask_mysqldb import MySQL
import MySQLdb



app = Flask(__name__)

app.secret_key = 'your_secret_key_here'

app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = ""
app.config["MYSQL_DB"] = "dkeducation"

mysql = MySQL(app)


@app.route('/')
def home():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM studentregister")
    row_count = cur.rowcount
    cur.close()
    return render_template("Home.html",student=row_count)


@app.route('/login')
def login():
    return render_template("Login.html")


@app.route('/contact')
def contact():
    return render_template("Contact.html")


@app.route('/course')
def course():
    return render_template("Course.html")





@app.route('/student_register',methods=['POST','GET'])
def student_register():
    register = False
    if request.method=='POST':
        name = request.form['name']
        dob = request.form['dob']
        course = request.form['course']
        email = request.form['email']
        contact = request.form['contact']
        password = request.form['password']
        cpassword = request.form['cpassword']
        gender = request.form['gender']
        address = request.form['address']
        cur = mysql.connection.cursor()
        sql="INSERT INTO studentregister(name,dob,course,email,contact,password,cpassword,gender,address) VALUES (%s,%s, %s, %s,%s,%s,%s,%s,%s) "
        cur.execute(sql,(name,dob,course,email,contact,password,cpassword,gender,address))
        mysql.connection.commit()
        cur.close()
        register=True
    return render_template("Student_register.html",register=register)


@app.route('/admin_login',methods=['POST','GET'])
def admin_login():
    if request.method=='POST':
        username=request.form['username']
        password=request.form['password']
        con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        sql="SELECT * FROM adminregister WHERE username=%s AND password=%s"
        con.execute(sql,(username,password))
        record=con.fetchone()
        con.close()
        if record:
            session['admin_name'] = record['username']
            session['logged_in'] = True
            return redirect(url_for('admin_after_login', status="success"))

        else:
            return render_template("Admin_login.html",status="failed")
    return render_template("Admin_login.html")


@app.route('/admin_register', methods=['GET', 'POST'])
def admin_register():
    register = False
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cpassword = request.form['confirmpassword']
        contact = request.form['contact']
        cur = mysql.connection.cursor()
        sql = "INSERT INTO adminregister(username,password,cpassword,contact) VALUES (%s, %s, %s, %s)"
        cur.execute(sql, (username, password, cpassword, contact))
        mysql.connection.commit()
        cur.close()
        register = True
    return render_template("Admin_register.html", register=register)


@app.route('/admin_after_login')
def admin_after_login():
    admin_name = session['admin_name']
    return render_template('Admin_after_login.html',name=admin_name)





@app.route('/student_mark_register',methods=['POST','GET'])
def student_mark_register():
    register = False
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT s_no, name, dob, course,contact FROM studentregister")
    students = cursor.fetchall()
    cursor.close()
    if request.method == 'POST':
        sno = request.form.get('sno')
        selected_student = next((s for s in students if str(s['s_no']) == sno), None)
        if selected_student:
            sub1= int(request.form['s1'])
            sub2= int(request.form['s2'])
            sub3= int(request.form['s3'])
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT * FROM studentmark WHERE s_no=%s", (selected_student['s_no'],))
            existing = cursor.fetchone()
            total = sub1+sub2+sub3
            percentage = (total * 100) / 300

            if existing:
                flash("Already register!!!")
            else:
                cursor.execute("""
                        INSERT INTO studentmark
                        (s_no,name,dob,course,contact,sub1,sub2,sub3,tot,avg)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """, (selected_student['s_no'], selected_student['name'],
                          str(selected_student['dob']), selected_student['course'],
                          selected_student['contact'],sub1,sub2,sub3,total,percentage))
                mysql.connection.commit()
                cursor.close()
                register= True

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT * FROM studentmark")
    row_count = cur.rowcount
    cur.close()

    return render_template("Student_mark_register.html",students=students,register=register, mark = row_count)

@app.route('/student_login',methods=['POST','GET'])
def student_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        sql = "SELECT * FROM studentregister WHERE name=%s AND password=%s"
        con.execute(sql, (username, password))
        record = con.fetchone()
        con.close()
        if record:
            session['student_name'] = record['name']
            session['logged_in'] = True
            return redirect(url_for('student_after_login', status="success"))

        else:
            return render_template("Student_login.html", status="failed")
    return render_template("Student_login.html")

@app.route('/student_after_login')
def student_after_login():
    student_name = session['student_name']
    return render_template('Student_after_login.html', name=student_name)

@app.route('/mark_view')
def mark_view():
    if 'logged_in' not in session:
        return redirect(url_for('student_login'))
    student_name = session['student_name']
    con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    sql = "SELECT * FROM studentmark WHERE name = %s"
    con.execute(sql, (student_name,))
    data = con.fetchall()
    if data:
        flash("Congradulations!..")
    else:
        flash("Marks for this student still not registered!")
    con.close()

    return render_template("Mark_view.html", data=data, name=student_name)

@app.route('/view_student_register', methods=['GET', 'POST'])
def view_student_register():
    con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        sno = request.form['sno']
        name = request.form['name']
        gender = request.form['gender']
        dob = request.form['dob']
        course = request.form['course']
        contact = request.form['contact']
        email = request.form['email']
        address = request.form['address']

        sql = """UPDATE studentregister
                 SET name=%s, gender=%s, dob=%s, course=%s,
                     contact=%s, email=%s, address=%s
                 WHERE s_no=%s"""
        con.execute(sql, (name, gender, dob, course, contact, email, address, sno))
        mysql.connection.commit()

        con.close()
        return redirect(url_for('view_student_register'))

    con.execute("SELECT * FROM studentregister")
    data = con.fetchall()
    con.close()
    return render_template('View_student_register.html', data=data)

@app.route('/view_student_mark', methods=['GET', 'POST'])
def view_student_mark():
    con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.method == 'POST':
        name = request.form['name']
        s1= int(request.form['sub1'])
        s2 = int(request.form['sub2'])
        s3 = int(request.form['sub3'])
        sql = """UPDATE studentmark SET sub1=%s,sub2=%s,sub3=%s,tot=%s,avg=%s WHERE name=%s"""
        total =s1 + s2 + s3
        avg = (total * 100) / 300
        con.execute(sql, (s1,s2,s3,total,avg,name))
        mysql.connection.commit()
        con.close()
        return redirect(url_for('view_student_mark'))

    con.execute("SELECT * FROM studentmark")
    data = con.fetchall()
    con.close()

    return render_template('View_student_mark.html',data=data)

@app.route('/delete1/<string:id>')
def delete1(id):
    con=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    con.execute("DELETE FROM studentregister WHERE name=%s", [id])
    mysql.connection.commit()
    con.close()
    return redirect(url_for('view_student_register'))

@app.route('/delete2/<string:id>')
def delete2(id):
    con=mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    con.execute("DELETE FROM studentmark WHERE name=%s", [id])
    mysql.connection.commit()
    con.close()
    return redirect(url_for('view_student_mark'))

@app.route('/superadmin',methods=['POST','GET'])
def superadmin():
    con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        s=request.form['sno']
        name = request.form['name']
        pas = request.form['ps']
        cpas = request.form['cps']
        contact = request.form['contact']

        sql = """UPDATE adminregister SET username=%s, contact=%s, password=%s, cpassword=%s WHERE s_no=%s"""
        con.execute(sql, (name,contact,pas,cpas,s))
        mysql.connection.commit()
        con.close()
        return redirect(url_for('superadmin'))

    con.execute("SELECT * FROM adminregister")
    data = con.fetchall()
    con.close()
    return render_template('Speacial_admin.html', data=data)

@app.route('/delete3/<int:id>')
def delete3(id):
    con = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    con.execute("DELETE FROM adminregister WHERE s_no = %s", [id])
    mysql.connection.commit()
    con.close()
    return redirect(url_for('superadmin'))





if __name__ == '__main__':
    app.run(debug=True)
