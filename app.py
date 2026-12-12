from flask import Flask, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "8403nnfe923434muf24"


def get_database():
    conn = sqlite3.connect("database.db")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row   # lets us write row["fName"] instead of row[2]
    return conn


# ---------- helpers ----------

def logged_in():
    return "accountID" in session


def get_profile(conn):
    """Return (role, profile row) for the logged-in user, or (None, None) if step 2 isn't done."""
    student = conn.execute("SELECT * FROM STUDENT WHERE accountID = ?", (session["accountID"],)).fetchone()
    if student:
        return "student", student
    mentor = conn.execute("SELECT * FROM MENTOR WHERE accountID = ?", (session["accountID"],)).fetchone()
    if mentor:
        return "mentor", mentor
    return None, None


# ---------- home ----------

@app.route("/")
def home():
    return render_template("home.html")


# ---------- sign up (step 1) ----------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        fName = request.form["fName"]
        lName = request.form["lName"]
        email = request.form["email"]
        password = request.form["password"]
        about = request.form["about"]
        role = request.form["role"]

        hashed = generate_password_hash(password)
        conn = get_database()

        try:
            cur = conn.execute("INSERT INTO ACCOUNT (email, fName, lName, about, password) VALUES (?, ?, ?, ?, ?)",
                               (email, fName, lName, about, hashed))
            conn.commit()
            session["accountID"] = cur.lastrowid
            session["role"] = role
            conn.close()

            if role == "mentor":
                return redirect(url_for("mentor_profile"))
            return redirect(url_for("student_profile"))

        except sqlite3.IntegrityError:
            conn.close()
            return render_template("signup.html", error="An account with this email already exists.")

    return render_template("signup.html")


