# Python Class — online quizzes and coding practice

A small website for a 10-day basic Python 3 course. Students sign in, take a timed quiz for each day,
write Python code in the browser and submit it, and the site checks it automatically.
The tutor opens each day, sees every student's scores and code, and downloads the results for Excel.

**What's inside**

- 10 days + a final test, matched to the three slide decks (now converted to Python 3)
- 120 multiple-choice questions (10 per day, 20 in the final), 15-minute timer per day, 30 minutes for the final
- 34 coding problems (3 per day, 4 in the final), each checked against 3–7 tests (some hidden)
- Code editor with syntax colouring, a **Run** button with custom input, and a free **Playground**
- Tutor pages: open/close days, add students in bulk, results grid, CSV export, view any submission,
  reset passwords, allow a quiz retake, reference solutions for every problem

Everything runs on one computer. No internet is needed once it's installed.

---

## 1. Install (once)

You need **Python 3.9 or newer** on the computer that will run the site (the "server").

**Windows**

1. Unzip this folder somewhere, e.g. `C:\python-class-site`.
2. Double-click **`start_windows.bat`**. The first time, it installs Flask and Waitress automatically.
3. If Windows Firewall asks, click **Allow access** (private networks), so students' computers can connect.

**Linux / macOS**

```bash
cd python-class-site
./start_linux.sh
```

The window shows two addresses, for example:

```
On this computer:            http://localhost:5000
Students (same Wi-Fi/LAN):   http://192.168.1.20:5000
```

Give the second address to your students. Keep the window open during class (Ctrl+C stops the site).

## 2. First-time setup

1. Open `http://localhost:5000` on the server. You'll be asked to **create the tutor account**.
2. Go to **Students** and paste one student per line:
   ```
   ravi, Ravi Kumar
   priya, Priya S, herpassword
   arun
   ```
   Or let students sign themselves up: on the **Students** page, turn on **Self sign-up**, make a class code,
   and share the sign-up link (the code is filled in automatically). Tick "I must approve each new account" if you want
   to check each name first. Turn sign-up off once everyone has joined.

   Format for adding students yourself: `username, full name, password` — the password is optional; if you leave it out, a 6-letter password is made.
   The new usernames and passwords are shown once, with a **Print** button, so you can hand them out.

## 3. Each day of the course

1. Go to **Days** and click **Open** for today. Students can now see the day, take the quiz once and submit code.
2. After the class (or when time is up) click **Closed**. Students can still look at it, but nothing new is counted,
   and **only now** they can see the correct quiz answers with explanations.
3. **Results** shows every student's quiz score and problems solved. **Download CSV** opens in Excel.
   Click a student to see their quiz answers and every piece of code they submitted.

Useful buttons:

- **Preview** a day as the tutor — the quiz preview shows correct answers; each problem shows the reference solution
  (**Load into editor** lets you demonstrate it).
- **Allow retake** on a student's page removes their quiz attempt (e.g. if their computer crashed).
- **New password** if a student forgets theirs. Students can change their own password under **Password**.

| Day | Topic | Slides |
|----:|-------|--------|
| 1 | Getting Started & Numbers | Deck 1: Introduction, Installation, Numbers, arithmetic |
| 2 | Strings & Keyboard Input | Deck 1: Strings; Deck 2: Reading from keyboard |
| 3 | Lists & Tuples | Deck 1: Lists, list methods, Tuples |
| 4 | Sets & Dictionaries | Deck 1: Set, Dictionary |
| 5 | Operators & Decisions | Deck 1: Comparison, logical, bitwise, assignment, if/elif/else |
| 6 | Loops | Deck 1: while, for, break/continue/pass, loop else |
| 7 | Functions | Deck 1: def, default/keyword args, docstrings, PEP 8, map/filter/reduce, comprehensions |
| 8 | Modules, Output Formatting & Files | Deck 2: Modules, Packages, Input/Output, File I/O |
| 9 | Exceptions & Classes | Deck 2: Errors & Exceptions; Deck 3: Classes, objects, attributes |
| 10 | Inheritance & More OOP | Deck 3: Inheritance, overriding, operator overloading, data hiding |
| Final | Final Test | Everything |

### Certificates

1. Go to **Certificates**, check the course, class and tutor names, and click **View a sample**.
2. Students need at least 50% in the Final Test quiz. You can change this; `0` means everyone who submits it gets one.
3. Click **Turn on certificates**. Students who qualify see **Get my certificate** on their home page.
   Each student can download it once. To allow one more download, click **Unlock** next to their name.
4. **Print all** prints every earned certificate, one A4 landscape page each. **Download PDF** saves them as one file.
5. Signatures: save each tutor's signature as a PNG in the `signatures` folder, named after the tutor
   (`Sumathi Rajagopal` → `sumathi-rajagopal.png`). It appears above that name. Git ignores these images.

## 4. How code checking works

- The student's program reads from `input()` and prints with `print()`. It is run once per test with that test's input,
  and its output is compared with the expected output.
- Spaces at the end of lines, and blank lines at the end, are ignored. Numbers compare by value, so `30.0` matches `30.00`.
- Prompts like `input("Enter a number: ")` are **not** printed while checking, so they never cause a wrong answer.
- Each run is limited to 5 seconds (stops infinite loops). The first tests are shown as examples; the rest are hidden.
- Students may submit as many times as they like while the day is open; their **best** result counts.

## 5. Changing questions and problems

All content is in **`content.py`** — plain Python lists you can edit. After any change run:

```bash
python validate_content.py
```

It runs every reference solution against its tests and checks every "What is the output?" question,
so a typo in an answer is caught before students see it.

## 6. Other ways to host it

**PythonAnywhere (free account, works from anywhere on the internet)**

1. Sign up at pythonanywhere.com (free "Beginner" account).
2. **Files** tab → upload `python-class-site.zip` into your home folder.
3. Open a **Bash console** and run: `unzip python-class-site.zip`
4. **Web** tab → *Add a new web app* → *Manual configuration* → the newest Python 3 version.
5. On the Web tab, click the **WSGI configuration file** link, delete everything in it, paste this
   (change `yourname` to your PythonAnywhere username) and click **Save**:
   ```python
   import sys
   sys.path.insert(0, "/home/yourname/python-class-site")
   from app import app as application
   ```
6. Back on the Web tab, turn on **Force HTTPS**, then click the green **Reload** button.
7. Open `https://yourname.pythonanywhere.com` and create the tutor account.

The free site runs for one month at a time: PythonAnywhere emails you before it expires, and one click (or the
button on the Web tab) extends it. Nothing is deleted if it pauses. If something doesn't work, the **error log**
link on the Web tab shows why. To update the site later, upload the changed files and click **Reload**.

**Settings** (environment variables, optional): `PYCLASS_DATA` (where the database is kept, default `./data`),
`RUN_TIME_LIMIT` (seconds per run, default 5), `RUN_MAX_PARALLEL` (programs checked at the same time, default 4),
`PYCLASS_PYTHON` (the Python used to run student code, found automatically).

## 7. Backups and safety

- All data (accounts, answers, code) is in **`data/classroom.db`**. Copy that file to back it up. Deleting the `data`
  folder resets the whole site.
- Student code runs on the server as a separate Python process with a time limit (and memory/file-size limits on Linux).
  This is meant for a classroom where you know the students; it is not a sandbox against deliberate attacks.
  A student could, for example, write code that reads files on the server. Run it on a lab PC with nothing sensitive on it,
  or on PythonAnywhere.
