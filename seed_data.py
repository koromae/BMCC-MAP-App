# Fills the database with sample accounts for the demo.
# Run AFTER create_table.py:   python3 create_table.py   then   python3 seed_data.py
# Every demo account uses the password:  demo123

import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("database.db")
conn.execute("PRAGMA foreign_keys = ON")
password = generate_password_hash("demo123")

mentors = [
    # email, fName, lName, about, classStanding, currentSchool, major, professionalArea, canHelpWith, maxMentee
    ("aisha@demo.com", "Aisha", "Bello", "Transferred to Columbia GS through the BMCC pipeline.",
     "alum", "Columbia University (GS)", "Computer Science", "Software engineering",
     "Columbia GS pipeline, transfer essays, CS course planning", 3),
    ("carlos@demo.com", "Carlos", "Rivera", "JCK scholar, happy to help with scholarship applications.",
     "alum", "Baruch College", "Accounting", "Finance",
     "Scholarships (JCK), accounting courses, internships", 2),
    ("lin@demo.com", "Lin", "Chen", "Honors student in my second year at BMCC.",
     "sophomore", "BMCC", "Biology", "Healthcare",
     "Honors classes, science prerequisites, tutoring center", 3),
]

students = [
    # email, fName, lName, about, major, gpa, classStanding, graduationYear, targetSchool, criteriaInMentor
    ("maya@demo.com", "Maya", "Johnson", "First semester, interested in tech.",
     "Computer Science", None, "freshman", 2028, "Columbia University", "Someone who transferred to an Ivy"),
    ("omar@demo.com", "Omar", "Diallo", "Working part time, want to finish in two years.",
     "Accounting", 3.4, "freshman", 2027, "Baruch College", "Help finding scholarships"),
    ("sofia@demo.com", "Sofia", "Martinez", "Thinking about nursing or biology.",
     "Biology", 3.7, "sophomore", 2027, "Hunter College", "Advice on science prerequisites"),
]

mentor_ids = {}
for email, f, l, about, standing, school, major, area, helps, mx in mentors:
    cur = conn.execute("INSERT INTO ACCOUNT (email, fName, lName, about, password) VALUES (?, ?, ?, ?, ?)",
                       (email, f, l, about, password))
    cur = conn.execute("""INSERT INTO MENTOR (accountID, classStanding, currentSchool, major, professionalArea, canHelpWith, maxMentee)
                          VALUES (?, ?, ?, ?, ?, ?, ?)""", (cur.lastrowid, standing, school, major, area, helps, mx))
    mentor_ids[f] = cur.lastrowid

student_ids = {}
for email, f, l, about, major, gpa, standing, year, target, criteria in students:
    cur = conn.execute("INSERT INTO ACCOUNT (email, fName, lName, about, password) VALUES (?, ?, ?, ?, ?)",
                       (email, f, l, about, password))
    cur = conn.execute("""INSERT INTO STUDENT (accountID, major, gpa, classStanding, graduationYear, targetSchool, criteriaInMentor)
                          VALUES (?, ?, ?, ?, ?, ?, ?)""", (cur.lastrowid, major, gpa, standing, year, target, criteria))
    student_ids[f] = cur.lastrowid

# a few connections so "My connections" has something to show
connections = [
    ("Maya", "Aisha", "student", "accepted"),
    ("Omar", "Carlos", "student", "pending"),
    ("Sofia", "Lin", "mentor", "pending"),
]
for s, m, by, status in connections:
    conn.execute("INSERT INTO CONNECTION (studentID, mentorID, requestedBy, status) VALUES (?, ?, ?, ?)",
                 (student_ids[s], mentor_ids[m], by, status))

conn.commit()
conn.close()
print("Demo data added. Log in with any demo email (e.g. maya@demo.com) and password demo123")