# ---------- login / logout ----------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_database()
        account = conn.execute("SELECT accountID, password FROM ACCOUNT WHERE email = ?", (email,)).fetchone()

        if account is None or not check_password_hash(account["password"], password):
            conn.close()
            return render_template("login.html", error="Invalid email or password.")

        session["accountID"] = account["accountID"]
        role, profile = get_profile(conn)
        conn.close()

        if role is None:
            # account exists but sign-up step 2 was never finished
            return redirect(url_for("choose_role"))

        session["role"] = role
        return redirect(url_for("home"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/choose-role")
def choose_role():
    if not logged_in():
        return redirect(url_for("login"))
    return render_template("choose_role.html")


# ---------- profiles (sign-up step 2, also used to edit) ----------

@app.route("/profile/student", methods=["GET", "POST"])
def student_profile():
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    role, profile = get_profile(conn)
    if role == "mentor":
        conn.close()
        flash("You are registered as a mentor.")
        return redirect(url_for("home"))

    if request.method == "POST":
        major = request.form["major"]
        gpa = request.form["gpa"] or None              # empty box -> NULL
        classStanding = request.form["classStanding"]
        graduationYear = request.form["graduationYear"]
        targetSchool = request.form["targetSchool"]
        criteriaInMentor = request.form["criteriaInMentor"]

        if profile is None:   # first time: Create
            conn.execute("""INSERT INTO STUDENT (accountID, major, gpa, classStanding, graduationYear, targetSchool, criteriaInMentor)
                            VALUES (?, ?, ?, ?, ?, ?, ?)""",
                         (session["accountID"], major, gpa, classStanding, graduationYear, targetSchool, criteriaInMentor))
            flash("Welcome to BMCC MAP! Your student profile is ready.")
        else:                 # already exists: Update
            conn.execute("""UPDATE STUDENT SET major = ?, gpa = ?, classStanding = ?, graduationYear = ?, targetSchool = ?, criteriaInMentor = ?
                            WHERE accountID = ?""",
                         (major, gpa, classStanding, graduationYear, targetSchool, criteriaInMentor, session["accountID"]))
            flash("Your profile was updated.")
        conn.commit()
        conn.close()
        session["role"] = "student"
        return redirect(url_for("home"))

    conn.close()
    return render_template("student_profile.html", profile=profile)


@app.route("/profile/mentor", methods=["GET", "POST"])
def mentor_profile():
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    role, profile = get_profile(conn)
    if role == "student":
        conn.close()
        flash("You are registered as a student.")
        return redirect(url_for("home"))

    if request.method == "POST":
        classStanding = request.form["classStanding"]
        currentSchool = request.form["currentSchool"]
        major = request.form["major"]
        professionalArea = request.form["professionalArea"]
        canHelpWith = request.form["canHelpWith"]
        maxMentee = request.form["maxMentee"]

        if profile is None:   # first time: Create
            conn.execute("""INSERT INTO MENTOR (accountID, classStanding, currentSchool, major, professionalArea, canHelpWith, maxMentee)
                            VALUES (?, ?, ?, ?, ?, ?, ?)""",
                         (session["accountID"], classStanding, currentSchool, major, professionalArea, canHelpWith, maxMentee))
            flash("Welcome to BMCC MAP! Your mentor profile is ready.")
        else:                 # already exists: Update
            conn.execute("""UPDATE MENTOR SET classStanding = ?, currentSchool = ?, major = ?, professionalArea = ?, canHelpWith = ?, maxMentee = ?
                            WHERE accountID = ?""",
                         (classStanding, currentSchool, major, professionalArea, canHelpWith, maxMentee, session["accountID"]))
            flash("Your profile was updated.")
        conn.commit()
        conn.close()
        session["role"] = "mentor"
        return redirect(url_for("home"))

    conn.close()
    return render_template("mentor_profile.html", profile=profile)


# ---------- browse (Read) ----------

@app.route("/mentors")
def mentors():
    if not logged_in():
        return redirect(url_for("login"))
    search = request.args.get("q", "")
    like = "%" + search + "%"

    conn = get_database()
    rows = conn.execute("""SELECT MENTOR.*, ACCOUNT.fName, ACCOUNT.lName, ACCOUNT.email, ACCOUNT.about
                           FROM MENTOR JOIN ACCOUNT ON MENTOR.accountID = ACCOUNT.accountID
                           WHERE MENTOR.accountID != ?
                             AND (MENTOR.major LIKE ? OR MENTOR.canHelpWith LIKE ? OR MENTOR.currentSchool LIKE ?
                                  OR ACCOUNT.fName LIKE ? OR ACCOUNT.lName LIKE ?)
                           ORDER BY ACCOUNT.fName""",
                        (session["accountID"], like, like, like, like, like)).fetchall()
    conn.close()
    return render_template("mentors.html", mentors=rows, search=search)


@app.route("/students")
def students():
    if not logged_in():
        return redirect(url_for("login"))
    search = request.args.get("q", "")
    like = "%" + search + "%"

    conn = get_database()
    rows = conn.execute("""SELECT STUDENT.*, ACCOUNT.fName, ACCOUNT.lName, ACCOUNT.email, ACCOUNT.about
                           FROM STUDENT JOIN ACCOUNT ON STUDENT.accountID = ACCOUNT.accountID
                           WHERE STUDENT.accountID != ?
                             AND (STUDENT.major LIKE ? OR STUDENT.targetSchool LIKE ?
                                  OR ACCOUNT.fName LIKE ? OR ACCOUNT.lName LIKE ?)
                           ORDER BY ACCOUNT.fName""",
                        (session["accountID"], like, like, like, like)).fetchall()
    conn.close()
    return render_template("students.html", students=rows, search=search)


# ---------- connections ----------

@app.route("/connect/<int:otherID>", methods=["POST"])
def connect(otherID):
    """otherID is a mentorID when a student clicks Connect, a studentID when a mentor does."""
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    role, profile = get_profile(conn)

    if role == "student":
        studentID, mentorID = profile["studentID"], otherID
        back = url_for("mentors")
    elif role == "mentor":
        studentID, mentorID = otherID, profile["mentorID"]
        back = url_for("students")
    else:
        conn.close()
        return redirect(url_for("choose_role"))

    # a mentor who already has maxMentee accepted students can't take more
    mentor = conn.execute("SELECT maxMentee FROM MENTOR WHERE mentorID = ?", (mentorID,)).fetchone()
    accepted = conn.execute("SELECT COUNT(*) FROM CONNECTION WHERE mentorID = ? AND status = 'accepted'",
                            (mentorID,)).fetchone()[0]
    if mentor is None:
        conn.close()
        flash("That mentor no longer exists.")
        return redirect(back)
    if accepted >= mentor["maxMentee"]:
        conn.close()
        flash("This mentor already has the maximum number of students.")
        return redirect(back)

    try:
        conn.execute("INSERT INTO CONNECTION (studentID, mentorID, requestedBy) VALUES (?, ?, ?)",
                     (studentID, mentorID, role))
        conn.commit()
        flash("Request sent!")
    except sqlite3.IntegrityError:
        # UNIQUE (studentID, mentorID): a request between these two already exists
        flash("You already have a request with this person.")
    conn.close()
    return redirect(back)


@app.route("/connections")
def connections():
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    role, profile = get_profile(conn)

    if role == "student":
        rows = conn.execute("""SELECT CONNECTION.*, ACCOUNT.fName, ACCOUNT.lName, ACCOUNT.email
                               FROM CONNECTION
                               JOIN MENTOR ON CONNECTION.mentorID = MENTOR.mentorID
                               JOIN ACCOUNT ON MENTOR.accountID = ACCOUNT.accountID
                               WHERE CONNECTION.studentID = ?
                               ORDER BY CONNECTION.requestDate DESC""",
                            (profile["studentID"],)).fetchall()
    elif role == "mentor":
        rows = conn.execute("""SELECT CONNECTION.*, ACCOUNT.fName, ACCOUNT.lName, ACCOUNT.email
                               FROM CONNECTION
                               JOIN STUDENT ON CONNECTION.studentID = STUDENT.studentID
                               JOIN ACCOUNT ON STUDENT.accountID = ACCOUNT.accountID
                               WHERE CONNECTION.mentorID = ?
                               ORDER BY CONNECTION.requestDate DESC""",
                            (profile["mentorID"],)).fetchall()
    else:
        conn.close()
        return redirect(url_for("choose_role"))

    conn.close()
    return render_template("connections.html", connections=rows, role=role)


def my_connection(conn, connectionID):
    """Return the connection only if the logged-in user is part of it."""
    role, profile = get_profile(conn)
    if role == "student":
        return conn.execute("SELECT * FROM CONNECTION WHERE connectionID = ? AND studentID = ?",
                            (connectionID, profile["studentID"])).fetchone(), role
    if role == "mentor":
        return conn.execute("SELECT * FROM CONNECTION WHERE connectionID = ? AND mentorID = ?",
                            (connectionID, profile["mentorID"])).fetchone(), role
    return None, role


@app.route("/connection/<int:connectionID>/<action>", methods=["POST"])
def update_connection(connectionID, action):
    if not logged_in():
        return redirect(url_for("login"))
    if action not in ("accept", "ignore"):
        return redirect(url_for("connections"))

    conn = get_database()
    row, role = my_connection(conn, connectionID)

    # only the person who RECEIVED the request can answer it
    if row is None or row["status"] != "pending" or row["requestedBy"] == role:
        conn.close()
        flash("You can't change this request.")
        return redirect(url_for("connections"))

    new_status = "accepted" if action == "accept" else "ignored"
    conn.execute("UPDATE CONNECTION SET status = ? WHERE connectionID = ?", (new_status, connectionID))
    conn.commit()
    conn.close()
    flash("Request " + new_status + ".")
    return redirect(url_for("connections"))


@app.route("/connection/<int:connectionID>/delete", methods=["POST"])
def delete_connection(connectionID):
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    row, role = my_connection(conn, connectionID)
    if row is not None:
        conn.execute("DELETE FROM CONNECTION WHERE connectionID = ?", (connectionID,))
        conn.commit()
        flash("Connection removed.")
    conn.close()
    return redirect(url_for("connections"))


# ---------- my account (Update / Delete) ----------

@app.route("/account", methods=["GET", "POST"])
def account():
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    if request.method == "POST":
        conn.execute("UPDATE ACCOUNT SET fName = ?, lName = ?, about = ? WHERE accountID = ?",
                     (request.form["fName"], request.form["lName"], request.form["about"], session["accountID"]))
        conn.commit()
        flash("Your account was updated.")

    acct = conn.execute("SELECT * FROM ACCOUNT WHERE accountID = ?", (session["accountID"],)).fetchone()
    role, profile = get_profile(conn)
    conn.close()
    return render_template("account.html", account=acct, role=role, profile=profile)


@app.route("/account/delete", methods=["POST"])
def delete_account():
    if not logged_in():
        return redirect(url_for("login"))

    conn = get_database()
    role, profile = get_profile(conn)

    # delete children first, because of the foreign keys: CONNECTION -> STUDENT/MENTOR -> ACCOUNT
    if role == "student":
        conn.execute("DELETE FROM CONNECTION WHERE studentID = ?", (profile["studentID"],))
        conn.execute("DELETE FROM STUDENT WHERE studentID = ?", (profile["studentID"],))
    elif role == "mentor":
        conn.execute("DELETE FROM CONNECTION WHERE mentorID = ?", (profile["mentorID"],))
        conn.execute("DELETE FROM MENTOR WHERE mentorID = ?", (profile["mentorID"],))
    conn.execute("DELETE FROM ACCOUNT WHERE accountID = ?", (session["accountID"],))
    conn.commit()
    conn.close()

    session.clear()
    flash("Your account was deleted.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
