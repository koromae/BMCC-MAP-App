# BMCC MAP: Mentorship Accessibility Platform

A database-driven web app that connects BMCC freshmen with sophomores and alumni who have already walked the same path.

**Live demo:** https://koromae.pythonanywhere.com
**Try it:** log in as `maya@demo.com` (student) or `aisha@demo.com` (mentor), password `demo123`
**Built with:** Python · Flask · SQLite · Jinja · HTML/CSS

![Home page](screenshots/home.png)

---

## The problem

Each year, BMCC welcomes more than 6,000 incoming freshmen across more than 60 academic programs. Many start college without a map:

- They take courses their major doesn't require, and miss the ones it does.
- They don't hear about opportunities like honors classes, transfer pipelines, and scholarships until it's too late.
- They know where they want to transfer, but not what prerequisites those schools require.

Advisors are essential, but freshmen also benefit from someone who went through the exact same path.

## The solution

MAP lets freshmen find a mentor who matches their major, target school, or goals, and lets mentors reach out to students they'd like to guide.

| Role | What they can do |
|---|---|
| **Student** | Sign up, describe their goals, search mentors by major, school, or topic, and send connection requests |
| **Mentor** | A BMCC sophomore or alum who lists what they can help with and how many students they'll take |
| **Both** | Either side can send a request; the other side accepts or ignores it |

## Features

- **One sign-up for both roles.** Users pick Student or Mentor and are sent to a role-specific profile form.
- **Mentor search.** Search by major, transfer school, or topic (for example, "scholarships" or "honors").
- **Two-way connection requests** with status tracking: pending, accepted, or ignored.
- **Rules about who can do what.** Only the person who sent a request can cancel it, and only the other person can accept or ignore it.
- **Mentee limits.** Each mentor sets a maximum number of mentees (3 by default).
- **Account management.** Users can update their profile or permanently delete their account along with all their connections.

## Screenshots

| Sign up | Browse mentors | My connections |
|---|---|---|
| ![](screenshots/signup.png) | ![](screenshots/browse.png) | ![](screenshots/connections.png) |

## How it's built

| Layer | Details |
|---|---|
| **Backend** | Flask, with 15 routes that handle every page and form |
| **Database** | SQLite, with 4 related tables built by `create_table.py` |
| **Security** | Passwords hashed with Werkzeug (`generate_password_hash` / `check_password_hash`); every query uses `?` placeholders to prevent SQL injection |
| **Frontend** | Jinja templates that share one layout and one stylesheet |

## Database design

![Schema diagram](screenshots/schema.png)

- **ACCOUNT** is the parent table for every user. It holds email (UNIQUE, so nobody can sign up twice), name, an optional "about me," and the hashed password.
- **STUDENT** and **MENTOR** each link to exactly one account (`accountID` is a UNIQUE foreign key) and hold role-specific details.
  - CHECK constraints keep the data valid: students must be `freshman` or `sophomore`; mentors must be `sophomore` or `alum`.
  - GPA is optional, because first-semester freshmen don't have one yet.
- **CONNECTION** links one student to one mentor. It records who sent the request and saves the date automatically.
  - `UNIQUE (studentID, mentorID)` stops repeat requests between the same pair, while still letting a student connect with several mentors.

## Challenges and what I learned

**Schema design.** My first design stored every user's full information twice, once in ACCOUNT and again in STUDENT or MENTOR. After reviewing the EER diagram, I redesigned it so shared data lives only in ACCOUNT and role-specific data lives in STUDENT or MENTOR, linked by `accountID`. This removed the duplication and kept the data consistent.

**Debugging.** Two bugs took real time to track down:
- A leftover `INSERT` statement made every sign-up fail without saving anything.
- A misplaced `return` showed an error on every page visit.

**Takeaway.** Keys, UNIQUE, and CHECK rules let the database protect the data itself. Designing the tables and their relationships is the essential first step, before writing any app code.

## Deployment

MAP is deployed on **PythonAnywhere**, which keeps the SQLite database on a persistent filesystem so accounts and connections are saved between visits.

- **Live app:** https://koromae.pythonanywhere.com
- **Hosting:** Flask app served through PythonAnywhere's WSGI configuration, with static files (CSS) mapped to `/static/`
- **Updates:** changes are pushed to GitHub, pulled on the server with `git pull`, and the web app is reloaded

## Run it locally

Want to explore the code or run your own copy? Follow these steps:

```bash
git clone https://github.com/koromae/BMCC-MAP-App.git
cd BMCC-MAP-App
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python create_table.py          # creates the database and its 4 tables
python app.py                   # then open http://127.0.0.1:5000
```

## Next steps

- Migrate from SQLite to PostgreSQL and deploy on a serverless platform
- Add email notifications when a connection request is accepted
- Pilot with BMCC students and collect feedback

---

Built by **Mahawa Koroma** · Final project for CIS 395, Borough of Manhattan Community College, Fall 2026
[LinkedIn](https://linkedin.com/in/mahawakoroma)
