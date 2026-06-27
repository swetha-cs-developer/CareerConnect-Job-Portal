from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "careerconnect123"


# Home
@app.route("/")
def home():
    return render_template("index.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        connection = sqlite3.connect("careerconnect.db")
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        connection.close()

        if user:

            session["user_email"] = email
            session["role"] = user[4]

            if user[4] == "recruiter":
                return redirect("/recruiter-dashboard")

            else:
                return redirect("/dashboard")

        else:
            return "Invalid Email or Password"

    return render_template("login.html")


# Register
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        connection = sqlite3.connect("careerconnect.db")
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO users(fullname,email,password,role) VALUES(?,?,?,?)",
            (fullname, email, password, role)
        )

        connection.commit()
        connection.close()

        return "Registration Successful!"

    return render_template("register.html")


# Jobs Page

@app.route("/jobs")
def jobs():

    search = request.args.get("search")

    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()


    if search:

        cursor.execute("""
        SELECT * FROM jobs
        WHERE job_title LIKE ?
        OR company_name LIKE ?
        OR location LIKE ?
        """,
        (
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%"
        ))

    else:

        cursor.execute("SELECT * FROM jobs")


    jobs = cursor.fetchall()

    connection.close()

    return render_template("jobs.html", jobs=jobs)


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "user_email" not in session:
        return redirect("/login")

    return render_template("dashboard.html")


# Post Job
@app.route("/post-job", methods=["GET", "POST"])
def post_job():
    if "user_email" not in session:
        return redirect("/login")

    if request.method == "POST":

        job_title = request.form["job_title"]
        company_name = request.form["company_name"]
        location = request.form["location"]
        salary = request.form["salary"]
        description = request.form["description"]
        posted_by = session["user_email"]

        connection = sqlite3.connect("careerconnect.db")
        cursor = connection.cursor()

        cursor.execute("""
        INSERT INTO jobs(job_title,company_name,location,salary,description,posted_by)
        VALUES(?,?,?,?,?,?)
        """,
        (
            job_title,
            company_name,
            location,
            salary,
            description,
            posted_by
        ))

        connection.commit()
        connection.close()

        return "Job Posted Successfully!"

    return render_template("post_job.html")


# Delete Job
@app.route("/delete-job/<int:id>")
def delete_job(id):

    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM jobs WHERE id=?",
        (id,)
    )

    connection.commit()
    connection.close()

    return redirect("/jobs")


# Edit Job
@app.route("/edit-job/<int:id>", methods=["GET", "POST"])
def edit_job(id):

    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()

    if request.method == "POST":

        job_title = request.form["job_title"]
        company_name = request.form["company_name"]
        location = request.form["location"]
        salary = request.form["salary"]
        description = request.form["description"]

        cursor.execute("""
        UPDATE jobs
        SET job_title=?,
            company_name=?,
            location=?,
            salary=?,
            description=?
        WHERE id=?
        """,
        (
            job_title,
            company_name,
            location,
            salary,
            description,
            id
        ))

        connection.commit()
        connection.close()

        return redirect("/jobs")


    cursor.execute(
        "SELECT * FROM jobs WHERE id=?",
        (id,)
    )

    job = cursor.fetchone()

    connection.close()

    return render_template("edit_job.html", job=job)



# Apply Job
@app.route("/apply/<int:job_id>")
def apply(job_id):

    if "user_email" not in session:
        return redirect("/login")

    user_email = session["user_email"]

    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO applications(user_email,job_id,applied_date,status)
    VALUES(?,?,?,?)
    """,
    (
        user_email,
        job_id,
        datetime.now().strftime("%d-%m-%Y"),
        "Applied"
    ))

    connection.commit()
    connection.close()

    return "Application Submitted Successfully!"



# My Applications
@app.route("/my-applications")
def my_applications():

    if "user_email" not in session:
        return redirect("/login")

    user_email = session["user_email"]

    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()

    cursor.execute("""
    SELECT jobs.job_title,
           jobs.company_name,
           jobs.location
    FROM applications
    JOIN jobs
    ON applications.job_id = jobs.id
    WHERE applications.user_email=?
    """,
    (user_email,))

    applications = cursor.fetchall()

    connection.close()

    return render_template(
        "my_applications.html",
        applications=applications
    )



# Logout
@app.route("/logout")
def logout():

    session.pop("user_email", None)

    return redirect("/login")

@app.route("/recruiter-dashboard")
def recruiter_dashboard():

    if "user_email" not in session:
        return redirect("/login")

    return render_template("recruiter_dashboard.html")
@app.route("/my-jobs")
def my_jobs():

    if "user_email" not in session:
        return redirect("/login")

    user_email = session["user_email"]

    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()

    cursor.execute("""
    SELECT * FROM jobs
    WHERE posted_by=?
    """,
    (user_email,))

    jobs = cursor.fetchall()

    connection.close()

    return render_template(
        "my_jobs.html",
        jobs=jobs
    )

@app.route("/applicants/<int:job_id>")
def applicants(job_id):

    if "user_email" not in session:
        return redirect("/login")


    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()


    cursor.execute("""
       SELECT users.fullname,
       users.email,
       jobs.job_title,
       applications.applied_date,
       applications.status,
       applications.id

       FROM applications

       JOIN users
       ON applications.user_email = users.email

       JOIN jobs
       ON applications.job_id = jobs.id

       WHERE applications.job_id=?

       """,
       (job_id,))


    applicants = cursor.fetchall()


    connection.close()


    return render_template(
        "applicants.html",
        applicants=applicants
    )

@app.route("/update-status/<int:id>/<status>")
def update_status(id, status):

    if "user_email" not in session:
        return redirect("/login")


    connection = sqlite3.connect("careerconnect.db")
    cursor = connection.cursor()


    cursor.execute("""
    UPDATE applications
    SET status=?
    WHERE id=?
    """,
    (status, id))


    connection.commit()
    connection.close()


    return redirect(request.referrer)

if __name__ == "__main__":
    app.run(debug=True)