import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

conn = sqlite3.connect(DB_PATH)

conn.execute ('PRAGMA foreign_keys = ON' )
print ("Connected to the database successfully!")

conn.execute('''CREATE TABLE IF NOT EXISTS ACCOUNT (
accountID 	INTEGER PRIMARY KEY AUTOINCREMENT,
email		TEXT UNIQUE NOT NULL,
fName		TEXT NOT NULL,
lName		TEXT NOT NULL,
about		TEXT,
password 	TEXT NOT NULL )
''')
print ("Created ACCOUNT table successfully!")

conn.execute('''CREATE TABLE IF NOT EXISTS STUDENT (
studentID	INTEGER PRIMARY KEY AUTOINCREMENT,
accountID	INTEGER UNIQUE NOT NULL,
major 			TEXT NOT NULL,
gpa 			REAL,
classStanding 	TEXT NOT NULL CHECK (classStanding IN ('freshman', 'sophomore')),
graduationYear 	INTEGER NOT NULL,
targetSchool 		TEXT,
criteriaInMentor 	TEXT,
FOREIGN KEY (accountID) REFERENCES ACCOUNT(accountID))
''')
print ("Created STUDENT table successfully!")


conn.execute('''CREATE TABLE IF NOT EXISTS MENTOR(
mentorID 		INTEGER PRIMARY KEY AUTOINCREMENT,
accountID 		INTEGER UNIQUE NOT NULL,
classStanding 	TEXT NOT NULL CHECK (classStanding IN ('sophomore', 'alum')),
currentSchool		TEXT NOT NULL,
major 			TEXT,
professionalArea	TEXT,
canHelpWith		TEXT NOT NULL,
maxMentee		INTEGER NOT NULL DEFAULT 3,
FOREIGN KEY (accountID) REFERENCES ACCOUNT (accountID))
''')
print ("Created MENTOR table successfully!")


conn.execute('''CREATE TABLE IF NOT EXISTS CONNECTION (
connectionID		INTEGER PRIMARY KEY AUTOINCREMENT,
studentID		INTEGER NOT NULL,
mentorID		INTEGER NOT NULL,
requestDate		TEXT DEFAULT CURRENT_TIMESTAMP,
requestedBy		TEXT NOT NULL CHECK (requestedBy IN ('student', 'mentor')),
status			TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'ignored')),
FOREIGN KEY (studentID) REFERENCES STUDENT (studentID),
FOREIGN KEY (mentorID) REFERENCES MENTOR (mentorID),
UNIQUE (studentID, mentorID))
''')
print ("Created CONNECTION table successfully!")

conn.close()

print("All tables created successfully!")