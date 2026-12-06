from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "8403nnfe923434muf24"

def get_database():
    conn = sqlite3.connect("database.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# home page route

@app.route("/")
def home():
    return render_template("home.html")


# sign up page route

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
            conn.execute("INSERT INTO ACCOUNT (email, fName, lName, about, password) VALUES (?, ?, ?, ?, ?)",
                         (email, fName, lName, about, hashed))
            cur = conn.execute("INSERT INTO ACCOUNT (email, fName, lName, about, password) VALUES (?, ?, ?, ?, ?)",
            (email, fName, lName, about, hashed))
            conn.commit()
            session["accountID"] = cur.lastrowid
            conn.close()

            if role == "mentor":
                return redirect(url_for("mentor_profile"))
            return redirect(url_for("student_profile"))



        except sqlite3.IntegrityError:
            conn.close()
            return render_template("signup.html", error="An account with this email already exists.")

    return render_template("signup.html")


@app.route("/profile/student", methods=["GET", "POST"])
def student_profile():
    return "Student form coming soon"

@app.route("/profile/mentor", methods=["GET", "POST"])
def mentor_profile():
    return "Mentor form coming soon"

if __name__ == "__main__":
    app.run(debug=True)
